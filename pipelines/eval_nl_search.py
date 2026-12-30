"""35-prompt Indonesian natural-language spatial query evaluation harness for TerasSolo."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import select

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.db import Base, _resolve_session_factory, resolve_engine
from backend.models import PropertyListing
from backend.services.nl_search import execute_nl_search
from backend.services.spatial import SpatialService
from pipelines.seed_app_db import DEFAULT_DUCKDB_PATH, seed_database

EVAL_PROMPTS: list[dict[str, Any]] = [
    {"q": "Cari tanah minimal 300 m² di Solo dekat SMA 1", "exp": {"property_type": "tanah", "min_land_area_m2": 300, "anchor_slug": "sman-1-surakarta"}},
    {"q": "Rumah keluarga bebas banjir di Colomadu di bawah 900 juta", "exp": {"property_type": "rumah", "avoid_flood_high": True, "max_price_idr": 900_000_000, "kabupaten_kota": "Kab. Karanganyar"}},
    {"q": "Kos murah dekat UNS di bawah 1,2 juta per bulan", "exp": {"property_type": "kos", "transaction_type": "sewa", "max_price_idr": 1_200_000, "anchor_slug": "uns-kentingan"}},
    {"q": "Kontrakan keluarga dekat UMS budget 25 juta per tahun", "exp": {"property_type": "kontrakan", "transaction_type": "sewa", "max_price_idr": 25_000_000, "anchor_slug": "ums-pabelan"}},
    {"q": "Tanah kavling di Kartasura minimal 350 m2", "exp": {"property_type": "tanah", "min_land_area_m2": 350, "kabupaten_kota": "Kab. Sukoharjo"}},
    {"q": "Rumah dijual di Solo Baru aman banjir", "exp": {"property_type": "rumah", "transaction_type": "jual", "avoid_flood_high": True, "anchor_slug": "the-park-solo-baru"}},
    {"q": "Cari kos dekat ISI Surakarta di bawah 1 juta/bulan", "exp": {"property_type": "kos", "max_price_idr": 1_000_000, "anchor_slug": "isi-surakarta"}},
    {"q": "Hunian dekat RS Moewardi bebas banjir", "exp": {"property_type": "rumah", "avoid_flood_high": True, "anchor_slug": "rs-moewardi"}},
    {"q": "Rumah sewa dekat Stasiun Balapan di bawah 35 jt/thn", "exp": {"property_type": "rumah", "transaction_type": "sewa", "max_price_idr": 35_000_000, "anchor_slug": "stasiun-balapan"}},
    {"q": "Cari kontrakan dekat SMA 3 Solo", "exp": {"property_type": "kontrakan", "anchor_slug": "sman-3-surakarta"}},
    {"q": "Rumah dekat SMA 4 Manahan maksimal 1,2 miliar", "exp": {"property_type": "rumah", "max_price_idr": 1_200_000_000, "anchor_slug": "sman-4-surakarta"}},
    {"q": "Tanah di Palur minimal 300 m² di bawah 1 miliar", "exp": {"property_type": "tanah", "min_land_area_m2": 300, "max_price_idr": 1_000_000_000, "kabupaten_kota": "Kab. Karanganyar"}},
    {"q": "Area yang cocok untuk keluarga muda dekat RS JIH", "exp": {"intent": "explore_area", "profile": "keluarga_muda", "anchor_slug": "rs-jih-solo"}},
    {"q": "Kawasan tenang di pinggiran jauh dari pusat kota", "exp": {"intent": "explore_area", "far_from_center_ok": True, "region_filter": "penyangga"}},
    {"q": "Kos mahasiswa dekat Ngoresan bawah 900 rb per bulan", "exp": {"property_type": "kos", "profile": "perantau_awal", "max_price_idr": 900_000}},
    {"q": "Rumah pekerja remote dekat Bandara Adi Soemarmo", "exp": {"property_type": "rumah", "profile": "pekerja_muda", "anchor_slug": "bandara-adi-soemarmo"}},
    {"q": "Bandingkan kawasan Mojosongo dan Colomadu", "exp": {"intent": "compare_area"}},
    {"q": "Rumah dekat SMP 1 Solo aman dari banjir", "exp": {"property_type": "rumah", "avoid_flood_high": True, "anchor_slug": "smpn-1-surakarta"}},
    {"q": "Kontrakan dekat Terminal Tirtonadi maksimal 20 juta tahunan", "exp": {"property_type": "kontrakan", "max_price_idr": 20_000_000, "anchor_slug": "terminal-tirtonadi"}},
    {"q": "Tanah di Boyolali dekat Bandara luas minimal 400 m2", "exp": {"property_type": "tanah", "min_land_area_m2": 400, "kabupaten_kota": "Kab. Boyolali"}},
    {"q": "Cari rumah di Gentan Baki di bawah 700 juta", "exp": {"property_type": "rumah", "max_price_idr": 700_000_000, "kabupaten_kota": "Kab. Sukoharjo"}},
    {"q": "Rumah dijual dekat RS Indriati Solo Baru", "exp": {"property_type": "rumah", "transaction_type": "jual", "anchor_slug": "rs-indriati-soba"}},
    {"q": "Sewa rumah dekat RS Kasih Ibu Purwosari", "exp": {"property_type": "rumah", "transaction_type": "sewa", "anchor_slug": "rs-kasih-ibu"}},
    {"q": "Kos dekat Stasiun Jebres untuk mahasiswa", "exp": {"property_type": "kos", "profile": "perantau_awal", "anchor_slug": "stasiun-jebres"}},
    {"q": "Rumah dekat Pasar Gede tidak rawan banjir", "exp": {"property_type": "rumah", "avoid_flood_high": True, "anchor_slug": "pasar-gede"}},
    {"q": "Cari lahan kavling minimal 250 m² di Karanganyar", "exp": {"property_type": "tanah", "min_land_area_m2": 250, "kabupaten_kota": "Kab. Karanganyar"}},
    {"q": "Kontrakan dekat Solo Paragon di bawah 30 juta/tahun", "exp": {"property_type": "kontrakan", "max_price_idr": 30_000_000, "anchor_slug": "solo-paragon"}},
    {"q": "Daerah mana yang bebas banjir dekat Balai Kota", "exp": {"intent": "explore_area", "avoid_flood_high": True, "anchor_slug": "balai-kota-surakarta"}},
    {"q": "Rumah dekat SMA 7 Surakarta budget 850 jt", "exp": {"property_type": "rumah", "max_price_idr": 850_000_000, "anchor_slug": "sman-7-surakarta"}},
    {"q": "Tanah di Banyuanyar di bawah 1,5 miliar", "exp": {"property_type": "tanah", "max_price_idr": 1_500_000_000, "anchor_slug": "banyuanyar"}},
    {"q": "Cari rumah di Fajar Indah Jajar bebas banjir", "exp": {"property_type": "rumah", "avoid_flood_high": True, "anchor_slug": "fajar-indah"}},
    {"q": "Sewa kontrakan di Sumber maksimal 28 juta setahun", "exp": {"property_type": "kontrakan", "transaction_type": "sewa", "max_price_idr": 28_000_000, "anchor_slug": "sumber"}},
    {"q": "Rumah dekat RS Dr Oen Kandang Sapi", "exp": {"property_type": "rumah", "anchor_slug": "rs-dr-oen-kandang-sapi"}},
    {"q": "Rekomendasi kawasan penyangga yang tenang dan aman banjir", "exp": {"intent": "explore_area", "region_filter": "penyangga", "avoid_flood_high": True}},
    {"q": "Kos dekat UMS maksimal 1,5 juta per bulan", "exp": {"property_type": "kos", "transaction_type": "sewa", "max_price_idr": 1_500_000, "anchor_slug": "ums-pabelan"}},
]


def main() -> None:
    engine = resolve_engine()
    Base.metadata.create_all(bind=engine)
    spatial_service = SpatialService(DEFAULT_DUCKDB_PATH)
    factory = _resolve_session_factory()

    with factory() as db:
        seed_database(db, duckdb_path=DEFAULT_DUCKDB_PATH)
        valid_ids = set(db.scalars(select(PropertyListing.id)).all())

        total_slots = 0
        matched_slots = 0
        hallucinated = 0
        returned_total = 0
        relaxed_count = 0
        latencies: list[float] = []
        details: list[dict[str, Any]] = []

        for idx, case in enumerate(EVAL_PROMPTS, 1):
            res = execute_nl_search(case["q"], db, spatial_service, limit=8)
            latencies.append(res.latency_ms)
            if res.relaxed:
                relaxed_count += 1
            for item in res.listings:
                returned_total += 1
                if item.id not in valid_ids:
                    hallucinated += 1

            parsed_dict = res.parsed.model_dump()
            anchor_slugs = {a.slug for a in res.parsed.anchors}
            case_misses: list[str] = []
            for k, expected in case["exp"].items():
                total_slots += 1
                if k == "anchor_slug":
                    if expected in anchor_slugs:
                        matched_slots += 1
                    else:
                        case_misses.append(f"anchor_slug expected={expected} got={sorted(anchor_slugs)}")
                else:
                    actual = parsed_dict.get(k)
                    if actual == expected:
                        matched_slots += 1
                    else:
                        case_misses.append(f"{k} expected={expected} got={actual}")

            details.append({
                "idx": idx,
                "query": case["q"],
                "parser_mode": res.parser_mode,
                "exact_match_count": res.exact_match_count,
                "relaxed": res.relaxed,
                "returned_count": len(res.listings),
                "latency_ms": res.latency_ms,
                "misses": case_misses,
            })

    accuracy = (matched_slots / total_slots * 100.0) if total_slots else 0.0
    hallucination_rate = (hallucinated / returned_total * 100.0) if returned_total else 0.0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0

    report = {
        "prompt_count": len(EVAL_PROMPTS),
        "total_slots": total_slots,
        "matched_slots": matched_slots,
        "slot_accuracy_pct": round(accuracy, 2),
        "hallucinated_listings": hallucinated,
        "returned_listings_checked": returned_total,
        "hallucination_rate_pct": round(hallucination_rate, 2),
        "relaxed_queries_count": relaxed_count,
        "avg_latency_ms": round(avg_latency, 2),
        "details": details,
    }

    out_path = ROOT_DIR / "data" / "processed" / "nl_eval_report.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    spatial_service.close()

    print(f"Prompts: {len(EVAL_PROMPTS)} | Slot accuracy: {accuracy:.2f}% ({matched_slots}/{total_slots})")
    print(f"Hallucination rate: {hallucination_rate:.2f}% ({hallucinated}/{returned_total})")
    print(f"Relaxed queries: {relaxed_count} | Avg latency: {avg_latency:.2f} ms")
    print(f"Report saved: {out_path}")
    misses_only = [d for d in details if d["misses"]]
    if misses_only:
        print("Misses:")
        for m in misses_only:
            print(f"  #{m['idx']} {m['query']} -> {m['misses']}")
    if accuracy < 85.0 or hallucinated > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
