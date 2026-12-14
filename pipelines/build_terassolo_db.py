"""Build TerasSolo DuckDB spatial & ML feature store for Solo Raya residential discovery.

Combines:
1. Overture Maps 2026-11-18.0 (places, roads, buildings, administrative counties)
   - Reuses cached 110.75..110.89 parquets and incrementally fetches west strip (110.715..110.7505)
     to include Tugu Kartasura & western Colomadu.
2. Foursquare Open Source Places (reuses cache + west strip)
3. OpenStreetMap Overpass POIs + Major Waterways (for river flood proximity across all Solo Raya)
4. Pemkot Surakarta Geoportal RDTR, Halte BST, Perwali 24/2024 (enrichment inside Kota Surakarta)
5. CARTO Data Observatory WorldPop 2025 (100m) & VIIRS Nighttime Lights 2025 (reuses cache + west strip)
6. Unsupervised K-Means (k=5) Neighborhood Archetypes across all active Solo Raya H3 Res-9 cells
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

import duckdb
import h3
import httpx
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
DB_PATH = PROCESSED_DIR / "terassolo.duckdb"

OVERTURE_RELEASE = "2026-11-18.0"
FSQ_HF_RELEASE = "2026-11-17"
FSQ_HF_URL = f"hf://datasets/foursquare/fsq-os-places/release/dt={FSQ_HF_RELEASE}/places/parquet/*.parquet"
FSQ_FALLBACK_RELEASE = "2025-02-06"
FSQ_FALLBACK_URL = f"https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/fused/fsq-os-places/{FSQ_FALLBACK_RELEASE}/places/69.parquet"
FSQ_MIN_REFRESH_DATE = "2020-01-01"

OVERPASS_MIRRORS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

H3_RES = 9
# Expanded Solo Raya Core Agglomeration bbox (includes Tugu Kartasura & Colomadu West -> Palur/Jaten & Solo Baru)
SOLO_RAYA_BBOX = {"xmin": 110.715, "xmax": 110.890, "ymin": -7.620, "ymax": -7.510}
WEST_STRIP_BBOX = {"xmin": 110.715, "xmax": 110.7505, "ymin": -7.620, "ymax": -7.510}

PERWALI_TIER_MAP = {"A": 4, "B": 3, "C": 2, "D": 1}
PERWALI_TIER_LABEL = {4: "Zona A", 3: "Zona B", 2: "Zona C", 1: "Zona D"}
PERWALI_NSR_JT = {4: 4.4, 3: 2.8, 2: 2.2, 1: 1.2}

# 16 named Solo Raya commuter zones (7 Kota Surakarta + 9 Penyangga)
SOLO_RAYA_ZONES: list[tuple[str, str, float, float]] = [
    # Kota Surakarta
    ("Koridor Slamet Riyadi", "Kota Surakarta", -7.5675, 110.8180),
    ("Kawasan UNS Kentingan", "Kota Surakarta", -7.5588, 110.8565),
    ("Pasar Gede & Balapan", "Kota Surakarta", -7.5682, 110.8305),
    ("Laweyan & Purwosari", "Kota Surakarta", -7.5655, 110.7935),
    ("Manahan & Banjarsari", "Kota Surakarta", -7.5540, 110.8065),
    ("Serengan & Pasar Kliwon", "Kota Surakarta", -7.5815, 110.8255),
    ("Jebres & Mojosongo", "Kota Surakarta", -7.5475, 110.8440),
    # Penyangga Solo Raya
    ("Kartasura & Tugu", "Kab. Sukoharjo", -7.5553, 110.7350),
    ("UMS & Pabelan", "Kab. Sukoharjo", -7.5581, 110.7703),
    ("Solo Baru & Grogol", "Kab. Sukoharjo", -7.6010, 110.8125),
    ("Baki & Sekitarnya", "Kab. Sukoharjo", -7.6060, 110.7740),
    ("Mojolaban", "Kab. Sukoharjo", -7.5880, 110.8690),
    ("Colomadu", "Kab. Karanganyar", -7.5345, 110.7485),
    ("Jaten & Palur", "Kab. Karanganyar", -7.5695, 110.8780),
    ("Gondangrejo Selatan", "Kab. Karanganyar", -7.5140, 110.8360),
    ("Ngemplak & Bandara", "Kab. Boyolali", -7.5165, 110.7640),
]

# BPBD Kota Surakarta kelurahan flood risk baseline (normalized uppercase without spaces)
BPBD_HIGH_KEL = {
    "SEMANGGI",
    "SANGKRAH",
    "KEDUNGLUMBU",
    "JOYOSURAN",
    "PASARKLIWON",
    "SEWU",
    "PUCANGSAWIT",
    "GANDEKAN",
    "KADIPIRO",
    "BUMI",
}
BPBD_MED_KEL = {
    "SUMBER",
    "BANYUANYAR",
    "GILINGAN",
    "NUSUKAN",
    "MOJOSONGO",
    "JEBRES",
    "SUDIROPRADJAN",
    "SUDIROPRAJAN",
    "KAMPUNGBARU",
    "PAJANG",
    "TIPES",
    "JOYOTAKAN",
    "JOYONTAKAN",
    "LAWEYAN",
    "SERENGAN",
}

BOTTLENECK_POINTS = [
    (
        "bn_pasar_nongko",
        "Perlintasan KA Pasar Nongko",
        "perlintasan_ka",
        -7.5596,
        110.8147,
        "Perlintasan sebidang KA frekuensi tinggi (KRL & KA jarak jauh), antrean padat di jam berangkat/pulang kerja.",
    ),
    (
        "bn_sparman_cokro",
        "Koridor Perlintasan S. Parman / Pasar Legi",
        "perlintasan_ka",
        -7.5632,
        110.8286,
        "Simpul padat dekat perlintasan rel dan aktivitas pasar pagi.",
    ),
    (
        "bn_tugu_kartasura",
        "Simpang Tugu Kartasura",
        "gerbang_komuter",
        -7.5553,
        110.7410,
        "Pertemuan arus Semarang, Jogja, dan Solo Barat dengan volume kendaraan berat tinggi.",
    ),
    (
        "bn_pabelan_ums",
        "Koridor Pabelan / UMS",
        "gerbang_komuter",
        -7.5581,
        110.7703,
        "Kepadatan komuter mahasiswa dan arus utama Jl. Ahmad Yani Kartasura menuju Solo.",
    ),
    (
        "bn_bacem_soba",
        "Jembatan Bacem & Bundaran Solo Baru",
        "gerbang_komuter",
        -7.5965,
        110.8130,
        "Gerbang komuter selatan menuju Solo Baru dan Sukoharjo yang padat pada jam sibuk.",
    ),
    (
        "bn_gilingan_balapan",
        "Simpang Gilingan & Proliman Balapan",
        "simpul_padat",
        -7.5572,
        110.8229,
        "Pertemuan arus Stasiun Balapan, Terminal Tirtonadi, dan kawasan Masjid Raya Sheikh Zayed.",
    ),
    (
        "bn_palur_jaten",
        "Simpang Flyover Palur",
        "gerbang_komuter",
        -7.5686,
        110.8732,
        "Gerbang komuter timur dari Karanganyar menuju UNS dan pusat Kota Solo.",
    ),
]

CURATED_ANCHOR_PRESETS = [
    ("anchor_balaikota", "Balai Kota / Koridor Slamet Riyadi", "Pusat Kota Surakarta", "Pusat Kota", -7.5695, 110.8286),
    ("anchor_uns", "Universitas Sebelas Maret (UNS Kentingan)", "Jebres, Kota Surakarta", "Kampus", -7.5588, 110.8565),
    ("anchor_ums", "Universitas Muhammadiyah Surakarta (UMS)", "Pabelan, Kartasura", "Kampus", -7.5581, 110.7703),
    ("anchor_balapan", "Stasiun Solo Balapan", "Kestalan, Banjarsari", "Transportasi", -7.5567, 110.8213),
    ("anchor_soba", "Kawasan Solo Baru (The Park)", "Grogol, Kab. Sukoharjo", "Pusat Bisnis", -7.6010, 110.8125),
    ("anchor_colomadu", "De Tjolomadoe / Colomadu", "Colomadu, Kab. Karanganyar", "Kawasan Barat", -7.5345, 110.7495),
    ("anchor_kartasura", "Tugu Kartasura", "Kartasura, Kab. Sukoharjo", "Gerbang Barat", -7.5553, 110.7410),
    ("anchor_bandara", "Bandara Adi Soemarmo", "Ngemplak, Kab. Boyolali", "Transportasi", -7.5161, 110.7569),
    ("anchor_moewardi", "RSUD Dr. Moewardi", "Jebres, Kota Surakarta", "Kesehatan", -7.5594, 110.8408),
]

# Fallback major river polylines if Overpass waterways fetch is unavailable
FALLBACK_RIVER_POLYLINES: list[tuple[str, list[tuple[float, float]]]] = [
    (
        "Sungai Bengawan Solo",
        [
            (-7.618, 110.848),
            (-7.598, 110.849),
            (-7.584, 110.851),
            (-7.568, 110.858),
            (-7.555, 110.866),
            (-7.536, 110.866),
            (-7.515, 110.861),
        ],
    ),
    (
        "Kali Pepe",
        [
            (-7.532, 110.755),
            (-7.542, 110.785),
            (-7.550, 110.812),
            (-7.558, 110.824),
            (-7.567, 110.834),
            (-7.575, 110.845),
            (-7.581, 110.851),
        ],
    ),
    (
        "Kali Anyar",
        [
            (-7.530, 110.790),
            (-7.542, 110.808),
            (-7.549, 110.819),
            (-7.552, 110.835),
            (-7.558, 110.855),
        ],
    ),
    (
        "Kali Premulung / Buntung",
        [
            (-7.565, 110.742),
            (-7.572, 110.768),
            (-7.579, 110.795),
            (-7.585, 110.816),
            (-7.589, 110.838),
            (-7.590, 110.850),
        ],
    ),
]


def _normalize_url(val: object) -> str:
    s = str(val or "").strip()
    if not s or s.lower() in ("none", "nan", "null"):
        return ""
    if s.startswith(("http://", "https://")):
        return s
    return f"https://{s}"


def _normalize_social(instagram: object = "", facebook_id: object = "", raw_social: object = "") -> str:
    raw = str(raw_social or "").strip()
    if raw and raw.lower() not in ("none", "nan", "null"):
        return _normalize_url(raw)
    ig = str(instagram or "").strip()
    if ig and ig.lower() not in ("none", "nan", "null"):
        if ig.startswith(("http://", "https://")):
            return ig
        handle = ig.lstrip("@").strip("/")
        if handle:
            return f"https://instagram.com/{handle}"
    fb = str(facebook_id or "").strip()
    if fb and fb.lower() not in ("none", "nan", "null", "0"):
        if fb.startswith(("http://", "https://")):
            return fb
        return f"https://facebook.com/{fb}"
    return ""


def _extract_osm_contact_meta(tags: dict) -> dict[str, str]:
    addr_full = str(tags.get("addr:full") or "").strip()
    if not addr_full:
        street = str(tags.get("addr:street") or "").strip()
        houseno = str(tags.get("addr:housenumber") or "").strip()
        addr_full = f"{street} {houseno}".strip()
    phone = str(tags.get("contact:phone") or tags.get("phone") or "").strip()
    website = _normalize_url(tags.get("contact:website") or tags.get("website") or "")
    ig = str(tags.get("contact:instagram") or tags.get("instagram") or "").strip()
    fb = str(tags.get("contact:facebook") or tags.get("facebook") or "").strip()
    social = _normalize_social(instagram=ig, raw_social=fb if fb.startswith("http") else "")
    return {
        "address": addr_full,
        "phone": phone,
        "website": website,
        "social": social,
        "updated_at": "",
    }


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def _nearest_zone_and_kab(lat: float, lon: float, in_surakarta: bool) -> tuple[str, str]:
    best_name = SOLO_RAYA_ZONES[0][0]
    best_kab = SOLO_RAYA_ZONES[0][1]
    best_dist = float("inf")
    candidates = [z for z in SOLO_RAYA_ZONES if (z[1] == "Kota Surakarta") == in_surakarta]
    for name, kab, zlat, zlon in candidates:
        d = (lat - zlat) ** 2 + (lon - zlon) ** 2
        if d < best_dist:
            best_dist = d
            best_name = name
            best_kab = kab
    return best_name, best_kab


def _norm_solo_road_name(raw: str) -> str:
    s = str(raw).upper()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"^(JALAN|JLN\.?|JL\.?)\s*", "", s)
    s = re.sub(r"\b(JENDRAL|JENDERAL|JEND\.?)\b", "JEND", s)
    s = re.sub(r"\b(KOLONEL|KOL\.?)\b", "KOL", s)
    s = re.sub(r"\b(INSINYUR|IR\.?)\b", "IR", s)
    s = re.sub(r"\b(DOKTER|DR\.?)\b", "DR", s)
    s = re.sub(r"\b(AHMAD|ACHMAD|A\.?)\s+YANI\b", "AHMAD YANI", s)
    s = re.sub(r"\b(SUTOMO|SOETOMO)\b", "SUTOMO", s)
    s = re.sub(r"\b(SUDIRMAN|SOEDIRMAN)\b", "SUDIRMAN", s)
    s = re.sub(r"\b(SOEPRAPTO|SUPRAPTO)\b", "SUPRAPTO", s)
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def fetch_or_load_overture_soloraya() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict, dict[str, dict]]:
    """Reuse existing 110.75..110.89 Overture caches and merge incremental west strip (110.715..110.7505)."""
    places_out = RAW_DIR / "overture_places_soloraya.parquet"
    roads_out = RAW_DIR / "overture_roads_soloraya.parquet"
    bld_out = RAW_DIR / "overture_buildings_soloraya.parquet"
    counties_out = RAW_DIR / "soloraya_counties.geojson"
    boundary_path = RAW_DIR / "surakarta_boundary.geojson"

    boundary_fc = json.loads(boundary_path.read_text(encoding="utf-8"))

    need_s3 = not (places_out.exists() and roads_out.exists() and bld_out.exists() and counties_out.exists())
    con = None
    if need_s3:
        con = duckdb.connect()
        con.execute(
            "INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; "
            "SET s3_region='us-west-2'; SET geometry_always_xy = true;"
        )

    # 1. Places
    if places_out.exists():
        print("[ETL] Loading cached Solo Raya Overture places...")
        df_places = pd.read_parquet(places_out)
    else:
        assert con is not None
        base_places = pd.read_parquet(RAW_DIR / "overture_places_solo.parquet")
        print(f"[ETL] Fetching west-strip Overture {OVERTURE_RELEASE} places ({WEST_STRIP_BBOX['xmin']}..{WEST_STRIP_BBOX['xmax']})...")
        places_url = f"s3://overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme=places/type=place/*"
        df_west_places = con.execute(
            f"""
            SELECT
                id,
                coalesce(names.primary, '') AS name,
                coalesce(basic_category, '') AS basic_category,
                coalesce(taxonomy.primary, '') AS taxonomy_primary,
                coalesce(confidence, 0.5) AS confidence,
                (bbox.xmin + bbox.xmax) / 2.0 AS lon,
                (bbox.ymin + bbox.ymax) / 2.0 AS lat,
                coalesce(addresses[1].freeform, '') AS address,
                coalesce(phones[1], '') AS phone,
                coalesce(websites[1], '') AS website,
                coalesce(socials[1], '') AS social,
                coalesce(left(cast(sources[1].update_time AS VARCHAR), 10), '') AS updated_at
            FROM read_parquet('{places_url}', filename=true, hive_partitioning=1)
            WHERE bbox.xmin >= {WEST_STRIP_BBOX['xmin']} AND bbox.xmax <= {WEST_STRIP_BBOX['xmax']}
              AND bbox.ymin >= {WEST_STRIP_BBOX['ymin']} AND bbox.ymax <= {WEST_STRIP_BBOX['ymax']}
            """
        ).df()
        df_west_places["address"] = df_west_places["address"].fillna("").astype(str).str.strip()
        df_west_places["phone"] = df_west_places["phone"].fillna("").astype(str).str.strip()
        df_west_places["website"] = df_west_places["website"].map(_normalize_url)
        df_west_places["social"] = df_west_places["social"].map(lambda s: _normalize_social(raw_social=s))
        df_west_places["updated_at"] = df_west_places["updated_at"].fillna("").astype(str).str.slice(0, 10)
        df_places = pd.concat([base_places, df_west_places], ignore_index=True).drop_duplicates(subset=["id"])
        df_places.to_parquet(places_out, index=False)
        print(f"[ETL] Merged Solo Raya Overture places: base={len(base_places):,} + west={len(df_west_places):,} -> {len(df_places):,}")

    # 2. Roads
    if roads_out.exists():
        print("[ETL] Loading cached Solo Raya Overture roads...")
        df_roads = pd.read_parquet(roads_out)
    else:
        assert con is not None
        base_roads = pd.read_parquet(RAW_DIR / "overture_roads_solo.parquet")
        print(f"[ETL] Fetching west-strip Overture {OVERTURE_RELEASE} roads...")
        roads_url = f"s3://overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme=transportation/type=segment/*"
        df_west_roads = con.execute(
            f"""
            SELECT
                id,
                subtype,
                coalesce(class, 'unknown') AS class,
                CASE WHEN access_restrictions IS NOT NULL AND len(access_restrictions) > 0 THEN 1 ELSE 0 END AS has_restriction,
                (bbox.xmin + bbox.xmax) / 2.0 AS lon,
                (bbox.ymin + bbox.ymax) / 2.0 AS lat
            FROM read_parquet('{roads_url}', filename=true, hive_partitioning=1)
            WHERE subtype = 'road'
              AND bbox.xmin >= {WEST_STRIP_BBOX['xmin']} AND bbox.xmax <= {WEST_STRIP_BBOX['xmax']}
              AND bbox.ymin >= {WEST_STRIP_BBOX['ymin']} AND bbox.ymax <= {WEST_STRIP_BBOX['ymax']}
            """
        ).df()
        df_roads = pd.concat([base_roads, df_west_roads], ignore_index=True).drop_duplicates(subset=["id"])
        df_roads.to_parquet(roads_out, index=False)
        print(f"[ETL] Merged Solo Raya Overture roads: base={len(base_roads):,} + west={len(df_west_roads):,} -> {len(df_roads):,}")

    # 3. Buildings
    if bld_out.exists():
        print("[ETL] Loading cached Solo Raya Overture buildings...")
        df_buildings = pd.read_parquet(bld_out)
    else:
        assert con is not None
        base_bld = pd.read_parquet(RAW_DIR / "overture_buildings_solo.parquet")
        print(f"[ETL] Fetching west-strip Overture {OVERTURE_RELEASE} buildings...")
        bld_url = f"s3://overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme=buildings/type=building/*"
        df_west_bld = con.execute(
            f"""
            SELECT
                (bbox.xmin + bbox.xmax) / 2.0 AS lon,
                (bbox.ymin + bbox.ymax) / 2.0 AS lat,
                ST_Area_Spheroid(geometry) AS area_m2
            FROM read_parquet('{bld_url}', filename=true, hive_partitioning=1)
            WHERE bbox.xmin >= {WEST_STRIP_BBOX['xmin']} AND bbox.xmax <= {WEST_STRIP_BBOX['xmax']}
              AND bbox.ymin >= {WEST_STRIP_BBOX['ymin']} AND bbox.ymax <= {WEST_STRIP_BBOX['ymax']}
            """
        ).df()
        df_west_bld = df_west_bld[df_west_bld["area_m2"].between(5.0, 100000.0)].reset_index(drop=True)
        df_buildings = pd.concat([base_bld, df_west_bld], ignore_index=True)
        df_buildings.to_parquet(bld_out, index=False)
        print(f"[ETL] Merged Solo Raya Overture buildings: base={len(base_bld):,} + west={len(df_west_bld):,} -> {len(df_buildings):,}")

    # 4. Administrative county polygons (Surakarta, Sukoharjo, Karanganyar, Boyolali)
    if counties_out.exists():
        county_fc = json.loads(counties_out.read_text(encoding="utf-8"))
    else:
        assert con is not None
        print("[ETL] Fetching Solo Raya kabupaten/kota boundaries from Overture divisions...")
        div_url = f"s3://overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme=divisions/type=division_area/*"
        div_df = con.execute(
            f"""
            SELECT
                id,
                coalesce(names.primary, '') AS name,
                ST_AsGeoJSON(geometry) AS geojson
            FROM read_parquet('{div_url}', filename=true, hive_partitioning=1)
            WHERE country = 'ID'
              AND region = 'ID-JT'
              AND subtype = 'county'
              AND lower(coalesce(names.primary, '')) IN ('surakarta', 'sukoharjo', 'karanganyar', 'boyolali')
            """
        ).df()
        features = []
        for _, r in div_df.iterrows():
            features.append(
                {
                    "type": "Feature",
                    "properties": {"id": str(r["id"]), "name": str(r["name"])},
                    "geometry": json.loads(r["geojson"]),
                }
            )
        county_fc = {"type": "FeatureCollection", "features": features}
        counties_out.write_text(json.dumps(county_fc), encoding="utf-8")
        print(f"[ETL] Cached {len(features)} Solo Raya county boundaries.")

    if con is not None:
        con.close()

    county_geoms: dict[str, dict] = {}
    for feat in county_fc.get("features", []):
        cname = str(feat.get("properties", {}).get("name", "")).strip()
        if cname:
            county_geoms[cname.lower()] = feat.get("geometry", {})

    return df_places, df_roads, df_buildings, boundary_fc, county_geoms


def fetch_or_load_fsq_soloraya() -> pd.DataFrame:
    out_path = RAW_DIR / "fsq_places_soloraya.parquet"
    if out_path.exists():
        print("[ETL] Loading cached Solo Raya Foursquare OS Places...")
        return pd.read_parquet(out_path)

    base_fsq = pd.read_parquet(RAW_DIR / "fsq_places_solo.parquet")
    hf_token = (os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN") or "").strip()
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    if hf_token:
        tok_sql = hf_token.replace("'", "''")
        con.execute(f"CREATE SECRET hf_sec (TYPE HUGGINGFACE, TOKEN '{tok_sql}');")
        df_raw = con.execute(
            f"""
            SELECT
                fsq_place_id, coalesce(name, '') AS name, latitude AS lat, longitude AS lon,
                date_refreshed, coalesce(address, '') AS address, coalesce(tel, '') AS phone,
                coalesce(website, '') AS website, coalesce(instagram, '') AS instagram,
                coalesce(cast(facebook_id AS VARCHAR), '') AS facebook_id,
                array_to_string(coalesce(fsq_category_labels, []), ' | ') AS fsq_categories,
                (tel IS NOT NULL OR website IS NOT NULL OR instagram IS NOT NULL) AS has_contact
            FROM read_parquet('{FSQ_HF_URL}')
            WHERE country = 'ID'
              AND longitude BETWEEN {WEST_STRIP_BBOX['xmin']} AND {WEST_STRIP_BBOX['xmax']}
              AND latitude BETWEEN {WEST_STRIP_BBOX['ymin']} AND {WEST_STRIP_BBOX['ymax']}
              AND date_closed IS NULL AND date_refreshed >= '{FSQ_MIN_REFRESH_DATE}'
              AND (unresolved_flags IS NULL OR len(unresolved_flags) = 0)
            """
        ).df()
        rel_tag = FSQ_HF_RELEASE
    else:
        print("[ETL] Fetching west-strip Foursquare OS Places via Source Coop fallback...")
        df_raw = con.execute(
            f"""
            SELECT
                fsq_place_id, coalesce(name, '') AS name, latitude AS lat, longitude AS lon,
                date_refreshed, coalesce(address, '') AS address, coalesce(tel, '') AS phone,
                coalesce(website, '') AS website, coalesce(instagram, '') AS instagram,
                coalesce(cast(facebook_id AS VARCHAR), '') AS facebook_id,
                array_to_string(coalesce(fsq_category_labels, []), ' | ') AS fsq_categories,
                (tel IS NOT NULL OR website IS NOT NULL OR instagram IS NOT NULL) AS has_contact
            FROM read_parquet('{FSQ_FALLBACK_URL}')
            WHERE longitude BETWEEN {WEST_STRIP_BBOX['xmin']} AND {WEST_STRIP_BBOX['xmax']}
              AND latitude BETWEEN {WEST_STRIP_BBOX['ymin']} AND {WEST_STRIP_BBOX['ymax']}
              AND date_closed IS NULL AND date_refreshed >= '{FSQ_MIN_REFRESH_DATE}'
            """
        ).df()
        rel_tag = FSQ_FALLBACK_RELEASE
    con.close()

    rows = []
    for _, r in df_raw.iterrows():
        c = str(r["fsq_categories"]).lower()
        if any(p in c for p in ("private residence", "home (private)", "intersection", "road", "parking", "atm")):
            continue
        bc, tp = "", ""
        if "university" in c or "college" in c:
            bc, tp = "university", "university"
        elif "school" in c:
            bc, tp = "school", "school"
        elif any(k in c for k in ("hospital", "clinic", "doctor", "health", "pharmacy")):
            bc, tp = "office_health", "hospital"
        elif any(k in c for k in ("bank", "office", "government")):
            bc, tp = "office_health", "office_health"
        elif any(k in c for k in ("bus station", "train station", "transit", "airport")):
            bc, tp = "transit", "transit"
        elif any(k in c for k in ("residence hall", "student housing", "dormitory", "boarding house")):
            bc, tp = "dormitory", "dormitory"
        elif any(k in c for k in ("convenience store", "supermarket", "grocery store")):
            bc, tp = "convenience_store", "convenience_store"
        elif any(k in c for k in ("coffee", "café", "cafe", "dining and drinking", "restaurant", "bakery")):
            bc, tp = "restaurant", "restaurant"
        elif any(k in c for k in ("retail", "shopping", "market")):
            bc, tp = "retail", "retail"

        ref_str = str(r["date_refreshed"] or "").strip()
        rows.append(
            {
                "id": f"fsq_{r['fsq_place_id']}",
                "name": str(r["name"]).strip(),
                "basic_category": bc,
                "taxonomy_primary": tp,
                "confidence": 0.85 if bool(r["has_contact"]) else 0.75,
                "lon": float(r["lon"]),
                "lat": float(r["lat"]),
                "osm_building": "",
                "date_refreshed": ref_str,
                "fsq_release": rel_tag,
                "address": str(r["address"] or "").strip(),
                "phone": str(r["phone"] or "").strip(),
                "website": _normalize_url(r["website"]),
                "social": _normalize_social(instagram=r["instagram"], facebook_id=r["facebook_id"]),
                "updated_at": ref_str[:10],
            }
        )
    df_west = pd.DataFrame(rows)
    df_all = pd.concat([base_fsq, df_west], ignore_index=True).drop_duplicates(subset=["id"])
    df_all.to_parquet(out_path, index=False)
    print(f"[ETL] Merged Solo Raya FSQ: base={len(base_fsq):,} + west={len(df_west):,} -> {len(df_all):,}")
    return df_all


def _query_overpass(query: str, timeout_s: float = 40.0) -> list[dict] | None:
    headers = {"User-Agent": "TerasSolo-Research/0.1", "Accept": "application/json"}
    for attempt in range(2):
        for mirror in OVERPASS_MIRRORS:
            try:
                resp = httpx.post(mirror, data={"data": query}, headers=headers, timeout=timeout_s)
                if resp.status_code == 200:
                    return resp.json().get("elements", [])
            except Exception:
                continue
        time.sleep(2.0)
    return None


def fetch_or_load_osm_soloraya() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load cached OSM POIs + west strip, and OSM major waterways across Solo Raya."""
    poi_out = RAW_DIR / "osm_places_soloraya.parquet"
    water_out = RAW_DIR / "osm_waterways_soloraya.parquet"

    if poi_out.exists():
        print("[ETL] Loading cached Solo Raya OSM POIs...")
        df_osm = pd.read_parquet(poi_out)
    else:
        base1 = pd.read_parquet(RAW_DIR / "osm_fresh_solo.parquet")
        base2 = pd.read_parquet(RAW_DIR / "osm_exogenous_solo.parquet")
        bbox_str = f"{WEST_STRIP_BBOX['ymin']},{WEST_STRIP_BBOX['xmin']},{WEST_STRIP_BBOX['ymax']},{WEST_STRIP_BBOX['xmax']}"
        q = f"""[out:json][timeout:30];
(
  nw["amenity"~"school|university|college|hospital|clinic|pharmacy|restaurant|cafe|marketplace|bus_station|place_of_worship"]({bbox_str});
  nw["shop"~"supermarket|convenience|bakery|mall"]({bbox_str});
  nw["railway"~"station|halt"]({bbox_str});
  nw["building"~"dormitory|apartments"]({bbox_str});
);
out center tags;
"""
        print("[ETL] Fetching west-strip OSM POIs...")
        els = _query_overpass(q) or []
        wrows = []
        for el in els:
            lat = el.get("lat") if "lat" in el else el.get("center", {}).get("lat")
            lon = el.get("lon") if "lon" in el else el.get("center", {}).get("lon")
            if lat is None or lon is None:
                continue
            tags = el.get("tags", {})
            am = str(tags.get("amenity", "")).lower()
            sh = str(tags.get("shop", "")).lower()
            rw = str(tags.get("railway", "")).lower()
            bld = str(tags.get("building", "")).lower()
            bc, tp = "", ""
            if am in ("university", "college", "school"):
                bc, tp = am, am
            elif am in ("hospital", "clinic", "pharmacy"):
                bc, tp = "office_health", am
            elif am == "place_of_worship":
                bc, tp = "place_of_worship", str(tags.get("religion", "place_of_worship")).lower()
            elif am in ("bus_station",) or rw in ("station", "halt"):
                bc, tp = "transit", "transit"
            elif am in ("restaurant", "cafe") or sh == "bakery":
                bc, tp = "restaurant" if am != "cafe" else "coffee_shop", "restaurant"
            elif sh in ("supermarket", "convenience", "mall") or am == "marketplace":
                bc, tp = "convenience_store" if sh in ("supermarket", "convenience") else "retail", "retail"
            elif bld in ("dormitory", "apartments"):
                bc, tp = "dormitory", bld
            wrows.append(
                {
                    "id": f"osm_{el.get('type', 'n')}_{el.get('id')}",
                    "name": str(tags.get("name", "")).strip(),
                    "basic_category": bc,
                    "taxonomy_primary": tp,
                    "confidence": 0.85,
                    "lon": float(lon),
                    "lat": float(lat),
                    "osm_building": bld,
                    **_extract_osm_contact_meta(tags),
                }
            )
        df_west = pd.DataFrame(wrows)
        df_osm = pd.concat([base1, base2, df_west], ignore_index=True).drop_duplicates(subset=["id"])
        df_osm.to_parquet(poi_out, index=False)
        print(f"[ETL] Merged Solo Raya OSM POIs: west={len(df_west):,} -> total={len(df_osm):,}")

    if water_out.exists():
        print("[ETL] Loading cached Solo Raya OSM waterways...")
        df_water = pd.read_parquet(water_out)
    else:
        bbox_str = f"{SOLO_RAYA_BBOX['ymin']},{SOLO_RAYA_BBOX['xmin']},{SOLO_RAYA_BBOX['ymax']},{SOLO_RAYA_BBOX['xmax']}"
        wq = f"""[out:json][timeout:35];
(
  way["waterway"~"river|canal"]({bbox_str});
);
out geom;
"""
        print("[ETL] Fetching Solo Raya major waterways (Bengawan Solo, Kali Pepe, Kali Anyar, etc.) from Overpass...")
        wels = _query_overpass(wq)
        pts = []
        if wels:
            for el in wels:
                rname = str((el.get("tags") or {}).get("name") or "Sungai/Kanal").strip()
                geom = el.get("geometry") or []
                for idx, g in enumerate(geom):
                    if idx % 2 == 0 or idx == len(geom) - 1:
                        pts.append({"name": rname, "lat": float(g["lat"]), "lon": float(g["lon"])})
        if len(pts) < 30:
            print("[ETL] Warning: Overpass waterways unavailable/sparse; using curated Solo Raya river corridors.")
            for rname, coords in FALLBACK_RIVER_POLYLINES:
                for i in range(len(coords) - 1):
                    la0, lo0 = coords[i]
                    la1, lo1 = coords[i + 1]
                    for s in range(12):
                        t = s / 11.0
                        pts.append({"name": rname, "lat": la0 + (la1 - la0) * t, "lon": lo0 + (lo1 - lo0) * t})
        df_water = pd.DataFrame(pts)
        df_water.to_parquet(water_out, index=False)
        print(f"[ETL] Cached {len(df_water):,} waterway sample points across Solo Raya.")

    return df_osm, df_water


