"""Hybrid LLM-to-Spatial Query service with Pydantic validation and deterministic constraint relaxation."""

from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any, Optional

import httpx
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import AnchorLandmark, LeadClick, PropertyListing, User
from backend.schemas import (
    AnchorConstraint,
    NLSearchResponse,
    ParsedSpatialQuery,
    ProfileType,
    PropertyListingOut,
    RegionFilterType,
)
from backend.services.spatial import SpatialService, haversine_m

logger = logging.getLogger(__name__)


def _parse_number(raw: str) -> float:
    cleaned = raw.strip().replace(" ", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    return float(cleaned)


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _extract_anchor_candidates(query_lower: str, landmarks: list[AnchorLandmark]) -> list[AnchorConstraint]:
    """Match curated solo landmark names and aliases longest-first using word boundaries."""
    pairs: list[tuple[str, AnchorLandmark]] = []
    for lm in landmarks:
        pairs.append((lm.name.lower(), lm))
        try:
            aliases = json.loads(lm.aliases_json or "[]")
        except json.JSONDecodeError:
            aliases = []
        for alias in aliases:
            if isinstance(alias, str) and alias.strip():
                pairs.append((alias.strip().lower(), lm))

    pairs.sort(key=lambda item: len(item[0]), reverse=True)

    # Global radius hint (e.g. "radius 3 km", "maksimal 1.5 km", "dalam 2 km")
    radius_match = re.search(
        r"(?:radius|maks(?:imal)?|dalam|<|<=|jarak|kurang\s+dari|di\s+bawah)\s*(\d+(?:[.,]\d+)?)\s*km\b",
        query_lower,
    )
    default_km = float(_parse_number(radius_match.group(1))) if radius_match else 1.8
    default_km = max(0.5, min(15.0, default_km))

    matched_slugs: set[str] = set()
    occupied_spans: list[tuple[int, int]] = []
    results: list[AnchorConstraint] = []

    for term, lm in pairs:
        if lm.slug in matched_slugs:
            continue
        pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
        m = re.search(pattern, query_lower)
        if not m:
            continue
        span = m.span()
        if any(not (span[1] <= os_ or span[0] >= oe_) for os_, oe_ in occupied_spans):
            continue
        # Ignore short generic "solo" if it's only part of another phrase
        if term == "solo":
            continue
        occupied_spans.append(span)
        matched_slugs.add(lm.slug)
        results.append(
            AnchorConstraint(
                name=lm.name,
                slug=lm.slug,
                max_km=default_km,
                lat=lm.lat,
                lon=lm.lon,
                h3_id=lm.h3_id,
            )
        )
        if len(results) >= 4:
            break

    return results


def parse_query_deterministic(
    query: str,
    landmarks: list[AnchorLandmark],
    profile_override: Optional[ProfileType] = None,
) -> ParsedSpatialQuery:
    """Rule-based Indonesian spatial query parser serving as safe fallback."""
    q = _normalize_text(query)

    # 1. Property type
    prop_type: Optional[str] = None
    if re.search(r"\b(kos|kost|indekos|kos-kosan|kost-kostan)\b", q):
        prop_type = "kos"
    elif re.search(r"\b(kontrakan|ngontrak|paviliun|petakan)\b", q):
        prop_type = "kontrakan"
    elif re.search(r"\b(tanah|kavling|kapling|lahan)\b", q):
        prop_type = "tanah"
    elif re.search(r"\b(rumah|hunian|perumahan|cluster|klaster|townhouse)\b", q):
        prop_type = "rumah"

    # 2. Transaction type
    tx_type: Optional[str] = None
    if re.search(r"\b(sewa|disewa|disewakan|kontrak|kontrakan|ngontrak|kos|kost|indekos|bulanan|tahunan|/bulan|/bln|/tahun|/thn|per\s+bulan|per\s+tahun)\b", q):
        tx_type = "sewa"
    elif re.search(r"\b(beli|jual|dijual|shm|kpr|kavling|kapling|tanah)\b", q):
        tx_type = "jual"

    # 3. Intent
    if re.search(r"\b(bandingkan|perbandingan|vs|lebih\s+bagus\s+mana|beda)\b", q):
        intent = "compare_area"
    elif prop_type is None and re.search(r"\b(area|kawasan|daerah|wilayah|lingkungan|rekomendasi\s+tempat|tinggal\s+di\s+mana|zona)\b", q):
        intent = "explore_area"
    elif re.search(r"\b(area\s+mana|kawasan\s+mana|daerah\s+mana|wilayah\s+mana)\b", q):
        intent = "explore_area"
    else:
        intent = "find_listing"

    # 4. Min land area (m2)
    min_land: Optional[float] = None
    land_patterns = [
        r"(?:min(?:imal)?|paling\s+kecil|di\s+atas|>=?|luas(?:\s+tanah)?|lt)\s*(\d+(?:[.,]\d+)?)\s*(?:m2|m²|meter\s+persegi|meter\b)",
        r"(\d+(?:[.,]\d+)?)\s*(?:m2|m²|meter\s+persegi)\b",
    ]
    for pat in land_patterns:
        lm = re.search(pat, q)
        if lm:
            val = _parse_number(lm.group(1))
            if 10.0 <= val <= 50_000.0:
                min_land = val
                break

    # 5. Max price IDR & price period
    price_period: Optional[str] = None
    if re.search(r"(/bulan|/bln|per\s+bulan|bulanan|sebulan)", q):
        price_period = "bulan"
    elif re.search(r"(/tahun|/thn|per\s+tahun|tahunan|setahun)", q):
        price_period = "tahun"
    elif prop_type == "kos":
        price_period = "bulan"
    elif tx_type == "sewa":
        price_period = "tahun"
    elif tx_type == "jual":
        price_period = "total"

    max_price: Optional[int] = None
    price_match = re.search(
        r"(?:di\s+bawah|bawah|maks(?:imal)?|max|kurang\s+dari|<=?|budget|harga|sewa|dana|kisaran|sampai|hingga)?\s*"
        r"(?:rp\.?\s*)?(\d+(?:[.,]\d+)?)\s*(miliar|milyar|juta|jt|ribu|rb|m(?=\s*(?:/|$|total|di\b|dekat\b|area\b|kawasan\b)))\b",
        q,
    )
    if price_match:
        num = _parse_number(price_match.group(1))
        unit = price_match.group(2)
        if unit in {"miliar", "milyar", "m"}:
            max_price = int(round(num * 1_000_000_000))
        elif unit in {"juta", "jt"}:
            max_price = int(round(num * 1_000_000))
        elif unit in {"ribu", "rb"}:
            max_price = int(round(num * 1_000))

    # Auto-infer price_period for small rent numbers if omitted
    if max_price is not None and tx_type == "sewa" and price_period is None:
        price_period = "bulan" if max_price <= 5_000_000 else "tahun"

    # 6. Flood preference
    avoid_flood = bool(
        re.search(
            r"\b(bebas\s+banjir|aman\s+banjir|tidak\s+banjir|anti\s+banjir|bukan\s+rawan\s+banjir|hindari\s+banjir|tidak\s+rawan\s+banjir|bebas\s+genangan|aman\s+dari\s+banjir)\b",
            q,
        )
    )

    # 7. Far from center & region filter
    far_from_center_ok = bool(
        re.search(r"\b(jauh\s+dari\s+pusat|agak\s+jauh|tidak\s+masalah\s+jauh|ga\s+masalah\s+jauh|penyangga|pinggiran|luar\s+kota|tenang\s+di\s+pinggir|suburb)\b", q)
    )

    kabupaten_kota: Optional[str] = None
    if re.search(r"\b(sukoharjo|solo\s+baru|soba|grogol|kartasura|gentan|baki)\b", q):
        kabupaten_kota = "Kab. Sukoharjo"
    elif re.search(r"\b(karanganyar|colomadu|tjolomadoe|palur|jaten|gondangrejo)\b", q):
        kabupaten_kota = "Kab. Karanganyar"
    elif re.search(r"\b(boyolali|ngemplak|bandara|adi\s+soemarmo)\b", q):
        kabupaten_kota = "Kab. Boyolali"

    region_filter: RegionFilterType = "all"
    if far_from_center_ok or kabupaten_kota is not None:
        region_filter = "penyangga"
    elif re.search(r"\b(di\s+solo|kota\s+solo|kota\s+surakarta|dalam\s+kota|di\s+surakarta|pusat\s+solo|solo\s+kota)\b", q):
        region_filter = "kota"
        kabupaten_kota = "Kota Surakarta"

    # 8. Anchors
    anchors = _extract_anchor_candidates(q, landmarks)
    # If all matched anchors are clearly in Kota Surakarta and user didn't ask penyangga, keep region_filter consistent
    if region_filter == "all" and anchors:
        if any(lm.kabupaten_kota != "Kota Surakarta" for lm in landmarks if lm.slug in {a.slug for a in anchors}):
            region_filter = "all"

    # 9. Profile inference
    if profile_override is not None:
        profile: ProfileType = profile_override
    elif re.search(r"\b(mahasiswa|kuliah|perantau|anak\s+rantau|kos|kost|uns|ums|isi|murah|hemat)\b", q):
        profile = "perantau_awal"
    elif re.search(r"\b(remote|wfh|pekerja|karyawan|profesional|lajang|single|kantor|commuter|komuter)\b", q):
        profile = "pekerja_muda"
    else:
        profile = "keluarga_muda"

    return ParsedSpatialQuery(
        intent=intent,  # type: ignore[arg-type]
        property_type=prop_type,  # type: ignore[arg-type]
        transaction_type=tx_type,  # type: ignore[arg-type]
        min_land_area_m2=min_land,
        max_price_idr=max_price,
        price_period=price_period,  # type: ignore[arg-type]
        avoid_flood_high=avoid_flood,
        region_filter=region_filter,
        kabupaten_kota=kabupaten_kota,
        profile=profile,
        far_from_center_ok=far_from_center_ok,
        anchors=anchors,
    )


def _try_llm_parse(query: str, landmarks: list[AnchorLandmark]) -> Optional[ParsedSpatialQuery]:
    """Optional structured LLM parser (OpenAI-compatible or Gemini API) with strict Pydantic validation."""
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not openai_key and not gemini_key:
        return None

    anchor_names = ", ".join(lm.name for lm in landmarks)
    system_prompt = (
        "Anda adalah parser kueri pencarian hunian di wilayah Solo Raya (Kota Surakarta, Sukoharjo, Karanganyar, Boyolali). "
        "Keluarkan HANYA objek JSON valid sesuai skema berikut tanpa markdown:\n"
        '{"intent":"find_listing|explore_area|compare_area","property_type":"rumah|kontrakan|tanah|kos|null",'
        '"transaction_type":"jual|sewa|null","min_land_area_m2":number|null,"max_price_idr":integer|null,'
        '"price_period":"total|tahun|bulan|null","avoid_flood_high":boolean,"region_filter":"all|kota|penyangga",'
        '"kabupaten_kota":string|null,"profile":"keluarga_muda|pekerja_muda|perantau_awal",'
        '"far_from_center_ok":boolean,"anchors":[{"name":string,"max_km":number}]}.\n'
        f"Landmark terkurasi yang tersedia: {anchor_names}."
    )

    raw_json_text: Optional[str] = None
    try:
        with httpx.Client(timeout=2.8) as client:
            if openai_key:
                base_url = (os.getenv("OPENAI_BASE_URL", "").strip() or "https://api.openai.com/v1").rstrip("/")
                model = os.getenv("LLM_MODEL", "").strip() or "gpt-4o-mini"
                resp = client.post(
                    f"{base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {openai_key}"},
                    json={
                        "model": model,
                        "temperature": 0,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": query},
                        ],
                    },
                )
                resp.raise_for_status()
                raw_json_text = resp.json()["choices"][0]["message"]["content"]
            elif gemini_key:
                model = os.getenv("LLM_MODEL", "").strip() or "gemini-2.5-flash-lite"
                resp = client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    params={"key": gemini_key},
                    json={
                        "contents": [{"parts": [{"text": f"{system_prompt}\n\nKueri: {query}"}]}],
                        "generationConfig": {"responseMimeType": "application/json", "temperature": 0},
                    },
                )
                resp.raise_for_status()
                raw_json_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as exc:
        safe_err = re.sub(r"key=[^&\s'\"]+", "key=REDACTED", str(exc))
        logger.warning("LLM structured parser failed, falling back to rules: %s", safe_err)
        return None

    if not raw_json_text:
        return None

    try:
        payload = json.loads(raw_json_text)
        # Normalize literal "null" strings emitted by LLMs into None
        for k, v in list(payload.items()):
            if isinstance(v, str) and v.strip().lower() == "null":
                payload[k] = None
        # Drop explicit nulls on non-nullable fields so Pydantic applies schema defaults cleanly
        for k in ("intent", "avoid_flood_high", "region_filter", "profile", "far_from_center_ok"):
            if payload.get(k) is None:
                payload.pop(k, None)
        # Re-ground anchors strictly against curated DB landmarks (0% hallucinated coordinates)
        resolved_anchors: list[AnchorConstraint] = []
        unresolved_anchors: list[str] = []
        for raw_a in payload.get("anchors") or []:
            if not isinstance(raw_a, dict):
                continue
            raw_name = str(raw_a.get("name") or "").strip()
            name_q = raw_name.lower()
            max_km = float(raw_a.get("max_km") or 1.8)
            match = _extract_anchor_candidates(name_q, landmarks)
            if match:
                c = match[0]
                c.max_km = max(0.5, min(15.0, max_km))
                resolved_anchors.append(c)
            elif raw_name:
                unresolved_anchors.append(raw_name)
        payload["anchors"] = [a.model_dump() for a in resolved_anchors[:4]]
        payload["unresolved_anchors"] = unresolved_anchors[:4]
        return ParsedSpatialQuery.model_validate(payload)
    except Exception as exc:
        logger.warning("LLM JSON failed Pydantic validation, falling back to rules: %s", exc)
        return None


