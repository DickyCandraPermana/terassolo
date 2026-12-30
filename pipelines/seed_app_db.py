"""Idempotent database seeder for TerasSolo multi-role users, verified anchors, and 120 dummy listings."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any

import duckdb
import h3
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth import hash_password
from backend.db import Base, resolve_engine
from backend.models import AnchorLandmark, PropertyListing, User

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DUCKDB_PATH = ROOT_DIR / "data" / "processed" / "terassolo.duckdb"

# Demo accounts for local evaluation & Sempro demonstration (dummy data only)
DEMO_USERS: list[dict[str, str]] = [
    {
        "email": "admin@terassolo.local",
        "full_name": "Admin Kurasi TerasSolo",
        "password": "AdminDemo2026!",
        "role": "admin",
        "phone": "081200000001",
        "agency_name": "TerasSolo Kurasi",
    },
    {
        "email": "agen.solo@terassolo.local",
        "full_name": "Budi Santoso",
        "password": "AgenDemo2026!",
        "role": "agent",
        "phone": "081227101001",
        "agency_name": "Griya Bengawan Properti",
    },
    {
        "email": "agen.penyangga@terassolo.local",
        "full_name": "Rina Wulandari",
        "password": "AgenDemo2026!",
        "role": "agent",
        "phone": "081227102002",
        "agency_name": "Solo Raya Hunian",
    },
    {
        "email": "pendatang@terassolo.local",
        "full_name": "Dimas Prasetyo",
        "password": "UserDemo2026!",
        "role": "user",
        "phone": "081227103003",
        "agency_name": "",
    },
]

# 32 curated Solo Raya anchor landmarks (eliminates geocoding noise in raw POI datasets)
CURATED_ANCHORS: list[dict[str, Any]] = [
    {
        "slug": "sman-1-surakarta",
        "name": "SMA Negeri 1 Surakarta",
        "aliases": ["SMA 1", "SMAN 1", "SMAN 1 Solo", "Smansa", "SMA 1 Solo", "SMA Negeri 1"],
        "category": "Sekolah",
        "sublabel": "Jl. Monginsidi, Banjarsari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5582,
        "lon": 110.8266,
    },
    {
        "slug": "sman-3-surakarta",
        "name": "SMA Negeri 3 Surakarta",
        "aliases": ["SMA 3", "SMAN 3", "SMAN 3 Solo", "Smaga"],
        "category": "Sekolah",
        "sublabel": "Jl. Prof. WZ Yohanes, Jebres",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5702,
        "lon": 110.8368,
    },
    {
        "slug": "sman-4-surakarta",
        "name": "SMA Negeri 4 Surakarta",
        "aliases": ["SMA 4", "SMAN 4", "SMAN 4 Solo", "Smaracatur"],
        "category": "Sekolah",
        "sublabel": "Jl. LU Adisucipto, Manahan",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5558,
        "lon": 110.8024,
    },
    {
        "slug": "sman-7-surakarta",
        "name": "SMA Negeri 7 Surakarta",
        "aliases": ["SMA 7", "SMAN 7", "SMAN 7 Solo", "Smaptu"],
        "category": "Sekolah",
        "sublabel": "Jl. Mr. Muh. Yamin, Serengan",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5752,
        "lon": 110.8120,
    },
    {
        "slug": "smpn-1-surakarta",
        "name": "SMP Negeri 1 Surakarta",
        "aliases": ["SMP 1", "SMPN 1", "SMPN 1 Solo", "Spensa"],
        "category": "Sekolah",
        "sublabel": "Jl. MT Haryono, Manahan",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5653,
        "lon": 110.8147,
    },
    {
        "slug": "uns-kentingan",
        "name": "Universitas Sebelas Maret (UNS Kentingan)",
        "aliases": ["UNS", "Kampus UNS", "UNS Kentingan", "Kentingan"],
        "category": "Kampus",
        "sublabel": "Jebres, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5588,
        "lon": 110.8565,
    },
    {
        "slug": "ums-pabelan",
        "name": "Universitas Muhammadiyah Surakarta (UMS)",
        "aliases": ["UMS", "Kampus UMS", "UMS Pabelan", "Pabelan"],
        "category": "Kampus",
        "sublabel": "Pabelan, Kartasura",
        "kabupaten_kota": "Kab. Sukoharjo",
        "lat": -7.5581,
        "lon": 110.7703,
    },
    {
        "slug": "isi-surakarta",
        "name": "ISI Surakarta",
        "aliases": ["ISI", "ISI Solo", "Kampus ISI"],
        "category": "Kampus",
        "sublabel": "Mojosongo / Jebres, Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5588,
        "lon": 110.8527,
    },
    {
        "slug": "rs-moewardi",
        "name": "RSUD Dr. Moewardi",
        "aliases": ["RS Moewardi", "Moewardi", "RSDM", "Dr Moewardi"],
        "category": "Kesehatan",
        "sublabel": "Jebres, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5594,
        "lon": 110.8408,
    },
    {
        "slug": "rs-jih-solo",
        "name": "RS JIH Solo",
        "aliases": ["JIH", "RS JIH", "JIH Solo"],
        "category": "Kesehatan",
        "sublabel": "Jl. Adi Sucipto, Jajar",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5498,
        "lon": 110.7901,
    },
    {
        "slug": "rs-kasih-ibu",
        "name": "RS Kasih Ibu Surakarta",
        "aliases": ["Kasih Ibu", "RS Kasih Ibu"],
        "category": "Kesehatan",
        "sublabel": "Jl. Slamet Riyadi, Purwosari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5632,
        "lon": 110.8017,
    },
    {
        "slug": "rs-dr-oen-kandang-sapi",
        "name": "RS Dr. Oen Kandang Sapi",
        "aliases": ["Dr Oen", "RS Dr Oen", "Oen Kandang Sapi"],
        "category": "Kesehatan",
        "sublabel": "Jl. Brigjen Katamso, Jebres",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5567,
        "lon": 110.8427,
    },
    {
        "slug": "rs-indriati-soba",
        "name": "RS Indriati Solo Baru",
        "aliases": ["Indriati", "RS Indriati", "Indriati Soba"],
        "category": "Kesehatan",
        "sublabel": "Solo Baru, Grogol",
        "kabupaten_kota": "Kab. Sukoharjo",
        "lat": -7.6088,
        "lon": 110.8129,
    },
    {
        "slug": "stasiun-balapan",
        "name": "Stasiun Solo Balapan",
        "aliases": ["Balapan", "Solo Balapan", "Stasiun Balapan"],
        "category": "Transportasi",
        "sublabel": "Kestalan, Banjarsari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5567,
        "lon": 110.8213,
    },
    {
        "slug": "stasiun-purwosari",
        "name": "Stasiun Purwosari",
        "aliases": ["Purwosari", "Stasiun Purwosari"],
        "category": "Transportasi",
        "sublabel": "Laweyan, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5646,
        "lon": 110.7995,
    },
    {
        "slug": "stasiun-jebres",
        "name": "Stasiun Solo Jebres",
        "aliases": ["Stasiun Jebres", "Solo Jebres"],
        "category": "Transportasi",
        "sublabel": "Jebres, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5635,
        "lon": 110.8414,
    },
    {
        "slug": "terminal-tirtonadi",
        "name": "Terminal Tirtonadi",
        "aliases": ["Tirtonadi", "Terminal Tirtonadi"],
        "category": "Transportasi",
        "sublabel": "Gilingan, Banjarsari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5515,
        "lon": 110.8180,
    },
    {
        "slug": "bandara-adi-soemarmo",
        "name": "Bandara Adi Soemarmo",
        "aliases": ["Bandara", "Adi Soemarmo", "Bandara Solo", "SOC"],
        "category": "Transportasi",
        "sublabel": "Ngemplak, Boyolali",
        "kabupaten_kota": "Kab. Boyolali",
        "lat": -7.5161,
        "lon": 110.7569,
    },
    {
        "slug": "balai-kota-surakarta",
        "name": "Balai Kota / Koridor Slamet Riyadi",
        "aliases": ["Balai Kota", "Slamet Riyadi", "Pusat Kota", "Gladag"],
        "category": "Pusat Kota",
        "sublabel": "Pasar Kliwon / Banjarsari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5695,
        "lon": 110.8286,
    },
    {
        "slug": "stadion-manahan",
        "name": "Stadion Manahan",
        "aliases": ["Manahan", "Stadion Manahan"],
        "category": "Kawasan",
        "sublabel": "Manahan, Banjarsari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5559,
        "lon": 110.8065,
    },
    {
        "slug": "the-park-solo-baru",
        "name": "Kawasan Solo Baru (The Park)",
        "aliases": ["Solo Baru", "Soba", "The Park", "The Park Solo Baru", "Grogol"],
        "category": "Pusat Bisnis",
        "sublabel": "Grogol, Kab. Sukoharjo",
        "kabupaten_kota": "Kab. Sukoharjo",
        "lat": -7.6010,
        "lon": 110.8125,
    },
    {
        "slug": "de-tjolomadoe",
        "name": "De Tjolomadoe / Colomadu",
        "aliases": ["Colomadu", "De Tjolomadoe", "Tjolomadoe"],
        "category": "Kawasan Barat",
        "sublabel": "Colomadu, Kab. Karanganyar",
        "kabupaten_kota": "Kab. Karanganyar",
        "lat": -7.5345,
        "lon": 110.7495,
    },
    {
        "slug": "tugu-kartasura",
        "name": "Tugu Kartasura",
        "aliases": ["Kartasura", "Tugu Kartasura"],
        "category": "Gerbang Barat",
        "sublabel": "Kartasura, Kab. Sukoharjo",
        "kabupaten_kota": "Kab. Sukoharjo",
        "lat": -7.5553,
        "lon": 110.7410,
    },
    {
        "slug": "flyover-palur",
        "name": "Flyover Palur",
        "aliases": ["Palur", "Flyover Palur", "Jaten"],
        "category": "Gerbang Timur",
        "sublabel": "Jaten, Kab. Karanganyar",
        "kabupaten_kota": "Kab. Karanganyar",
        "lat": -7.5713,
        "lon": 110.8758,
    },
    {
        "slug": "pasar-gede",
        "name": "Pasar Gede Hardjonagoro",
        "aliases": ["Pasar Gede", "Sudiroprajan"],
        "category": "Pusat Kota",
        "sublabel": "Jebres, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5687,
        "lon": 110.8316,
    },
    {
        "slug": "mojosongo",
        "name": "Kawasan Mojosongo",
        "aliases": ["Mojosongo"],
        "category": "Kawasan",
        "sublabel": "Jebres, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5372,
        "lon": 110.8365,
    },
    {
        "slug": "banyuanyar",
        "name": "Kawasan Banyuanyar",
        "aliases": ["Banyuanyar"],
        "category": "Kawasan",
        "sublabel": "Banjarsari, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5396,
        "lon": 110.8064,
    },
    {
        "slug": "sumber",
        "name": "Kawasan Sumber",
        "aliases": ["Sumber"],
        "category": "Kawasan",
        "sublabel": "Banjarsari, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5435,
        "lon": 110.8152,
    },
    {
        "slug": "gentan-baki",
        "name": "Kawasan Gentan / Baki",
        "aliases": ["Gentan", "Baki"],
        "category": "Kawasan",
        "sublabel": "Baki, Kab. Sukoharjo",
        "kabupaten_kota": "Kab. Sukoharjo",
        "lat": -7.5890,
        "lon": 110.7850,
    },
    {
        "slug": "fajar-indah",
        "name": "Kawasan Fajar Indah / Jajar",
        "aliases": ["Fajar Indah", "Jajar"],
        "category": "Kawasan",
        "sublabel": "Laweyan / Baturan",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5528,
        "lon": 110.7872,
    },
    {
        "slug": "ngoresan-kentingan",
        "name": "Kawasan Ngoresan / Kentingan",
        "aliases": ["Ngoresan", "Belakang UNS"],
        "category": "Kampus",
        "sublabel": "Jebres, Kota Surakarta",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5562,
        "lon": 110.8588,
    },
    {
        "slug": "solo-paragon",
        "name": "Solo Paragon / Mangkunegaran",
        "aliases": ["Solo Paragon", "Paragon", "Mangkunegaran"],
        "category": "Pusat Kota",
        "sublabel": "Mangkubumen, Banjarsari",
        "kabupaten_kota": "Kota Surakarta",
        "lat": -7.5656,
        "lon": 110.8087,
    },
]

SMAN1_LAT = -7.5582
SMAN1_LON = 110.8266


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def _load_duckdb_cells(duckdb_path: Path) -> list[dict[str, Any]]:
    con = duckdb.connect(str(duckdb_path), read_only=True)
    try:
        rows = con.execute(
            """
            SELECT h3_id, zone_name, kelurahan_name, kecamatan_name, kabupaten_kota,
                   region_type, lat, lon, cost_index, flood_risk_level, dist_campus_km
            FROM h3_cells
            """
        ).fetchall()
    finally:
        con.close()

    return [
        {
            "h3_id": str(r[0]),
            "zone_name": str(r[1] or ""),
            "kelurahan_name": str(r[2] or ""),
            "kecamatan_name": str(r[3] or ""),
            "kabupaten_kota": str(r[4] or ""),
            "region_type": str(r[5] or "penyangga"),
            "lat": float(r[6]),
            "lon": float(r[7]),
            "cost_index": float(r[8] or 40.0),
            "flood_risk_level": str(r[9] or "rendah"),
            "dist_campus_km": float(r[10] or 5.0),
        }
        for r in rows
    ]


def _resolve_valid_h3(lat: float, lon: float, cells: list[dict[str, Any]], cell_ids: set[str]) -> str:
    direct = h3.latlng_to_cell(lat, lon, 9)
    if direct in cell_ids:
        return direct
    nearest = min(cells, key=lambda c: _haversine_km(lat, lon, c["lat"], c["lon"]))
    return nearest["h3_id"]


def _format_rp_short(price: int) -> str:
    if price >= 1_000_000_000:
        return f"{price / 1_000_000_000:.2f} M".replace(".", ",")
    return f"{price / 1_000_000:.0f} jt"


def _round_price(raw: float, step: int) -> int:
    return max(step, int(round(raw / step) * step))


def _build_listing_dict(
    rng: random.Random,
    cell: dict[str, Any],
    agent_id: str,
    prop_type: str,
    tx_type: str,
    forced_land_range: tuple[int, int] | None = None,
    moderation_status: str = "approved",
) -> dict[str, Any]:
    cost_factor = 0.65 + (cell["cost_index"] / 100.0) * 1.15
    if cell["region_type"] == "kota":
        cost_factor *= 1.18

    area_label = cell["kelurahan_name"] or cell["zone_name"] or cell["kecamatan_name"] or cell["kabupaten_kota"]
    street_names = [
        "Jl. Melati", "Jl. Kenanga", "Jl. Anggrek", "Jl. Cempaka", "Jl. Flamboyan",
        "Jl. Mawar", "Jl. Srikaya", "Jl. Pandan", "Jl. Wijayakusuma", "Jl. Teratai",
    ]
    road_hint = f"{rng.choice(street_names)} No. {rng.randint(4, 88)}, {area_label}"

    if prop_type == "tanah":
        tx_type = "jual"
        lo, hi = forced_land_range or (120, 460)
        land = float(rng.randrange(lo, hi + 1, 10))
        building = 0.0
        beds = 0
        baths = 0
        price_per_m2 = rng.uniform(2_200_000, 4_200_000) * cost_factor
        if cell["region_type"] == "penyangga":
            price_per_m2 *= 0.72
        price = _round_price(land * price_per_m2, 25_000_000)
        price_period = "total"
        title = f"Tanah Kavling SHM {int(land)} m² di {area_label}"
        desc = (
            f"Kavling siap bangun akses mobil simpangan di kawasan {area_label}, {cell['kabupaten_kota']}. "
            f"Data dummy simulasi TerasSolo (harga dikalibrasi indeks biaya lokal)."
        )
    elif prop_type == "kos":
        tx_type = "sewa"
        land = float(rng.randrange(110, 260, 10))
        building = float(rng.randrange(90, 220, 10))
        beds = 1
        baths = 1
        monthly = rng.uniform(750_000, 1_900_000) * (0.85 + cell["cost_index"] / 200.0)
        price = _round_price(monthly, 50_000)
        price_period = "bulan"
        title = f"Kos Eksklusif Kamar Mandi Dalam — {area_label}".replace("—", "di")
        desc = (
            f"Kamar kos bersih dengan parkir motor aman dan akses Wi-Fi di {area_label}. "
            f"Dekat fasilitas harian dan kampus utama (data dummy TerasSolo)."
        )
    elif prop_type == "kontrakan":
        tx_type = "sewa"
        lo, hi = forced_land_range or (72, 160)
        land = float(rng.randrange(lo, hi + 1, 6))
        building = float(min(land, rng.randrange(48, 120, 6)))
        beds = rng.randint(2, 3)
        baths = rng.randint(1, 2)
        yearly = rng.uniform(16_000_000, 38_000_000) * cost_factor
        price = _round_price(yearly, 1_000_000)
        price_period = "tahun"
        title = f"Kontrakan Keluarga {beds} KT di {area_label}"
        desc = (
            f"Hunian sewa tahunan {beds} kamar tidur dengan carport dan lingkungan tenang di {area_label}. "
            f"Cocok untuk keluarga muda atau pekerja remote (data dummy TerasSolo)."
        )
    else:  # rumah
        if tx_type == "sewa":
            lo, hi = forced_land_range or (84, 180)
            land = float(rng.randrange(lo, hi + 1, 6))
            building = float(min(land, rng.randrange(54, 140, 6)))
            beds = rng.randint(2, 4)
            baths = rng.randint(1, 2)
            yearly = rng.uniform(22_000_000, 52_000_000) * cost_factor
            price = _round_price(yearly, 1_000_000)
            price_period = "tahun"
            title = f"Rumah Sewa Siap Huni {beds} KT di {area_label}"
        else:
            lo, hi = forced_land_range or (90, 260)
            land = float(rng.randrange(lo, hi + 1, 10))
            building = float(min(land * 1.15, rng.randrange(60, 185, 5)))
            beds = rng.randint(2, 4)
            baths = rng.randint(1, 3)
            raw_sale = rng.uniform(420_000_000, 1_180_000_000) * cost_factor * (0.85 + land / 380.0)
            price = _round_price(raw_sale, 25_000_000)
            price_period = "total"
            title = f"Rumah Minimalis {beds} KT LT {int(land)} m² di {area_label}"
        desc = (
            f"Hunian {beds} KT / {baths} KM dengan akses jalan memadai di {area_label}, {cell['kabupaten_kota']}. "
            f"Listing dummy simulasi TerasSolo terkalibrasi indeks biaya lokal ({_format_rp_short(price)})."
        )

    lat_jitter = rng.uniform(-0.0011, 0.0011)
    lon_jitter = rng.uniform(-0.0011, 0.0011)

    return {
        "agent_id": agent_id,
        "title": title,
        "property_type": prop_type,
        "transaction_type": tx_type,
        "price_idr": price,
        "price_period": price_period,
        "land_area_m2": land,
        "building_area_m2": building,
        "bedrooms": beds,
        "bathrooms": baths,
        "address_hint": road_hint,
        "kabupaten_kota": cell["kabupaten_kota"],
        "kecamatan_name": cell["kecamatan_name"],
        "kelurahan_name": cell["kelurahan_name"],
        "lat": round(cell["lat"] + lat_jitter, 6),
        "lon": round(cell["lon"] + lon_jitter, 6),
        "h3_id": cell["h3_id"],
        "description": desc,
        "contact_url": f"https://wa.me/6281227101001?text=Halo%20TerasSolo%2C%20saya%20minat%20listing%20{area_label.replace(' ', '%20')}",
        "availability_status": "tersedia",
        "moderation_status": moderation_status,
        "moderation_note": "Listing dummy terkurasi awal" if moderation_status == "approved" else "Menunggu tinjauan admin",
        "is_dummy": True,
    }


def seed_database(db: Session, duckdb_path: Path = DEFAULT_DUCKDB_PATH) -> dict[str, int]:
    """Idempotently seed demo users, curated anchors, and 120 realistic dummy listings."""
    cells = _load_duckdb_cells(duckdb_path)
    cell_ids = {c["h3_id"] for c in cells}

    # 1. Users
    users_by_email: dict[str, User] = {}
    users_created = 0
    for u in DEMO_USERS:
        existing = db.scalar(select(User).where(func.lower(User.email) == u["email"].lower()))
        if existing is None:
            existing = User(
                email=u["email"],
                full_name=u["full_name"],
                password_hash=hash_password(u["password"]),
                role=u["role"],
                phone=u["phone"],
                agency_name=u["agency_name"],
                is_active=True,
            )
            db.add(existing)
            db.flush()
            users_created += 1
        users_by_email[u["email"]] = existing

    admin_user = users_by_email["admin@terassolo.local"]
    agent_solo = users_by_email["agen.solo@terassolo.local"]
    agent_penyangga = users_by_email["agen.penyangga@terassolo.local"]

    # 2. Curated Anchor Landmarks
    anchors_created = 0
    for a in CURATED_ANCHORS:
        existing_anchor = db.scalar(select(AnchorLandmark).where(AnchorLandmark.slug == a["slug"]))
        if existing_anchor is None:
            valid_h3 = _resolve_valid_h3(a["lat"], a["lon"], cells, cell_ids)
            db.add(
                AnchorLandmark(
                    slug=a["slug"],
                    name=a["name"],
                    aliases_json=json.dumps(a["aliases"], ensure_ascii=False),
                    category=a["category"],
                    sublabel=a["sublabel"],
                    kabupaten_kota=a["kabupaten_kota"],
                    lat=a["lat"],
                    lon=a["lon"],
                    h3_id=valid_h3,
                    is_verified=True,
                    created_by_user_id=admin_user.id,
                )
            )
            anchors_created += 1
    db.flush()

    # 3. 120 realistic dummy listings (only seed when table is empty)
    existing_listings = db.scalar(select(func.count(PropertyListing.id))) or 0
    listings_created = 0
    if existing_listings == 0:
        rng = random.Random(42)

        near_sman1 = [c for c in cells if _haversine_km(c["lat"], c["lon"], SMAN1_LAT, SMAN1_LON) <= 2.0]
        kota_far = [
            c for c in cells
            if c["region_type"] == "kota" and _haversine_km(c["lat"], c["lon"], SMAN1_LAT, SMAN1_LON) > 2.2
        ]
        penyangga_safe = [
            c for c in cells
            if c["region_type"] == "penyangga"
            and c["flood_risk_level"] in {"rendah", "sedang"}
            and _haversine_km(c["lat"], c["lon"], SMAN1_LAT, SMAN1_LON) > 2.5
        ]
        all_penyangga = [
            c for c in cells
            if c["region_type"] == "penyangga" and _haversine_km(c["lat"], c["lon"], SMAN1_LAT, SMAN1_LON) > 2.5
        ]
        near_campus = [c for c in cells if c["dist_campus_km"] <= 2.2]
        sukoharjo_cells = [c for c in all_penyangga if "Sukoharjo" in c["kabupaten_kota"]]
        karanganyar_cells = [c for c in all_penyangga if "Karanganyar" in c["kabupaten_kota"]]
        boyolali_cells = [c for c in all_penyangga if "Boyolali" in c["kabupaten_kota"]]

        rng.shuffle(near_sman1)
        rng.shuffle(kota_far)
        rng.shuffle(penyangga_safe)
        rng.shuffle(near_campus)
        rng.shuffle(sukoharjo_cells)
        rng.shuffle(karanganyar_cells)
        rng.shuffle(boyolali_cells)

        def _pick_agent(cell: dict[str, Any]) -> str:
            return agent_solo.id if cell["region_type"] == "kota" else agent_penyangga.id

        plan: list[dict[str, Any]] = []

        # A. 12 listings near SMA Negeri 1 Surakarta (<= 2.0 km):
        #    INVARIANT: strictly NO tanah >= 300 m2 here! Houses/kontrakan/kos/small plots 90-210 m2 only.
        for i in range(12):
            c = near_sman1[i % len(near_sman1)]
            if i < 6:
                item = _build_listing_dict(rng, c, _pick_agent(c), "rumah", "jual", forced_land_range=(90, 210))
            elif i < 9:
                item = _build_listing_dict(rng, c, _pick_agent(c), "kontrakan", "sewa", forced_land_range=(84, 150))
            elif i < 11:
                item = _build_listing_dict(rng, c, _pick_agent(c), "rumah", "sewa", forced_land_range=(90, 160))
            else:
                item = _build_listing_dict(rng, c, _pick_agent(c), "tanah", "jual", forced_land_range=(120, 210))
            plan.append(item)

        # B. 20 kos listings near UNS & UMS campuses
        for i in range(20):
            c = near_campus[i % len(near_campus)]
            if _haversine_km(c["lat"], c["lon"], SMAN1_LAT, SMAN1_LON) <= 2.0:
                c = near_campus[(i + 5) % len(near_campus)]
            plan.append(_build_listing_dict(rng, c, _pick_agent(c), "kos", "sewa"))

        # C. 30 Kota Surakarta listings (> 2.2 km from SMA 1)
        for i in range(30):
            c = kota_far[i % len(kota_far)]
            if i < 14:
                pt, tx = "rumah", "jual"
            elif i < 20:
                pt, tx = "rumah", "sewa"
            elif i < 26:
                pt, tx = "kontrakan", "sewa"
            else:
                pt, tx = "tanah", "jual"
            plan.append(_build_listing_dict(rng, c, _pick_agent(c), pt, tx, forced_land_range=(120, 280) if pt == "tanah" else None))

        # D. 22 Kab. Sukoharjo listings (including large tanah >= 300 m2)
        for i in range(22):
            c = sukoharjo_cells[i % len(sukoharjo_cells)]
            if i < 8:
                item = _build_listing_dict(rng, c, _pick_agent(c), "tanah", "jual", forced_land_range=(300, 580))
            elif i < 16:
                item = _build_listing_dict(rng, c, _pick_agent(c), "rumah", "jual")
            elif i < 19:
                item = _build_listing_dict(rng, c, _pick_agent(c), "kontrakan", "sewa")
            else:
                item = _build_listing_dict(rng, c, _pick_agent(c), "rumah", "sewa")
            plan.append(item)

        # E. 20 Kab. Karanganyar listings (Colomadu, Palur, Jaten, Gondangrejo)
        for i in range(20):
            c = karanganyar_cells[i % len(karanganyar_cells)]
            if i < 8:
                item = _build_listing_dict(rng, c, _pick_agent(c), "tanah", "jual", forced_land_range=(300, 620))
            elif i < 15:
                item = _build_listing_dict(rng, c, _pick_agent(c), "rumah", "jual")
            else:
                item = _build_listing_dict(rng, c, _pick_agent(c), "kontrakan", "sewa")
            plan.append(item)

        # F. 12 Kab. Boyolali listings (Ngemplak / Bandara)
        for i in range(12):
            c = boyolali_cells[i % len(boyolali_cells)]
            if i < 5:
                item = _build_listing_dict(rng, c, _pick_agent(c), "tanah", "jual", forced_land_range=(310, 600))
            elif i < 10:
                item = _build_listing_dict(rng, c, _pick_agent(c), "rumah", "jual")
            else:
                item = _build_listing_dict(rng, c, _pick_agent(c), "kontrakan", "sewa")
            plan.append(item)

        # G. 4 pending listings for Admin moderation queue demonstration
        pending_pool = [kota_far[0], sukoharjo_cells[0], karanganyar_cells[0], boyolali_cells[0]]
        for i, c in enumerate(pending_pool):
            pt = ["rumah", "tanah", "kontrakan", "kos"][i]
            tx = "jual" if pt in {"rumah", "tanah"} else "sewa"
            item = _build_listing_dict(
                rng,
                c,
                _pick_agent(c),
                pt,
                tx,
                forced_land_range=(150, 260) if pt == "tanah" else None,
                moderation_status="pending",
            )
            item["title"] = f"[Menunggu Kurasi] {item['title']}"
            plan.append(item)

        for item in plan:
            db.add(PropertyListing(**item))
            listings_created += 1

    db.commit()
    return {
        "users_created": users_created,
        "anchors_created": anchors_created,
        "listings_created": listings_created,
    }


def main() -> None:
    Base.metadata.create_all(bind=resolve_engine())
    from backend.db import _resolve_session_factory

    factory = _resolve_session_factory()
    with factory() as db:
        summary = seed_database(db)
        print("Seed summary:", summary)


if __name__ == "__main__":
    main()