OSM_ROAD_CLASS_MAP = {
    "motorway": "arteri_primer",
    "motorway_link": "arteri_primer",
    "trunk": "arteri_primer",
    "trunk_link": "arteri_primer",
    "primary": "arteri_sekunder",
    "primary_link": "arteri_sekunder",
    "secondary": "kolektor_primer",
    "secondary_link": "kolektor_primer",
    "tertiary": "kolektor_sekunder",
    "tertiary_link": "kolektor_sekunder",
}


def fetch_or_load_osm_roads_soloraya() -> pd.DataFrame:
    """Fetch/cache major Solo Raya road LineStrings (arteri/kolektor + tol) from OSM Overpass."""
    out_path = RAW_DIR / "osm_roads_soloraya.parquet"
    if out_path.exists():
        cached = pd.read_parquet(out_path)
        if len(cached) > 0:
            print(f"[ETL] Loading cached Solo Raya OSM roads ({len(cached):,} segments)...")
            return cached

    bbox_str = f"{SOLO_RAYA_BBOX['ymin']},{SOLO_RAYA_BBOX['xmin']},{SOLO_RAYA_BBOX['ymax']},{SOLO_RAYA_BBOX['xmax']}"
    rq = f"""[out:json][timeout:60];
(
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$"]({bbox_str});
);
out geom tags;
"""
    print("[ETL] Fetching Solo Raya major road corridors from Overpass...")
    els = _query_overpass(rq, timeout_s=65.0) or []
    rows = []
    for el in els:
        geom = el.get("geometry") or []
        if len(geom) < 2:
            continue
        tags = el.get("tags") or {}
        hw = str(tags.get("highway") or "").lower()
        rcls = OSM_ROAD_CLASS_MAP.get(hw)
        if not rcls:
            continue
        coords = [[round(float(p["lon"]), 5), round(float(p["lat"]), 5)] for p in geom]
        mid = coords[len(coords) // 2]
        is_motorway = "motorway" in hw
        remark = str(tags.get("name") or tags.get("ref") or ("Jalan Tol" if is_motorway else "")).strip()
        rows.append(
            {
                "road_class": rcls,
                "remark": remark,
                "geom_json": json.dumps({"type": "LineString", "coordinates": coords}),
                "mid_lon": float(mid[0]),
                "mid_lat": float(mid[1]),
                "is_motorway": is_motorway,
            }
        )
    df_roads = pd.DataFrame(
        rows,
        columns=["road_class", "remark", "geom_json", "mid_lon", "mid_lat", "is_motorway"],
    )
    if len(df_roads) > 0:
        df_roads.to_parquet(out_path, index=False)
    print(f"[ETL] Cached {len(df_roads):,} Solo Raya OSM road segments.")
    return df_roads


def _run_carto_sql(sql: str) -> list[dict] | None:
    carto_bin = shutil.which("carto.cmd") or shutil.which("carto")
    if not carto_bin:
        return None
    try:
        res = subprocess.run(
            [carto_bin, "sql", "query", "carto_dw", "--json"],
            input=sql,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=90,
        )
        if res.returncode != 0:
            return None
        payload = json.loads(res.stdout)
        if isinstance(payload, dict) and payload.get("success") is False:
            return None
        return payload.get("rows", []) if isinstance(payload, dict) else None
    except Exception:
        return None


def fetch_or_load_carto_soloraya() -> tuple[pd.DataFrame, pd.DataFrame]:
    wp_out = RAW_DIR / "carto_do_worldpop_2025_soloraya.parquet"
    ntl_out = RAW_DIR / "carto_do_viirs_ntl_2025_soloraya.parquet"

    if wp_out.exists():
        df_wp = pd.read_parquet(wp_out)
    else:
        base_wp = pd.read_parquet(RAW_DIR / "carto_do_worldpop_2025_h9.parquet")
        poly_wkt = (
            f"POLYGON(({WEST_STRIP_BBOX['xmin']} {WEST_STRIP_BBOX['ymin']}, "
            f"{WEST_STRIP_BBOX['xmax']} {WEST_STRIP_BBOX['ymin']}, "
            f"{WEST_STRIP_BBOX['xmax']} {WEST_STRIP_BBOX['ymax']}, "
            f"{WEST_STRIP_BBOX['xmin']} {WEST_STRIP_BBOX['ymax']}, "
            f"{WEST_STRIP_BBOX['xmin']} {WEST_STRIP_BBOX['ymin']}))"
        )
        sql = f"""
        SELECT
          d.geoid,
          ST_Y(ST_CENTROID(g.geom)) AS lat,
          ST_X(ST_CENTROID(g.geom)) AS lon,
          CAST(COALESCE(d.population, 0) AS FLOAT64) AS population,
          CAST(
            COALESCE(d.population_f_15, 0) + COALESCE(d.population_f_20, 0) +
            COALESCE(d.population_f_25, 0) + COALESCE(d.population_f_30, 0) +
            COALESCE(d.population_m_15, 0) + COALESCE(d.population_m_20, 0) +
            COALESCE(d.population_m_25, 0) + COALESCE(d.population_m_30, 0)
          AS FLOAT64) AS youth_15_34,
          CAST(
            COALESCE(d.population_f_35, 0) + COALESCE(d.population_f_40, 0) +
            COALESCE(d.population_f_45, 0) + COALESCE(d.population_f_50, 0) +
            COALESCE(d.population_f_55, 0) +
            COALESCE(d.population_m_35, 0) + COALESCE(d.population_m_40, 0) +
            COALESCE(d.population_m_45, 0) + COALESCE(d.population_m_50, 0) +
            COALESCE(d.population_m_55, 0)
          AS FLOAT64) AS adult_35_59,
          CAST(
            COALESCE(d.population_f_60, 0) + COALESCE(d.population_f_65, 0) +
            COALESCE(d.population_f_70, 0) + COALESCE(d.population_f_75, 0) +
            COALESCE(d.population_f_80, 0) + COALESCE(d.population_f_85, 0) +
            COALESCE(d.population_f_90, 0) +
            COALESCE(d.population_m_60, 0) + COALESCE(d.population_m_65, 0) +
            COALESCE(d.population_m_70, 0) + COALESCE(d.population_m_75, 0) +
            COALESCE(d.population_m_80, 0) + COALESCE(d.population_m_85, 0) +
            COALESCE(d.population_m_90, 0)
          AS FLOAT64) AS senior_60p
        FROM `carto-do-public-data.worldpop.geography_idn_grid100m_R2025AV1` g
        JOIN `carto-do-public-data.worldpop.demographics_populationbyagesex_idn_grid100m_R2025AV1_year_R2025AV1` d
          ON g.geoid = d.geoid
        WHERE d.year_estimate = 2025
          AND ST_INTERSECTS(g.geom, ST_GEOGFROMTEXT('{poly_wkt}'))
        """
        print("[ETL] Querying west-strip WorldPop 2025 via CARTO DO...")
        rows = _run_carto_sql(sql)
        if rows:
            wdf = pd.DataFrame(rows).drop_duplicates(subset=["geoid"])
            for col in ("lat", "lon", "population", "youth_15_34", "adult_35_59", "senior_60p"):
                wdf[col] = pd.to_numeric(wdf[col], errors="coerce").fillna(0.0).astype(float)
            wdf["h3_id"] = [h3.latlng_to_cell(la, lo, H3_RES) for la, lo in zip(wdf["lat"], wdf["lon"])]
            wh9 = (
                wdf.groupby("h3_id", as_index=False)[["population", "youth_15_34", "adult_35_59", "senior_60p"]]
                .sum()
                .rename(
                    columns={
                        "population": "wp_pop_2025",
                        "youth_15_34": "wp_youth_15_34",
                        "adult_35_59": "wp_adult_35_59",
                        "senior_60p": "wp_senior_60p",
                    }
                )
            )
            wh9["wp_youth_share"] = wh9["wp_youth_15_34"] / np.maximum(wh9["wp_pop_2025"], 1.0)
            df_wp = pd.concat([base_wp, wh9], ignore_index=True)
            df_wp = df_wp.groupby("h3_id", as_index=False).max()
            print(f"[ETL] Merged WorldPop 2025 Solo Raya: {len(df_wp):,} H3-9 cells.")
        else:
            print("[ETL] Note: CARTO CLI unavailable/skipped for west-strip WorldPop; will use Kontur/building fallback where needed.")
            df_wp = base_wp
        df_wp.to_parquet(wp_out, index=False)

    if ntl_out.exists():
        df_ntl = pd.read_parquet(ntl_out)
    else:
        base_ntl = pd.read_parquet(RAW_DIR / "carto_do_viirs_ntl_2025_h8.parquet")
        poly_wkt = (
            f"POLYGON(({WEST_STRIP_BBOX['xmin']} {WEST_STRIP_BBOX['ymin']}, "
            f"{WEST_STRIP_BBOX['xmax']} {WEST_STRIP_BBOX['ymin']}, "
            f"{WEST_STRIP_BBOX['xmax']} {WEST_STRIP_BBOX['ymax']}, "
            f"{WEST_STRIP_BBOX['xmin']} {WEST_STRIP_BBOX['ymax']}, "
            f"{WEST_STRIP_BBOX['xmin']} {WEST_STRIP_BBOX['ymin']}))"
        )
        sql = f"""
        SELECT
          g.geoid AS h3_8,
          CAST(d.average AS FLOAT64) AS viirs_ntl_avg,
          CAST(d.median AS FLOAT64) AS viirs_ntl_median,
          CAST(d.maximum AS FLOAT64) AS viirs_ntl_max
        FROM `carto-do-public-data.carto.geography_glo_h3res8_v1` g
        JOIN `carto-do-public-data.coschoolofmines.demographics_nighttimelights_glo_h3res8_v1_yearly_2025` d
          ON g.geoid = d.geoid
        WHERE ST_INTERSECTS(g.geom, ST_GEOGFROMTEXT('{poly_wkt}'))
        """
        rows = _run_carto_sql(sql)
        if rows:
            ndf = pd.DataFrame(rows).drop_duplicates(subset=["h3_8"])
            for col in ("viirs_ntl_avg", "viirs_ntl_median", "viirs_ntl_max"):
                ndf[col] = pd.to_numeric(ndf[col], errors="coerce").fillna(0.0).astype(float)
            df_ntl = pd.concat([base_ntl, ndf], ignore_index=True).drop_duplicates(subset=["h3_8"])
        else:
            df_ntl = base_ntl
        df_ntl.to_parquet(ntl_out, index=False)

    return df_wp, df_ntl


def classify_residential_poi(row: pd.Series) -> tuple[str, int]:
    """Classify POI into residential-relevant amenity_group and is_kos_dorm flag."""
    bc = str(row.get("basic_category", "")).lower()
    tp = str(row.get("taxonomy_primary", "")).lower()
    nm = str(row.get("name", "")).lower()
    bld = str(row.get("osm_building", "")).lower()
    txt = f"{bc} {tp}"

    is_kos = int(
        bld in {"dormitory", "apartments"}
        or bc == "dormitory"
        or tp in {"dormitory", "student_housing", "boarding_house", "college_residence_hall"}
        or bool(re.search(r"\b(kost|kos|kosan|indekos|asrama|rusunawa)\b", nm))
    )

    if any(k in txt for k in ("hospital", "clinic", "doctor", "pharmacy", "medical", "health")) or any(
        k in nm for k in ("rs ", "rsud", "rumah sakit", "puskesmas", "klinik", "apotek")
    ):
        return "health", is_kos
    if any(k in txt for k in ("university", "college", "school", "education", "learning")) or any(
        k in nm for k in ("universitas", "sma ", "smp ", "sd ", "smk ", "tk ", "paud", "kampus")
    ):
        return "education", is_kos
    if any(k in txt for k in ("station", "transit", "bus", "airport", "transport")) or any(
        k in nm for k in ("stasiun", "terminal", "halte", "bandara")
    ):
        return "transit", is_kos
    if "worship" in txt or any(k in nm for k in ("masjid", "mushola", "gereja", "pura", "vihara", "klenteng")):
        return "worship", is_kos
    if any(k in txt for k in ("restaurant", "food", "bakery", "eatery", "coffee", "cafe", "tea_room")):
        return "food", is_kos
    if any(k in txt for k in ("retail", "shop", "store", "market", "mall", "grocery", "convenience", "supermarket")):
        return "retail", is_kos
    if is_kos == 1:
        return "kos", 1
    return "other", 0


def merge_all_pois(
    df_ovt: pd.DataFrame,
    df_fsq: pd.DataFrame,
    df_osm: pd.DataFrame,
    df_wfs: pd.DataFrame,
) -> pd.DataFrame:
    def _prep(df: pd.DataFrame, src: str) -> pd.DataFrame:
        d = df.copy()
        for col in ("address", "phone", "website", "social", "updated_at", "osm_building"):
            if col not in d.columns:
                d[col] = ""
            else:
                d[col] = d[col].fillna("").astype(str)
        d["source"] = src
        res = d.apply(classify_residential_poi, axis=1)
        d["amenity_group"] = [r[0] for r in res]
        d["is_kos_dorm"] = [r[1] for r in res]
        d["h3_id"] = [h3.latlng_to_cell(la, lo, H3_RES) for la, lo in zip(d["lat"], d["lon"])]
        return d

    ovt = _prep(df_ovt, "overture")
    wfs = _prep(df_wfs, "pemkot_wfs")
    osm = _prep(df_osm, "osm_overpass")
    fsq = _prep(df_fsq, "foursquare_os")

    seen: dict[str, list[tuple[float, float, str, set[str]]]] = {}
    for _, r in ovt.iterrows():
        toks = {w for w in str(r["name"]).lower().split() if len(w) >= 3}
        seen.setdefault(str(r["h3_id"]), []).append((float(r["lat"]), float(r["lon"]), str(r["amenity_group"]), toks))

    def _dedup(cand: pd.DataFrame) -> pd.DataFrame:
        keep = []
        for idx, r in cand.iterrows():
            la, lo = float(r["lat"]), float(r["lon"])
            hid = str(r["h3_id"])
            grp = str(r["amenity_group"])
            toks = {w for w in str(r["name"]).lower().split() if len(w) >= 3}
            dup = False
            for nb in h3.grid_disk(hid, 1):
                for ola, olo, ogrp, otoks in seen.get(nb, []):
                    d_m = _haversine_m(la, lo, ola, olo)
                    if d_m <= 30.0 or (d_m <= 60.0 and grp == ogrp and bool(toks & otoks)):
                        dup = True
                        break
                if dup:
                    break
            if not dup:
                keep.append(idx)
                seen.setdefault(hid, []).append((la, lo, grp, toks))
        return cand.loc[keep]

    merged = pd.concat([ovt, _dedup(wfs), _dedup(osm), _dedup(fsq)], ignore_index=True)
    merged = merged[
        (merged["lon"] >= SOLO_RAYA_BBOX["xmin"])
        & (merged["lon"] <= SOLO_RAYA_BBOX["xmax"])
        & (merged["lat"] >= SOLO_RAYA_BBOX["ymin"])
        & (merged["lat"] <= SOLO_RAYA_BBOX["ymax"])
    ].reset_index(drop=True)
    print(f"[ETL] Total deduplicated Solo Raya POIs: {len(merged):,}")
    return merged


def assign_archetypes(cells: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit K-Means (k=5) neighborhood archetypes across all active Solo Raya cells."""
    feat_df = pd.DataFrame(
        {
            "log_res": np.log1p(cells["res_buildings"].to_numpy(dtype=float)),
            "log_comm": np.log1p(cells["comm_buildings"].to_numpy(dtype=float)),
            "bcr": cells["building_coverage"].to_numpy(dtype=float),
            "log_pop": np.log1p(cells["est_population"].to_numpy(dtype=float)),
            "youth_share": cells["wp_youth_share"].to_numpy(dtype=float),
            "senior_share": cells["wp_senior_share"].to_numpy(dtype=float),
            "log_ntl": np.log1p(cells["viirs_ntl_2025"].to_numpy(dtype=float)),
            "log_daily": np.log1p((cells["food_1km"] + cells["retail_1km"]).to_numpy(dtype=float)),
            "log_svc": np.log1p((cells["edu_1km"] + cells["health_1km"]).to_numpy(dtype=float)),
            "restr": cells["restricted_road_ratio"].to_numpy(dtype=float),
            "major_r": cells["major_roads"].to_numpy(dtype=float),
            "dist_ppk": cells["dist_ppk_km"].to_numpy(dtype=float),
        }
    )

    X_scaled = StandardScaler().fit_transform(feat_df.to_numpy())
    km = KMeans(n_clusters=5, random_state=42, n_init=20)
    raw_labels = km.fit_predict(X_scaled)

    sil = float(silhouette_score(X_scaled, raw_labels))
    dbi = float(davies_bouldin_score(X_scaled, raw_labels))
    chs = float(calinski_harabasz_score(X_scaled, raw_labels))

    tmp = cells.copy()
    tmp["_cid"] = raw_labels
    prof = tmp.groupby("_cid").agg(
        cnt=("h3_id", "count"),
        pop=("est_population", "mean"),
        res=("res_buildings", "mean"),
        comm=("comm_buildings", "mean"),
        daily=("food_1km", "mean"),
        dist_ppk=("dist_ppk_km", "mean"),
        dist_campus=("dist_campus_km", "mean"),
        kos=("kos_1km", "mean"),
        cost=("cost_index", "mean"),
    )

    # Deterministically assign 5 meaningful Indonesian labels to the 5 centroids
    remaining = set(prof.index.tolist())
    cid_to_meta: dict[int, tuple[int, str, str]] = {}

    # 1. Pusat Kota & Komersial: highest cost + daily density + comm
    c_city = max(remaining, key=lambda c: prof.loc[c, "cost"] + 0.35 * prof.loc[c, "daily"])
    remaining.remove(c_city)
    cid_to_meta[c_city] = (
        0,
        "Pusat Kota & Komersial",
        "Aktivitas niaga dan jalan utama sangat padat di sekitar sini, dengan suasana lebih ramai dan biaya kawasan lebih tinggi.",
    )

    # 2. Koridor Kampus & Perantau: highest kos/campus proximity among remaining
    c_campus = max(remaining, key=lambda c: prof.loc[c, "kos"] - 12.0 * prof.loc[c, "dist_campus"])
    remaining.remove(c_campus)
    cid_to_meta[c_campus] = (
        1,
        "Koridor Kampus & Perantau",
        "Kawasan ini dekat kampus serta klaster kos sehingga pilihan warung harian dan hunian awal cukup beragam.",
    )

    # 3. Permukiman Inti Kota: highest population/res density among remaining
    c_urban = max(remaining, key=lambda c: prof.loc[c, "pop"] + 2.0 * prof.loc[c, "res"])
    remaining.remove(c_urban)
    cid_to_meta[c_urban] = (
        2,
        "Permukiman Inti Kota",
        "Lingkungan hunian kota yang sudah mapan dengan fasilitas umum harian dan akses jalan lingkungan yang dekat.",
    )

    # 4. Suburban Nyaman & Lega vs 5. Pinggiran Tenang & Hemat (split by cost/facilities)
    rem_sorted = sorted(remaining, key=lambda c: prof.loc[c, "cost"] + 0.2 * prof.loc[c, "res"], reverse=True)
    c_suburb, c_fringe = rem_sorted[0], rem_sorted[1]
    cid_to_meta[c_suburb] = (
        3,
        "Suburban Nyaman & Lega",
        "Kawasan penyangga yang lebih tenang untuk keluarga, dengan jalan cukup lega untuk mobil dan fasilitas dasar memadai.",
    )
    cid_to_meta[c_fringe] = (
        4,
        "Pinggiran Tenang & Hemat",
        "Area pinggiran Solo Raya yang paling hening dengan biaya kawasan terjangkau, cocok bagi keluarga yang membawa kendaraan pribadi.",
    )

    cells["archetype_id"] = [cid_to_meta[c][0] for c in raw_labels]
    cells["archetype_label"] = [cid_to_meta[c][1] for c in raw_labels]
    cells["archetype_desc"] = [cid_to_meta[c][2] for c in raw_labels]

    metrics_rows = []
    for aid in range(5):
        sub = cells[cells["archetype_id"] == aid]
        metrics_rows.append(
            {
                "archetype_id": aid,
                "archetype_label": str(sub["archetype_label"].iloc[0]),
                "archetype_desc": str(sub["archetype_desc"].iloc[0]),
                "cell_count": int(len(sub)),
                "avg_population": round(float(sub["est_population"].mean()), 1),
                "avg_res_buildings": round(float(sub["res_buildings"].mean()), 1),
                "avg_cost_index": round(float(sub["cost_index"].mean()), 1),
                "avg_dist_ppk_km": round(float(sub["dist_ppk_km"].mean()), 2),
                "silhouette_score": round(sil, 4),
                "davies_bouldin_score": round(dbi, 4),
                "calinski_harabasz_score": round(chs, 2),
                "total_cells": int(len(cells)),
            }
        )
    print(
        f"[ETL] K-Means (k=5) Solo Raya Archetypes | cells={len(cells):,} "
        f"| Silhouette={sil:.4f} | Davies-Bouldin={dbi:.4f}"
    )
    return cells, pd.DataFrame(metrics_rows)


def build_store() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df_ovt, df_roads, df_buildings, boundary_fc, county_geoms = fetch_or_load_overture_soloraya()
    df_fsq = fetch_or_load_fsq_soloraya()
    df_osm, df_water = fetch_or_load_osm_soloraya()
    df_wfs_pois = pd.read_parquet(RAW_DIR / "surakarta_wfs_pois.parquet")
    df_wp, df_ntl = fetch_or_load_carto_soloraya()

    df_places = merge_all_pois(df_ovt, df_fsq, df_osm, df_wfs_pois)

    # Aggregate roads to H3-9
    df_roads = df_roads.copy()
    df_roads["h3_id"] = [h3.latlng_to_cell(la, lo, H3_RES) for la, lo in zip(df_roads["lat"], df_roads["lon"])]
    df_roads["is_major"] = df_roads["class"].isin(["primary", "secondary", "trunk", "tertiary"]).astype(int)
    df_roads["is_residential"] = df_roads["class"].isin(["residential", "living_street"]).astype(int)
    road_agg = (
        df_roads.groupby("h3_id")
        .agg(
            road_segments=("id", "count"),
            major_roads=("is_major", "sum"),
            residential_roads=("is_residential", "sum"),
            restricted_roads=("has_restriction", "sum"),
        )
        .reset_index()
    )
    road_agg["restricted_road_ratio"] = road_agg["restricted_roads"] / (road_agg["road_segments"] + 1e-6)

    # Aggregate buildings to H3-9
    df_buildings = df_buildings.copy()
    df_buildings["h3_id"] = [
        h3.latlng_to_cell(la, lo, H3_RES) for la, lo in zip(df_buildings["lat"], df_buildings["lon"])
    ]
    df_buildings["is_res_bld"] = df_buildings["area_m2"].between(20.0, 160.0).astype(int)
    df_buildings["is_comm_bld"] = (df_buildings["area_m2"] >= 250.0).astype(int)
    df_buildings["res_area_m2"] = np.where(df_buildings["is_res_bld"] == 1, df_buildings["area_m2"], 0.0)
    bld_agg = (
        df_buildings.groupby("h3_id")
        .agg(
            building_count=("area_m2", "count"),
            building_area_m2=("area_m2", "sum"),
            res_buildings=("is_res_bld", "sum"),
            comm_buildings=("is_comm_bld", "sum"),
            res_building_area_m2=("res_area_m2", "sum"),
        )
        .reset_index()
    )

    # Aggregate POIs to H3-9
    poi_agg = (
        df_places.groupby("h3_id")
        .agg(total_pois=("id", "count"), kos_dorm_count=("is_kos_dorm", "sum"))
        .reset_index()
    )
    grp_piv = pd.crosstab(df_places["h3_id"], df_places["amenity_group"]).reset_index()
    for grp in ["health", "education", "food", "retail", "transit", "worship", "kos", "other"]:
        if grp not in grp_piv.columns:
            grp_piv[grp] = 0

    cells = (
        bld_agg.merge(road_agg, on="h3_id", how="outer")
        .merge(poi_agg, on="h3_id", how="outer")
        .merge(grp_piv, on="h3_id", how="left")
        .fillna(0)
    )
    centroids = [h3.cell_to_latlng(c) for c in cells["h3_id"]]
    cells["lat"] = [c[0] for c in centroids]
    cells["lon"] = [c[1] for c in centroids]
    cells = cells[
        (cells["lon"] >= SOLO_RAYA_BBOX["xmin"] - 0.005)
        & (cells["lon"] <= SOLO_RAYA_BBOX["xmax"] + 0.005)
        & (cells["lat"] >= SOLO_RAYA_BBOX["ymin"] - 0.005)
        & (cells["lat"] <= SOLO_RAYA_BBOX["ymax"] + 0.005)
    ].reset_index(drop=True)

    cell_areas = np.array([h3.cell_area(c, unit="m^2") for c in cells["h3_id"]], dtype=float)
    cells["building_coverage"] = np.clip(cells["building_area_m2"].to_numpy(dtype=float) / cell_areas, 0.0, 1.0)
    cells["h3_8"] = [h3.cell_to_parent(c, 8) for c in cells["h3_id"]]

    # WorldPop 2025 + Kontur fallback + VIIRS NTL 2025
    cells = cells.merge(df_wp, on="h3_id", how="left")
    df_kontur = pd.read_parquet(RAW_DIR / "kontur_pop_solo_h8.parquet")
    cells = cells.merge(df_kontur, on="h3_8", how="left")
    cells["pop_h8"] = cells["pop_h8"].fillna(0.0)
    cells["_w"] = cells["res_building_area_m2"] + 0.25 * cells["building_area_m2"] + 40.0
    pw_sum = cells.groupby("h3_8")["_w"].transform("sum")
    kontur_est = np.round(cells["pop_h8"] * (cells["_w"] / np.maximum(pw_sum, 1e-6)))

    for col in ("wp_pop_2025", "wp_youth_15_34", "wp_adult_35_59", "wp_senior_60p", "wp_youth_share"):
        cells[col] = pd.to_numeric(cells.get(col, 0.0), errors="coerce").fillna(0.0).astype(float)

    # Fallback population for west-strip cells if CARTO WorldPop wasn't fetched
    bld_pop_fallback = np.round(cells["res_buildings"] * 3.1)
    cells["est_population"] = np.where(
        cells["wp_pop_2025"] > 0,
        np.round(cells["wp_pop_2025"]),
        np.where(kontur_est > 0, kontur_est, bld_pop_fallback),
    ).astype(int)
    cells["wp_youth_share"] = np.where(
        cells["wp_pop_2025"] > 0, cells["wp_youth_share"], float(cells.loc[cells["wp_pop_2025"] > 0, "wp_youth_share"].median())
    )
    cells["wp_senior_share"] = np.where(
        cells["wp_pop_2025"] > 0,
        cells["wp_senior_60p"] / np.maximum(cells["wp_pop_2025"], 1.0),
        0.12,
    )

    df_ntl_clean = df_ntl[["h3_8", "viirs_ntl_avg"]].rename(columns={"viirs_ntl_avg": "viirs_ntl_2025"})
    cells = cells.merge(df_ntl_clean, on="h3_8", how="left")
    # Fill west-strip NTL via median of neighbor H3-8 or overall median if missing
    if cells["viirs_ntl_2025"].isna().any():
        med_ntl = float(cells["viirs_ntl_2025"].median() or 5.0)
        cells["viirs_ntl_2025"] = cells["viirs_ntl_2025"].fillna(med_ntl)

    # Spatial containment against official Kota Surakarta boundary & Overture counties
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
    con.register("c_pts", cells[["h3_id", "lon", "lat"]])
    surakarta_geom = json.dumps(boundary_fc["features"][0]["geometry"])
    in_city_df = con.execute(
        "SELECT h3_id, ST_Contains(ST_GeomFromGeoJSON(?), ST_Point(lon, lat)) AS is_kota_surakarta FROM c_pts",
        [surakarta_geom],
    ).df()
    cells = cells.merge(in_city_df, on="h3_id", how="left")
    cells["is_kota_surakarta"] = cells["is_kota_surakarta"].fillna(False).astype(bool)

    county_hits: dict[str, str] = {}
    for cname_lower, cgeom in county_geoms.items():
        if cname_lower == "surakarta":
            continue
        hit_df = con.execute(
            "SELECT h3_id FROM c_pts WHERE ST_Contains(ST_GeomFromGeoJSON(?), ST_Point(lon, lat))",
            [json.dumps(cgeom)],
        ).df()
        formal = f"Kab. {cname_lower.title()}"
        for hid in hit_df["h3_id"]:
            county_hits[str(hid)] = formal
    con.close()

    # Keep active habitable/urban cells in Solo Raya
    cells = cells[
        cells["is_kota_surakarta"] | (cells["building_count"] >= 10) | (cells["est_population"] >= 30)
    ].reset_index(drop=True)

    # Assign zone_name and kabupaten_kota
    z_names, z_kabs = [], []
    for hid, la, lo, in_kota in zip(cells["h3_id"], cells["lat"], cells["lon"], cells["is_kota_surakarta"]):
        zn, zkab = _nearest_zone_and_kab(la, lo, bool(in_kota))
        z_names.append(zn)
        if in_kota:
            z_kabs.append("Kota Surakarta")
        else:
            z_kabs.append(county_hits.get(str(hid), zkab))
    cells["zone_name"] = z_names
    cells["kabupaten_kota"] = z_kabs
    cells["region_type"] = np.where(cells["is_kota_surakarta"], "kota", "penyangga")

    # Enrich Kota Surakarta cells with RDTR, BST, Perwali 24/2024 from cached parquets
    df_rdtr = pd.read_parquet(RAW_DIR / "surakarta_rdtr_zones.parquet")
    df_infra = pd.read_parquet(RAW_DIR / "surakarta_rdtr_infra.parquet")
    df_roads_off = pd.read_parquet(RAW_DIR / "surakarta_official_roads.parquet")
    df_osm_roads = fetch_or_load_osm_roads_soloraya()
    df_perwali = pd.read_parquet(RAW_DIR / "surakarta_perwali24_2024.parquet")

    con_r = duckdb.connect()
    con_r.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
    if len(df_osm_roads) > 0:
        con_r.register("osm_r", df_osm_roads)
        osm_ext = con_r.execute(
            """
            SELECT road_class, remark, geom_json
            FROM osm_r
            WHERE is_motorway
               OR NOT ST_Contains(ST_GeomFromGeoJSON(?), ST_Point(mid_lon, mid_lat))
            """,
            [surakarta_geom],
        ).df()
    else:
        osm_ext = pd.DataFrame(columns=["road_class", "remark", "geom_json"])
    con_r.close()

    off_tagged = df_roads_off[["road_class", "remark", "geom_json"]].copy()
    off_tagged["source"] = "pemkot_surakarta"
    osm_tagged = osm_ext[["road_class", "remark", "geom_json"]].copy()
    osm_tagged["source"] = "osm_soloraya"
    df_roads_merged = pd.concat([off_tagged, osm_tagged], ignore_index=True)
    print(
        f"[ETL] Merged road network: {len(off_tagged):,} Pemkot Surakarta + {len(osm_tagged):,} Solo Raya penyangga/tol = {len(df_roads_merged):,}"
    )

    poly_rows = []
    for hid in cells.loc[cells["is_kota_surakarta"], "h3_id"]:
        ring = [[lo, la] for la, lo in h3.cell_to_boundary(hid)]
        ring.append(ring[0])
        lons = [pt[0] for pt in ring]
        lats = [pt[1] for pt in ring]
        poly_rows.append(
            (hid, h3.cell_area(hid, unit="m^2"), min(lons), max(lons), min(lats), max(lats), json.dumps({"type": "Polygon", "coordinates": [ring]}))
        )
    cells_geom = pd.DataFrame(poly_rows, columns=["h3_id", "cell_area_m2", "xmin", "xmax", "ymin", "ymax", "cell_geom_json"])
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;")
    con.register("cells_g", cells_geom)
    con.register("rdtr_g", df_rdtr)
    rdtr_agg = con.execute(
        """
        WITH cg AS (SELECT h3_id, cell_area_m2, xmin, xmax, ymin, ymax, ST_GeomFromGeoJSON(cell_geom_json) AS g FROM cells_g),
        rg_raw AS (SELECT zone_group, kecamatan, kelurahan, ST_MakeValid(ST_GeomFromGeoJSON(geom_json)) AS g FROM rdtr_g),
        rg AS (SELECT zone_group, kecamatan, kelurahan, g, ST_XMin(g) AS rxmin, ST_XMax(g) AS rxmax, ST_YMin(g) AS rymin, ST_YMax(g) AS rymax FROM rg_raw),
        ix AS (
            SELECT cg.h3_id, cg.cell_area_m2, rg.zone_group, rg.kecamatan, rg.kelurahan,
                   ST_Area_Spheroid(ST_Intersection(cg.g, rg.g)) AS ix_area
            FROM cg JOIN rg
              ON cg.xmax >= rg.rxmin AND cg.xmin <= rg.rxmax
             AND cg.ymax >= rg.rymin AND cg.ymin <= rg.rymax
             AND ST_Intersects(cg.g, rg.g)
        )
        SELECT h3_id,
               LEAST(1.0, SUM(CASE WHEN zone_group IN ('commercial', 'office') THEN ix_area ELSE 0 END) / MAX(cell_area_m2)) AS rdtr_comm_share,
               LEAST(1.0, SUM(CASE WHEN zone_group = 'residential' THEN ix_area ELSE 0 END) / MAX(cell_area_m2)) AS rdtr_res_share,
               arg_max(kelurahan, ix_area) AS kelurahan_name,
               arg_max(kecamatan, ix_area) AS kecamatan_name
        FROM ix GROUP BY h3_id
        """
    ).df()
    con.close()

    cells = cells.merge(rdtr_agg, on="h3_id", how="left")
    cells["kelurahan_name"] = cells["kelurahan_name"].fillna("").astype(str)
    cells["kecamatan_name"] = np.where(
        cells["kecamatan_name"].fillna("").astype(str) != "",
        cells["kecamatan_name"].fillna("").astype(str),
        cells["zone_name"],
    )
    cells["rdtr_res_share"] = np.where(
        cells["rdtr_res_share"].notna(),
        cells["rdtr_res_share"],
        np.clip(cells["res_buildings"] / np.maximum(cells["building_count"], 1.0), 0.0, 1.0),
    ).round(4)
    cells["rdtr_comm_share"] = np.where(
        cells["rdtr_comm_share"].notna(),
        cells["rdtr_comm_share"],
        np.clip(cells["comm_buildings"] / np.maximum(cells["building_count"], 1.0), 0.0, 1.0),
    ).round(4)

    # BST stops within 500m & distance to PPK (Balai Kota / Slamet Riyadi & sub-centers)
    cell_rad = np.radians(cells[["lat", "lon"]].to_numpy())

    def _dist_matrix_km(pts_df: pd.DataFrame) -> np.ndarray:
        p_rad = np.radians(pts_df[["lat", "lon"]].to_numpy())
        dlat = cell_rad[:, 0:1] - p_rad[:, 0:1].T
        dlon = cell_rad[:, 1:2] - p_rad[:, 1:2].T
        a = np.sin(dlat / 2) ** 2 + np.cos(cell_rad[:, 0:1]) * np.cos(p_rad[:, 0:1].T) * np.sin(dlon / 2) ** 2
        return 6371.0 * 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))

    ppk_pts = df_infra[df_infra["kind"].isin(["ppk", "sub_ppk"])]
    bst_pts = df_infra[df_infra["kind"] == "halte_bst"]
    cells["dist_ppk_km"] = np.round(_dist_matrix_km(ppk_pts).min(axis=1), 3)
    cells["bst_stops_500m"] = (_dist_matrix_km(bst_pts) <= 0.5).sum(axis=1).astype(int)

    # Perwali 24/2024 tier inside Kota Surakarta
    df_p = df_perwali.copy()
    df_p["norm_name"] = df_p["nama_jalan"].map(_norm_solo_road_name)
    df_p["tier"] = df_p["zona"].map(PERWALI_TIER_MAP)
    street_tier = df_p[~df_p["nama_jalan"].str.startswith("KOMP.")].groupby("norm_name")["tier"].max().to_dict()
    df_p["kel_norm"] = df_p["kelurahan"].str.replace(" ", "", regex=False).str.upper()
    kel_median_tier = df_p.groupby("kel_norm")["tier"].median().to_dict()

    cell_direct_tier: dict[str, int] = {}
    for _, r in df_roads_off.iterrows():
        rem = str(r["remark"])
        if not rem or rem.lower() in ("tidak ada", "none"):
            continue
        nn = _norm_solo_road_name(rem)
        t = street_tier.get(nn)
        if t is None:
            for k, v in street_tier.items():
                if len(k) >= 5 and (k in nn or nn in k):
                    t = v
                    break
        if t is None:
            continue
        geom = json.loads(r["geom_json"])
        coords = geom.get("coordinates") or []
        lines = coords if geom.get("type") == "MultiLineString" else [coords]
        for line in lines:
            for pt in line:
                if len(pt) >= 2:
                    hid = h3.latlng_to_cell(float(pt[1]), float(pt[0]), H3_RES)
                    cell_direct_tier[hid] = max(cell_direct_tier.get(hid, 0), int(t))

    tiers = []
    for hid, kel, r_comm, d_ppk, in_kota in zip(
        cells["h3_id"], cells["kelurahan_name"], cells["rdtr_comm_share"], cells["dist_ppk_km"], cells["is_kota_surakarta"]
    ):
        if not in_kota:
            tiers.append(0)
        elif hid in cell_direct_tier:
            tiers.append(cell_direct_tier[hid])
        else:
            kn = str(kel).replace(" ", "").upper()
            if kn in kel_median_tier:
                tiers.append(int(round(kel_median_tier[kn])))
            elif r_comm >= 0.40 or d_ppk <= 0.7:
                tiers.append(3)
            else:
                tiers.append(2)

    cells["commercial_zone_tier"] = [PERWALI_TIER_LABEL.get(t, "Non-Kota") for t in tiers]
    cells["perwali_nsr_jt"] = [PERWALI_NSR_JT.get(t, 0.0) for t in tiers]

    # Distance to nearest campus & 1km amenity counts
    campuses = df_places[
        df_places["taxonomy_primary"].str.lower().isin({"university", "college"})
        | df_places["basic_category"].str.lower().isin({"university", "college"})
    ]
    if len(campuses) > 0:
        cells["dist_campus_km"] = np.round(np.clip(_dist_matrix_km(campuses).min(axis=1), 0.0, 10.0), 2)
    else:
        cells["dist_campus_km"] = 5.0

    # 1km amenity counts using H3 disk (k=4 approx ~1.1 km) + exact haversine check
    cell_coords_map = {
        r["h3_id"]: (float(r["lat"]), float(r["lon"])) for _, r in cells[["h3_id", "lat", "lon"]].iterrows()
    }
    grp_cols = ["health", "education", "food", "retail", "transit", "worship", "kos"]
    cell_grp_lookup = cells.set_index("h3_id")[grp_cols].to_dict(orient="index")
    counts_1km: dict[str, list[int]] = {f"{g}_1km": [] for g in grp_cols}
    for hid, la, lo in zip(cells["h3_id"], cells["lat"], cells["lon"]):
        acc = {g: 0 for g in grp_cols}
        for nb in h3.grid_disk(hid, 4):
            if nb in cell_coords_map:
                nla, nlo = cell_coords_map[nb]
                if _haversine_m(la, lo, nla, nlo) <= 1050.0:
                    row_g = cell_grp_lookup[nb]
                    for g in grp_cols:
                        acc[g] += int(row_g[g])
        for g in grp_cols:
            counts_1km[f"{g}_1km"].append(acc[g])
    for col, vals in counts_1km.items():
        cells[col] = vals
    cells["edu_1km"] = cells.pop("education_1km")

    # Road access score (0..100)
    s_maj = np.clip(cells["major_roads"] / 15.0, 0.0, 1.0)
    s_seg = np.clip(cells["road_segments"] / 80.0, 0.0, 1.0)
    s_bst = np.clip(cells["bst_stops_500m"] / 20.0, 0.0, 1.0)
    s_open = np.clip(1.0 - cells["restricted_road_ratio"], 0.0, 1.0)
    cells["road_access_score"] = np.round(100.0 * (0.40 * s_maj + 0.25 * s_seg + 0.15 * s_bst + 0.20 * s_open), 1)

    # River proximity & Flood Risk across all Solo Raya
    river_dists_km = _dist_matrix_km(df_water).min(axis=1)
    cells["dist_river_m"] = np.round(river_dists_km * 1000.0, 1)

    flood_levels, flood_scores, flood_notes = [], [], []
    for kel, drm, in_kota in zip(cells["kelurahan_name"], cells["dist_river_m"], cells["is_kota_surakarta"]):
        kn = str(kel).replace(" ", "").upper()
        if in_kota and kn in BPBD_HIGH_KEL:
            lvl = "tinggi"
            sc = 88.0 if drm <= 200 else 76.0
            note = f"Kelurahan {kel} masuk zona rawan banjir BPBD Surakarta dekat aliran Sungai Bengawan Solo atau anak sungainya."
        elif drm <= 150.0:
            lvl = "tinggi"
            sc = 80.0
            note = f"Lokasinya sekitar {int(round(drm))} m dari alur sungai utama, jadi wajib cek tinggi lantai dan riwayat luapan."
        elif in_kota and kn in BPBD_MED_KEL:
            lvl = "sedang"
            sc = 54.0 if drm <= 350 else 44.0
            note = f"Kelurahan {kel} memiliki titik genangan sedang saat hujan deras atau kiriman air dari wilayah hulu."
        elif drm <= 350.0:
            lvl = "sedang"
            sc = 46.0
            note = f"Berjarak sekitar {int(round(drm))} m dari alur sungai, sebaiknya periksa saluran drainase sekitar saat survei."
        else:
            lvl = "rendah"
            sc = max(8.0, round(28.0 - min(drm, 1500.0) / 80.0, 1))
            note = f"Cukup jauh dari bantaran sungai utama (sekitar {int(round(drm))} m) dan berada di luar zona merah BPBD."
        flood_levels.append(lvl)
        flood_scores.append(round(sc, 1))
        flood_notes.append(note)

    cells["flood_risk_level"] = flood_levels
    cells["flood_risk_score"] = flood_scores
    cells["flood_note"] = flood_notes

    # Uniform Affordability / Cost Index (0..100) across Solo Raya
    def _minmax(arr: np.ndarray) -> np.ndarray:
        lo_v, hi_v = float(np.percentile(arr, 2)), float(np.percentile(arr, 98))
        return np.clip((arr - lo_v) / max(hi_v - lo_v, 1e-6), 0.0, 1.0)

    c_prox = 1.0 - _minmax(cells["dist_ppk_km"].to_numpy(dtype=float))
    c_ntl = _minmax(np.log1p(cells["viirs_ntl_2025"].to_numpy(dtype=float)))
    c_comm = _minmax(np.log1p((cells["comm_buildings"] + 0.5 * cells["total_pois"]).to_numpy(dtype=float)))
    c_road = _minmax(cells["major_roads"].to_numpy(dtype=float))
    base_cost = 100.0 * (0.38 * c_prox + 0.25 * c_ntl + 0.22 * c_comm + 0.15 * c_road)

    perwali_norm = np.where(
        cells["perwali_nsr_jt"] > 0,
        np.clip((cells["perwali_nsr_jt"] - 1.0) / 3.4, 0.0, 1.0) * 100.0,
        base_cost,
    )
    cells["cost_index"] = np.round(0.75 * base_cost + 0.25 * perwali_norm, 1)
    cells["cost_tier"] = np.where(
        cells["cost_index"] >= 72.0,
        "Tinggi",
        np.where(
            cells["cost_index"] >= 52.0,
            "Menengah Atas",
            np.where(cells["cost_index"] >= 32.0, "Menengah", "Terjangkau"),
        ),
    )

    # K-Means Archetypes (ML Layer)
    cells, cluster_metrics_df = assign_archetypes(cells)
    cells["resolution"] = H3_RES

    # Prepare auxiliary tables
    df_bn = pd.DataFrame(
        BOTTLENECK_POINTS, columns=["id", "name", "kind", "lat", "lon", "note"]
    )
    active_h3_set = set(cells["h3_id"])
    cell_latlon_rows = list(zip(cells["h3_id"], cells["lat"], cells["lon"]))

    anchor_rows = []
    for aid, alabel, asub, acat, ala, alo in CURATED_ANCHOR_PRESETS:
        raw_h3 = h3.latlng_to_cell(ala, alo, H3_RES)
        if raw_h3 in active_h3_set:
            snap_h3 = raw_h3
        else:
            snap_h3 = min(
                cell_latlon_rows,
                key=lambda row: _haversine_m(ala, alo, float(row[1]), float(row[2])),
            )[0]
        anchor_rows.append(
            {
                "id": aid,
                "label": alabel,
                "sublabel": asub,
                "category": acat,
                "lat": ala,
                "lon": alo,
                "h3_id": snap_h3,
            }
        )
    df_anchors = pd.DataFrame(anchor_rows)

    df_places_active = df_places[df_places["h3_id"].isin(active_h3_set)].copy()
    poi_cols = [
        "id",
        "h3_id",
        "name",
        "basic_category",
        "taxonomy_primary",
        "amenity_group",
        "confidence",
        "lat",
        "lon",
        "source",
        "address",
        "phone",
        "website",
        "social",
        "updated_at",
    ]
    df_places_out = df_places_active[poi_cols].rename(columns={"id": "poi_id"})

    cell_cols = [
        "h3_id",
        "zone_name",
        "kelurahan_name",
        "kecamatan_name",
        "kabupaten_kota",
        "region_type",
        "is_kota_surakarta",
        "lat",
        "lon",
        "est_population",
        "wp_pop_2025",
        "wp_youth_15_34",
        "wp_adult_35_59",
        "wp_senior_60p",
        "wp_youth_share",
        "wp_senior_share",
        "viirs_ntl_2025",
        "building_count",
        "building_area_m2",
        "res_buildings",
        "comm_buildings",
        "building_coverage",
        "road_segments",
        "major_roads",
        "residential_roads",
        "restricted_road_ratio",
        "road_access_score",
        "rdtr_res_share",
        "rdtr_comm_share",
        "commercial_zone_tier",
        "perwali_nsr_jt",
        "bst_stops_500m",
        "dist_ppk_km",
        "dist_campus_km",
        "dist_river_m",
        "edu_1km",
        "health_1km",
        "food_1km",
        "retail_1km",
        "transit_1km",
        "worship_1km",
        "kos_1km",
        "total_pois",
        "flood_risk_level",
        "flood_risk_score",
        "flood_note",
        "cost_index",
        "cost_tier",
        "archetype_id",
        "archetype_label",
        "archetype_desc",
        "resolution",
    ]
    cells_out = cells[cell_cols].copy()

    boundary_props = boundary_fc["features"][0]["properties"]
    df_boundary = pd.DataFrame(
        [
            {
                "name": str(boundary_props.get("name", "Surakarta")),
                "area_km2": float(boundary_props.get("area_km2", 46.51)),
                "geojson": json.dumps(boundary_fc),
            }
        ]
    )

    if DB_PATH.exists():
        DB_PATH.unlink()
    con = duckdb.connect(str(DB_PATH))
    con.register("v_cells", cells_out)
    con.register("v_pois", df_places_out)
    con.register("v_boundary", df_boundary)
    con.register("v_roads", df_roads_merged)
    con.register("v_bn", df_bn)
    con.register("v_clusters", cluster_metrics_df)
    con.register("v_anchors", df_anchors)

    con.execute("CREATE TABLE h3_cells AS SELECT * FROM v_cells")
    con.execute("CREATE TABLE poi_entities AS SELECT * FROM v_pois")
    con.execute("CREATE TABLE admin_boundary AS SELECT * FROM v_boundary")
    con.execute("CREATE TABLE official_roads AS SELECT * FROM v_roads")
    con.execute("CREATE TABLE bottleneck_points AS SELECT * FROM v_bn")
    con.execute("CREATE TABLE cluster_metrics AS SELECT * FROM v_clusters")
    con.execute("CREATE TABLE anchor_presets AS SELECT * FROM v_anchors")
    con.close()

    print(
        f"[ETL] Built {DB_PATH} successfully | "
        f"Total Cells={len(cells_out):,} (Kota={int(cells_out['is_kota_surakarta'].sum()):,}, "
        f"Penyangga={int((~cells_out['is_kota_surakarta']).sum()):,}) | "
        f"POIs={len(df_places_out):,} | Anchors={len(df_anchors)}"
    )


if __name__ == "__main__":
    build_store()