def _listing_matches(
    listing: PropertyListing,
    lead_count: int,
    cell_meta: dict[str, Any],
    *,
    property_type: Optional[str],
    transaction_type: Optional[str],
    min_land_area_m2: Optional[float],
    max_price_idr: Optional[int],
    avoid_flood_high: bool,
    region_filter: str,
    kabupaten_kota: Optional[str],
    anchors: list[AnchorConstraint],
    km_bonus: float = 0.0,
    ignore_kabupaten: bool = False,
) -> tuple[bool, Optional[float]]:
    if property_type and listing.property_type != property_type:
        return False, None
    if transaction_type and listing.transaction_type != transaction_type:
        return False, None
    if min_land_area_m2 is not None and listing.land_area_m2 < min_land_area_m2:
        return False, None
    if max_price_idr is not None and listing.price_idr > max_price_idr:
        return False, None
    if avoid_flood_high and cell_meta.get("flood_risk_level") == "tinggi":
        return False, None
    if not ignore_kabupaten:
        if kabupaten_kota and listing.kabupaten_kota != kabupaten_kota:
            return False, None
        if region_filter == "kota" and cell_meta.get("region_type") != "kota":
            return False, None
        if region_filter == "penyangga" and cell_meta.get("region_type") != "penyangga":
            return False, None

    dist_km_out: Optional[float] = None
    if anchors:
        dists: list[float] = []
        for a in anchors:
            if a.lat is None or a.lon is None:
                continue
            d_km = haversine_m(listing.lat, listing.lon, a.lat, a.lon) / 1000.0
            if d_km > (a.max_km + km_bonus):
                return False, None
            dists.append(d_km)
        if dists:
            dist_km_out = round(sum(dists) / len(dists), 2)

    _ = lead_count
    return True, dist_km_out


def execute_nl_search(
    query: str,
    db: Session,
    spatial_service: SpatialService,
    *,
    profile_override: Optional[ProfileType] = None,
    limit: int = 12,
) -> NLSearchResponse:
    """Parse natural-language query, query real DB listings, relax constraints if empty, and rank H3 zones."""
    t0 = time.perf_counter()
    landmarks = list(
        db.scalars(select(AnchorLandmark).where(AnchorLandmark.is_verified.is_(True))).all()
    )

    llm_parsed = _try_llm_parse(query, landmarks)
    if llm_parsed is not None:
        parsed = llm_parsed
        if profile_override is not None:
            parsed.profile = profile_override
        parser_mode = "llm_structured"
    else:
        parsed = parse_query_deterministic(query, landmarks, profile_override=profile_override)
        parser_mode = "deterministic_fallback"

    # Build SpatialService anchor inputs from verified landmark coords
    anchor_inputs = [
        {"label": a.name, "lat": a.lat, "lon": a.lon}
        for a in parsed.anchors
        if a.lat is not None and a.lon is not None
    ]
    from backend.schemas import AnchorPointInput

    sp_anchors = [AnchorPointInput(**a) for a in anchor_inputs]
    # Single get_hexgrid call (eliminates redundant 2nd/3rd spatial scoring passes)
    all_cells, default_top_cells = spatial_service.get_hexgrid(
        profile=parsed.profile,
        anchors=sp_anchors,
        flood_filter="all",
        region_filter="all",
    )
    cell_lookup = {
        c.h3_id: {"flood_risk_level": c.flood_risk_level, "region_type": c.region_type, "fit_score": c.fit_score}
        for c in all_cells
    }
    target_region = parsed.region_filter if not parsed.far_from_center_ok else "all"
    filtered_cells = [
        c
        for c in all_cells
        if (target_region == "all" or c.region_type == target_region)
        and (not parsed.avoid_flood_high or c.flood_risk_level == "rendah")
    ]
    if filtered_cells:
        safe_pool = [c for c in filtered_cells if c.flood_risk_level != "tinggi"] or filtered_cells
        ranked_cells = sorted(safe_pool, key=lambda x: x.fit_score, reverse=True)
        top_cells = []
        zone_counts: dict[str, int] = {}
        for item in ranked_cells:
            if zone_counts.get(item.zone_name, 0) >= 2 and len(ranked_cells) > 10:
                continue
            top_cells.append(item)
            zone_counts[item.zone_name] = zone_counts.get(item.zone_name, 0) + 1
            if len(top_cells) >= 5:
                break
    else:
        top_cells = default_top_cells

    # Fetch all approved & available listings with agent info + lead count
    rows = db.execute(
        select(
            PropertyListing,
            User.full_name,
            User.agency_name,
            User.phone,
            func.count(LeadClick.id).label("lead_cnt"),
        )
        .join(User, PropertyListing.agent_id == User.id)
        .outerjoin(LeadClick, LeadClick.listing_id == PropertyListing.id)
        .where(
            PropertyListing.moderation_status == "approved",
            PropertyListing.availability_status == "tersedia",
        )
        .group_by(PropertyListing.id, User.full_name, User.agency_name, User.phone)
    ).all()

    def _run_filter(
        min_land: Optional[float],
        max_price: Optional[int],
        km_bonus: float,
        ignore_kabupaten: bool = False,
        drop_prop_type: bool = False,
    ) -> list[tuple[PropertyListing, str, str, str, int, Optional[float], dict[str, Any]]]:
        hits = []
        for listing, full_name, agency_name, phone, lead_cnt in rows:
            meta = cell_lookup.get(listing.h3_id, {"flood_risk_level": "rendah", "region_type": "penyangga", "fit_score": 50.0})
            ok, dist_km = _listing_matches(
                listing,
                int(lead_cnt or 0),
                meta,
                property_type=None if drop_prop_type else parsed.property_type,
                transaction_type=parsed.transaction_type,
                min_land_area_m2=min_land,
                max_price_idr=max_price,
                avoid_flood_high=parsed.avoid_flood_high,
                region_filter=parsed.region_filter,
                kabupaten_kota=parsed.kabupaten_kota,
                anchors=parsed.anchors,
                km_bonus=km_bonus,
                ignore_kabupaten=ignore_kabupaten,
            )
            if ok:
                hits.append((listing, str(full_name or ""), str(agency_name or ""), str(phone or ""), int(lead_cnt or 0), dist_km, meta))
        hits.sort(
            key=lambda x: (
                x[5] if x[5] is not None else 99.0,
                -(x[6].get("fit_score") or 0.0),
                x[0].price_idr,
            )
        )
        return hits

    exact_hits = _run_filter(parsed.min_land_area_m2, parsed.max_price_idr, km_bonus=0.0)
    exact_match_count = len(exact_hits)

    chosen_hits = exact_hits
    relaxed = False
    relaxation_steps: list[str] = []
    relaxation_reason = ""

    if exact_match_count == 0:
        relaxed = True
        relax_plan: list[tuple[str, Optional[float], Optional[int], float, bool, bool]] = []
        # Step 1: relax land area (75% -> 50% -> None)
        if parsed.min_land_area_m2 is not None:
            l75 = round(parsed.min_land_area_m2 * 0.75, 0)
            l50 = round(parsed.min_land_area_m2 * 0.50, 0)
            relax_plan.append((f"Menurunkan luas tanah minimal dari {int(parsed.min_land_area_m2)} m² ke {int(l75)} m²", l75, parsed.max_price_idr, 0.0, False, False))
            relax_plan.append((f"Menurunkan luas tanah minimal ke {int(l50)} m²", l50, parsed.max_price_idr, 0.0, False, False))
            relax_plan.append(("Membuka filter luas tanah minimal di area target", None, parsed.max_price_idr, 0.0, False, False))
        # Step 2: widen anchor radius (+2 km -> +5 km, optionally across kab/kota border)
        if parsed.anchors:
            relax_plan.append(("Memperluas radius pencarian +2 km dari landmark acuan", parsed.min_land_area_m2, parsed.max_price_idr, 2.0, True, False))
            relax_plan.append(("Memperluas radius pencarian +5 km lintas wilayah penyangga Solo Raya", parsed.min_land_area_m2, parsed.max_price_idr, 5.0, True, False))
        # Step 3: relax price +25%
        if parsed.max_price_idr is not None:
            p125 = int(round(parsed.max_price_idr * 1.25))
            relax_plan.append((f"Melonggarkan batas harga +25% (menjadi Rp {p125:,.0f})".replace(",", "."), parsed.min_land_area_m2, p125, 2.0, True, False))
        # Step 4: combined fallback (wider radius + relaxed land area + cross-border)
        relax_plan.append(("Memperluas radius +5 km dan melonggarkan luas tanah serta batas kota", None, int(round(parsed.max_price_idr * 1.25)) if parsed.max_price_idr else None, 5.0, True, False))
        # Step 5: final fallback including other property types in radius
        relax_plan.append(("Menampilkan alternatif tipe properti terdekat dalam radius +3 km", None, None, 3.0, True, True))

        for label, min_l, max_p, bonus, ign_kab, drop_pt in relax_plan:
            relaxation_steps.append(label)
            attempt = _run_filter(min_l, max_p, km_bonus=bonus, ignore_kabupaten=ign_kab, drop_prop_type=drop_pt)
            if attempt:
                chosen_hits = attempt
                relaxation_reason = (
                    f"Tidak ada listing terverifikasi yang memenuhi seluruh syarat sekaligus. "
                    f"Sistem menampilkan {len(attempt)} alternatif terdekat setelah: {label.lower()}."
                )
                break

        if not chosen_hits:
            relaxation_reason = "Belum ada listing aktif yang sesuai bahkan setelah pelonggaran kriteria."

    out_listings = [
        PropertyListingOut(
            id=l.id,
            agent_id=l.agent_id,
            agent_name=full_name,
            agency_name=agency_name,
            agent_phone=phone,
            title=l.title,
            property_type=l.property_type,  # type: ignore[arg-type]
            transaction_type=l.transaction_type,  # type: ignore[arg-type]
            price_idr=int(l.price_idr),
            price_period=l.price_period,  # type: ignore[arg-type]
            land_area_m2=float(l.land_area_m2),
            building_area_m2=float(l.building_area_m2),
            bedrooms=int(l.bedrooms),
            bathrooms=int(l.bathrooms),
            address_hint=l.address_hint,
            kabupaten_kota=l.kabupaten_kota,
            kecamatan_name=l.kecamatan_name,
            kelurahan_name=l.kelurahan_name,
            lat=float(l.lat),
            lon=float(l.lon),
            h3_id=l.h3_id,
            description=l.description,
            contact_url=l.contact_url,
            availability_status=l.availability_status,  # type: ignore[arg-type]
            moderation_status=l.moderation_status,  # type: ignore[arg-type]
            moderation_note=l.moderation_note,
            is_dummy=bool(l.is_dummy),
            lead_clicks_count=lead_cnt,
            distance_km=dist_km,
            flood_risk_level=meta.get("flood_risk_level"),
            fit_score=meta.get("fit_score"),
        )
        for l, full_name, agency_name, phone, lead_cnt, dist_km, meta in chosen_hits[:limit]
    ]

    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return NLSearchResponse(
        query=query,
        parser_mode=parser_mode,  # type: ignore[arg-type]
        parsed=parsed,
        exact_match_count=exact_match_count,
        relaxed=relaxed,
        relaxation_steps=relaxation_steps,
        relaxation_reason=relaxation_reason,
        unresolved_anchors=parsed.unresolved_anchors,
        listings=out_listings,
        recommended_cells=top_cells[:5],
        latency_ms=latency_ms,
    )
