"""Read-only DuckDB query, real-time anchor-aware scoring & counterfactual service for TerasSolo."""

from __future__ import annotations

import json
import math
import threading
from pathlib import Path
from typing import Any, Optional

import duckdb
import h3

from backend.schemas import (
    AlternativeCellSummary,
    AlternativeResponse,
    AnchorDistanceItem,
    AnchorPointInput,
    AnchorPreset,
    ArchetypeSummary,
    BottleneckWarning,
    BoundaryResponse,
    FactorContribution,
    FactorDeltaItem,
    FloodFilterType,
    HealthResponse,
    HexCellSummary,
    InspectResponse,
    MethodologyResponse,
    NearbyAmenity,
    ProfileMetadata,
    ProfileType,
    RegionFilterType,
    RoadsResponse,
    SearchResultItem,
    SurveyChecklistItem,
)

PROFILE_CONFIGS: dict[ProfileType, ProfileMetadata] = {
    "keluarga_muda": ProfileMetadata(
        profile="keluarga_muda",
        label="Keluarga Muda",
        short_desc="Mengutamakan lingkungan tenang dan aman banjir dengan akses mobil yang lega menuju sekolah maupun fasilitas kesehatan.",
        weights={
            "commute": 0.25,
            "tranquility": 0.30,
            "amenity": 0.20,
            "flood_safety": 0.15,
            "affordability": 0.10,
        },
    ),
    "pekerja_muda": ProfileMetadata(
        profile="pekerja_muda",
        label="Profesional / Remote",
        short_desc="Mengutamakan waktu tempuh singkat ke tempat kerja dengan pilihan kuliner, minimarket, serta transportasi yang dekat.",
        weights={
            "commute": 0.30,
            "tranquility": 0.15,
            "amenity": 0.30,
            "flood_safety": 0.15,
            "affordability": 0.10,
        },
    ),
    "perantau_awal": ProfileMetadata(
        profile="perantau_awal",
        label="Perantau Awal / Mahasiswa",
        short_desc="Mengutamakan biaya kawasan terjangkau dekat kampus dan klaster kos, dengan akses halte BST yang mudah.",
        weights={
            "commute": 0.25,
            "tranquility": 0.10,
            "amenity": 0.25,
            "flood_safety": 0.10,
            "affordability": 0.30,
        },
    ),
}

PILLAR_LABELS: dict[str, str] = {
    "commute": "Akses & Jarak ke Titik Tujuan",
    "tranquility": "Ketenangan & Lebar Jalan",
    "amenity": "Kelengkapan Fasilitas Harian",
    "flood_safety": "Keamanan dari Risiko Banjir",
    "affordability": "Keterjangkauan Biaya Kawasan",
}


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def _point_to_segment_dist_m(
    plat: float, plon: float, alat: float, alon: float, blat: float, blon: float
) -> float:
    """Approximate perpendicular distance (m) from point P to segment A-B in Solo latitude."""
    cos_lat = math.cos(math.radians((alat + blat) * 0.5))
    m_per_deg_lat = 111132.0
    m_per_deg_lon = 111320.0 * cos_lat

    ax, ay = 0.0, 0.0
    bx, by = (blon - alon) * m_per_deg_lon, (blat - alat) * m_per_deg_lat
    px, py = (plon - alon) * m_per_deg_lon, (plat - alat) * m_per_deg_lat

    ab2 = bx * bx + by * by
    if ab2 <= 1e-6:
        return math.hypot(px, py)
    t = max(0.0, min(1.0, (px * bx + py * by) / ab2))
    proj_x, proj_y = t * bx, t * by
    return math.hypot(px - proj_x, py - proj_y)


def _verdict(fit_score: float, flood_level: str) -> tuple[str, str]:
    if flood_level == "tinggi":
        return "Rawan Banjir, Wajib Cek Ekstra", "rose"
    if fit_score >= 70.0:
        return "Sangat Cocok untuk Profilmu", "emerald"
    if fit_score >= 52.0:
        return "Cukup Cocok & Layak Dipertimbangkan", "teal"
    if flood_level == "sedang":
        return "Cocok Moderat, Cek Drainase", "amber"
    return "Kurang Ideal untuk Profil Ini", "amber"


def _saturation_norm(val: float, cap: float) -> float:
    return min(100.0, max(0.0, 100.0 * math.log1p(max(0.0, val)) / math.log1p(max(1.0, cap))))


class SpatialService:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._lock = threading.Lock()
        self._con: Optional[duckdb.DuckDBPyConnection] = None
        self._cells_cache: Optional[list[dict[str, Any]]] = None
        self._cells_by_id: dict[str, dict[str, Any]] = {}
        self._bottlenecks_cache: Optional[list[dict[str, Any]]] = None
        self._roads_cache: dict[str, RoadsResponse] = {}
        self._hexgrid_cache: dict[tuple[Any, ...], tuple[list[HexCellSummary], list[HexCellSummary]]] = {}

    def _cursor(self) -> duckdb.DuckDBPyConnection:
        with self._lock:
            if self._con is None:
                self._con = duckdb.connect(str(self.db_path), read_only=True)
            return self._con.cursor()

    def close(self) -> None:
        with self._lock:
            if self._con is not None:
                self._con.close()
                self._con = None

    def _ensure_cells_loaded(self) -> list[dict[str, Any]]:
        if self._cells_cache is not None:
            return self._cells_cache
        with self._cursor() as cur:
            rel = cur.execute("SELECT * FROM h3_cells")
            cols = [d[0] for d in rel.description]
            rows = rel.fetchall()
        loaded = [dict(zip(cols, r)) for r in rows]
        for cell in loaded:
            res_share = float(cell["rdtr_res_share"])
            comm_share = float(cell["rdtr_comm_share"])
            bcr = float(cell["building_coverage"])
            restr = float(cell["restricted_road_ratio"])
            ntl = float(cell["viirs_ntl_2025"])
            tranquility = round(
                0.30 * (100.0 * res_share)
                + 0.28 * (100.0 * max(0.0, 1.0 - min(1.0, restr * 1.6)))
                + 0.20 * (100.0 * max(0.0, 1.0 - min(1.0, comm_share * 1.2)))
                + 0.12 * (100.0 * max(0.0, 1.0 - max(0.0, bcr - 0.35) * 1.5))
                + 0.10 * (100.0 * max(0.0, 1.0 - min(1.0, ntl / 45.0))),
                1,
            )
            s_edu = _saturation_norm(float(cell["edu_1km"]), 18.0)
            s_health = _saturation_norm(float(cell["health_1km"]), 14.0)
            s_food = _saturation_norm(float(cell["food_1km"]), 70.0)
            s_retail = _saturation_norm(float(cell["retail_1km"]), 55.0)
            s_worship = _saturation_norm(float(cell["worship_1km"]), 12.0)
            s_transit = min(
                100.0,
                0.5 * _saturation_norm(float(cell["transit_1km"]), 8.0)
                + 0.5 * min(100.0, float(cell["bst_stops_500m"]) * 10.0),
            )
            s_kos_campus = 0.5 * _saturation_norm(float(cell["kos_1km"]), 16.0) + 0.5 * (
                100.0 * math.exp(-float(cell["dist_campus_km"]) / 2.2)
            )
            default_dist = round(float(cell["dist_ppk_km"]), 2)
            default_centrality = 100.0 * math.exp(-(default_dist ** 1.25) / 14.0)
            cell["_pre"] = {
                "tranquility": tranquility,
                "amenity": {
                    "keluarga_muda": round(
                        0.28 * s_edu + 0.30 * s_health + 0.22 * s_retail + 0.10 * s_food + 0.10 * s_worship, 1
                    ),
                    "pekerja_muda": round(
                        0.30 * s_food + 0.25 * s_retail + 0.25 * s_transit + 0.20 * s_health, 1
                    ),
                    "perantau_awal": round(
                        0.28 * s_food + 0.30 * s_kos_campus + 0.22 * s_retail + 0.20 * s_transit, 1
                    ),
                },
                "flood_safety": round(max(0.0, min(100.0, 100.0 - float(cell["flood_risk_score"]))), 1),
                "affordability": round(max(0.0, min(100.0, 100.0 - float(cell["cost_index"]))), 1),
                "default_dist": default_dist,
                "default_commute_min": round(default_dist * 2.6 + 3.0, 1),
                "default_commute_score": round(0.65 * default_centrality + 0.35 * float(cell["road_access_score"]), 1),
            }
        self._cells_cache = loaded
        self._cells_by_id = {str(r["h3_id"]): r for r in loaded}
        return loaded

    def _ensure_bottlenecks_loaded(self) -> list[dict[str, Any]]:
        if self._bottlenecks_cache is not None:
            return self._bottlenecks_cache
        with self._cursor() as cur:
            rows = cur.execute("SELECT id, name, kind, lat, lon, note FROM bottleneck_points").fetchall()
        self._bottlenecks_cache = [
            {"id": r[0], "name": r[1], "kind": r[2], "lat": float(r[3]), "lon": float(r[4]), "note": r[5]}
            for r in rows
        ]
        return self._bottlenecks_cache

    def _normalize_anchors(
        self,
        anchor_lat: Optional[float] = None,
        anchor_lon: Optional[float] = None,
        anchors: Optional[list[AnchorPointInput]] = None,
    ) -> list[AnchorPointInput]:
        if anchors:
            return list(anchors)[:4]
        if anchor_lat is not None and anchor_lon is not None:
            return [AnchorPointInput(label="Titik Tujuan", lat=anchor_lat, lon=anchor_lon)]
        return []

    def _score_cell(
        self,
        cell: dict[str, Any],
        profile: ProfileType,
        anchors: list[AnchorPointInput],
    ) -> dict[str, Any]:
        pre = cell.get("_pre")
        anchor_distances: list[AnchorDistanceItem] = []
        if anchors:
            lat, lon = float(cell["lat"]), float(cell["lon"])
            decays: list[float] = []
            for a in anchors:
                d_km = round(haversine_m(lat, lon, a.lat, a.lon) / 1000.0, 2)
                est_m = round(d_km * 2.6 + 3.0, 1)
                decays.append(100.0 * math.exp(-(d_km ** 1.35) / 16.0))
                anchor_distances.append(
                    AnchorDistanceItem(
                        label=a.label,
                        lat=a.lat,
                        lon=a.lon,
                        distance_km=d_km,
                        est_commute_min=est_m,
                    )
                )

            if len(anchor_distances) == 1:
                anchor_dist_km = anchor_distances[0].distance_km
                est_commute_min = anchor_distances[0].est_commute_min
                dist_decay = decays[0]
            else:
                anchor_dist_km = round(sum(d.distance_km for d in anchor_distances) / len(anchor_distances), 2)
                est_commute_min = round(sum(d.est_commute_min for d in anchor_distances) / len(anchor_distances), 1)
                mean_decay = sum(decays) / len(decays)
                # Blend average distance with worst-leg distance so midpoints beat extreme one-sided cells
                dist_decay = 0.70 * mean_decay + 0.30 * min(decays)

            commute_base = 0.78 * dist_decay + 0.22 * float(cell["road_access_score"])
            if profile == "perantau_awal":
                bst_bonus = min(10.0, float(cell["bst_stops_500m"]) * 1.2)
                commute_score = round(min(100.0, 0.92 * commute_base + bst_bonus), 1)
            else:
                commute_score = round(commute_base, 1)
        elif pre is not None:
            anchor_dist_km = pre["default_dist"]
            est_commute_min = pre["default_commute_min"]
            commute_score = pre["default_commute_score"]
        else:
            anchor_dist_km = round(float(cell["dist_ppk_km"]), 2)
            centrality = 100.0 * math.exp(-(anchor_dist_km ** 1.25) / 14.0)
            commute_score = round(0.65 * centrality + 0.35 * float(cell["road_access_score"]), 1)
            est_commute_min = round(anchor_dist_km * 2.6 + 3.0, 1)

        if pre is not None:
            sub_scores = {
                "commute": commute_score,
                "tranquility": pre["tranquility"],
                "amenity": pre["amenity"][profile],
                "flood_safety": pre["flood_safety"],
                "affordability": pre["affordability"],
            }
        else:
            res_share = float(cell["rdtr_res_share"])
            comm_share = float(cell["rdtr_comm_share"])
            bcr = float(cell["building_coverage"])
            restr = float(cell["restricted_road_ratio"])
            ntl = float(cell["viirs_ntl_2025"])
            tranquility_score = (
                0.30 * (100.0 * res_share)
                + 0.28 * (100.0 * max(0.0, 1.0 - min(1.0, restr * 1.6)))
                + 0.20 * (100.0 * max(0.0, 1.0 - min(1.0, comm_share * 1.2)))
                + 0.12 * (100.0 * max(0.0, 1.0 - max(0.0, bcr - 0.35) * 1.5))
                + 0.10 * (100.0 * max(0.0, 1.0 - min(1.0, ntl / 45.0)))
            )
            s_edu = _saturation_norm(float(cell["edu_1km"]), 18.0)
            s_health = _saturation_norm(float(cell["health_1km"]), 14.0)
            s_food = _saturation_norm(float(cell["food_1km"]), 70.0)
            s_retail = _saturation_norm(float(cell["retail_1km"]), 55.0)
            s_worship = _saturation_norm(float(cell["worship_1km"]), 12.0)
            s_transit = min(
                100.0,
                0.5 * _saturation_norm(float(cell["transit_1km"]), 8.0)
                + 0.5 * min(100.0, float(cell["bst_stops_500m"]) * 10.0),
            )
            s_kos_campus = 0.5 * _saturation_norm(float(cell["kos_1km"]), 16.0) + 0.5 * (
                100.0 * math.exp(-float(cell["dist_campus_km"]) / 2.2)
            )
            if profile == "keluarga_muda":
                amenity_score = 0.28 * s_edu + 0.30 * s_health + 0.22 * s_retail + 0.10 * s_food + 0.10 * s_worship
            elif profile == "pekerja_muda":
                amenity_score = 0.30 * s_food + 0.25 * s_retail + 0.25 * s_transit + 0.20 * s_health
            else:
                amenity_score = 0.28 * s_food + 0.30 * s_kos_campus + 0.22 * s_retail + 0.20 * s_transit
            sub_scores = {
                "commute": commute_score,
                "tranquility": round(tranquility_score, 1),
                "amenity": round(amenity_score, 1),
                "flood_safety": round(max(0.0, min(100.0, 100.0 - float(cell["flood_risk_score"]))), 1),
                "affordability": round(max(0.0, min(100.0, 100.0 - float(cell["cost_index"]))), 1),
            }

        weights = PROFILE_CONFIGS[profile].weights
        raw_fit = sum(weights[p] * sub_scores[p] for p in weights)
        fit_score = round(max(0.0, min(100.0, raw_fit)), 1)
        verdict_label, verdict_tone = _verdict(fit_score, str(cell["flood_risk_level"]))

        return {
            "anchor_distance_km": anchor_dist_km,
            "est_commute_min": est_commute_min,
            "anchor_distances": anchor_distances,
            "fit_score": fit_score,
            "sub_scores": sub_scores,
            "weights": weights,
            "verdict_label": verdict_label,
            "verdict_tone": verdict_tone,
        }

    def get_profiles(self) -> list[ProfileMetadata]:
        return [PROFILE_CONFIGS["keluarga_muda"], PROFILE_CONFIGS["pekerja_muda"], PROFILE_CONFIGS["perantau_awal"]]

    def get_anchor_presets(self) -> list[AnchorPreset]:
        with self._cursor() as cur:
            rows = cur.execute("SELECT id, label, sublabel, category, lat, lon, h3_id FROM anchor_presets").fetchall()
        return [
            AnchorPreset(
                id=r[0], label=r[1], sublabel=r[2], category=r[3], lat=float(r[4]), lon=float(r[5]), h3_id=r[6]
            )
            for r in rows
        ]

    def get_health(self) -> HealthResponse:
        cells = self._ensure_cells_loaded()
        kota = sum(1 for c in cells if bool(c["is_kota_surakarta"]))
        penyangga = len(cells) - kota
        with self._cursor() as cur:
            poi_cnt = int(cur.execute("SELECT COUNT(*) FROM poi_entities").fetchone()[0])
        return HealthResponse(
            status="ok",
            db_path=self.db_path.name,
            total_cells=len(cells),
            kota_cells=kota,
            penyangga_cells=penyangga,
            total_pois=poi_cnt,
            profiles=self.get_profiles(),
        )

    def get_methodology(self) -> MethodologyResponse:
        cells = self._ensure_cells_loaded()
        kota = sum(1 for c in cells if bool(c["is_kota_surakarta"]))
        penyangga = len(cells) - kota
        with self._cursor() as cur:
            poi_cnt = int(cur.execute("SELECT COUNT(*) FROM poi_entities").fetchone()[0])
            rows = cur.execute(
                """
                SELECT archetype_id, archetype_label, archetype_desc, cell_count,
                       avg_population, avg_res_buildings, avg_cost_index, avg_dist_ppk_km,
                       silhouette_score, davies_bouldin_score, calinski_harabasz_score
                FROM cluster_metrics
                ORDER BY archetype_id
                """
            ).fetchall()
        archetypes = [
            ArchetypeSummary(
                archetype_id=int(r[0]),
                archetype_label=str(r[1]),
                archetype_desc=str(r[2]),
                cell_count=int(r[3]),
                avg_population=float(r[4]),
                avg_res_buildings=float(r[5]),
                avg_cost_index=float(r[6]),
                avg_dist_ppk_km=float(r[7]),
            )
            for r in rows
        ]
        sil = float(rows[0][8]) if rows else 0.0
        dbi = float(rows[0][9]) if rows else 0.0
        chs = float(rows[0][10]) if rows else 0.0
        return MethodologyResponse(
            total_cells=len(cells),
            kota_cells=kota,
            penyangga_cells=penyangga,
            total_pois=poi_cnt,
            silhouette_score=sil,
            davies_bouldin_score=dbi,
            calinski_harabasz_score=chs,
            archetypes=archetypes,
            profiles=self.get_profiles(),
        )

    def get_boundary(self) -> Optional[BoundaryResponse]:
        with self._cursor() as cur:
            row = cur.execute("SELECT name, area_km2, geojson FROM admin_boundary LIMIT 1").fetchone()
        if not row:
            return None
        return BoundaryResponse(name=str(row[0]), area_km2=float(row[1]), geojson=json.loads(str(row[2])))

    def get_official_roads(self, tier: str = "major") -> RoadsResponse:
        if tier in self._roads_cache:
            return self._roads_cache[tier]
        where_clause = ""
        if tier == "major":
            where_clause = "WHERE road_class IN ('arteri_primer', 'arteri_sekunder', 'kolektor_primer', 'kolektor_sekunder')"
        with self._cursor() as cur:
            cols = {
                str(r[0])
                for r in cur.execute("DESCRIBE official_roads").fetchall()
            }
            src_expr = "COALESCE(source, 'pemkot_surakarta')" if "source" in cols else "'pemkot_surakarta'"
            rows = cur.execute(
                f"SELECT road_class, remark, geom_json, {src_expr} AS src FROM official_roads {where_clause}"
            ).fetchall()
        features = []
        for rcls, remark, gjson, src in rows:
            tier_grp = "arteri" if "arteri" in rcls else ("kolektor" if "kolektor" in rcls else "lokal")
            features.append(
                {
                    "type": "Feature",
                    "properties": {
                        "road_class": rcls,
                        "tier": tier_grp,
                        "remark": remark or "",
                        "source": str(src or "pemkot_surakarta"),
                    },
                    "geometry": json.loads(gjson),
                }
            )
        res = RoadsResponse(count=len(features), geojson={"type": "FeatureCollection", "features": features})
        self._roads_cache[tier] = res
        return res

    def _to_summary(self, cell: dict[str, Any], scored: dict[str, Any]) -> HexCellSummary:
        sub = scored["sub_scores"]
        return HexCellSummary.model_construct(
            h3_id=str(cell["h3_id"]),
            zone_name=str(cell["zone_name"]),
            kelurahan_name=str(cell["kelurahan_name"]),
            kecamatan_name=str(cell["kecamatan_name"]),
            kabupaten_kota=str(cell["kabupaten_kota"]),
            region_type=str(cell["region_type"]),  # type: ignore[arg-type]
            lat=float(cell["lat"]),
            lon=float(cell["lon"]),
            est_population=int(cell["est_population"]),
            res_buildings=int(cell["res_buildings"]),
            total_pois=int(cell["total_pois"]),
            road_segments=int(cell["road_segments"]),
            major_roads=int(cell["major_roads"]),
            bst_stops_500m=int(cell["bst_stops_500m"]),
            restricted_road_ratio=round(float(cell["restricted_road_ratio"]), 3),
            road_access_score=float(cell["road_access_score"]),
            flood_risk_level=str(cell["flood_risk_level"]),  # type: ignore[arg-type]
            flood_risk_score=float(cell["flood_risk_score"]),
            cost_index=float(cell["cost_index"]),
            cost_tier=str(cell["cost_tier"]),
            archetype_id=int(cell["archetype_id"]),
            archetype_label=str(cell["archetype_label"]),
            anchor_distance_km=scored["anchor_distance_km"],
            est_commute_min=scored["est_commute_min"],
            fit_score=scored["fit_score"],
            commute_score=sub["commute"],
            tranquility_score=sub["tranquility"],
            amenity_score=sub["amenity"],
            flood_safety_score=sub["flood_safety"],
            affordability_score=sub["affordability"],
            verdict_label=scored["verdict_label"],
            verdict_tone=scored["verdict_tone"],
        )

    def get_hexgrid(
        self,
        profile: ProfileType = "keluarga_muda",
        anchor_lat: Optional[float] = None,
        anchor_lon: Optional[float] = None,
        anchors: Optional[list[AnchorPointInput]] = None,
        flood_filter: FloodFilterType = "all",
        region_filter: RegionFilterType = "all",
    ) -> tuple[list[HexCellSummary], list[HexCellSummary]]:
        resolved_anchors = self._normalize_anchors(anchor_lat, anchor_lon, anchors)
        cache_key = (
            profile,
            tuple((round(a.lat, 5), round(a.lon, 5)) for a in resolved_anchors),
            flood_filter,
            region_filter,
        )
        cached = self._hexgrid_cache.get(cache_key)
        if cached is not None:
            return cached
        raw_cells = self._ensure_cells_loaded()
        summaries: list[HexCellSummary] = []
        for c in raw_cells:
            if region_filter != "all" and c["region_type"] != region_filter:
                continue
            fl = str(c["flood_risk_level"])
            if flood_filter == "aman" and fl != "rendah":
                continue
            if flood_filter == "waspada" and fl == "rendah":
                continue
            scored = self._score_cell(c, profile, resolved_anchors)
            summaries.append(self._to_summary(c, scored))

        # Top 5 diversified recommendations (prefer low flood risk, avoid picking 5 adjacent hexes in same zone if possible)
        safe_pool = [s for s in summaries if s.flood_risk_level != "tinggi"] or summaries
        ranked = sorted(safe_pool, key=lambda x: x.fit_score, reverse=True)
        top_recs: list[HexCellSummary] = []
        zone_counts: dict[str, int] = {}
        for item in ranked:
            if zone_counts.get(item.zone_name, 0) >= 2 and len(ranked) > 10:
                continue
            top_recs.append(item)
            zone_counts[item.zone_name] = zone_counts.get(item.zone_name, 0) + 1
            if len(top_recs) >= 5:
                break

        result = (summaries, top_recs)
        if len(self._hexgrid_cache) >= 64:
            self._hexgrid_cache.pop(next(iter(self._hexgrid_cache)))
        self._hexgrid_cache[cache_key] = result
        return result

    def _build_factor_details(self, cell: dict[str, Any], scored: dict[str, Any]) -> list[FactorContribution]:
        sub = scored["sub_scores"]
        w = scored["weights"]
        n_anchors = len(scored.get("anchor_distances") or [])
        commute_prefix = (
            f"Rata-rata {scored['anchor_distance_km']:.1f} km (~{scored['est_commute_min']:.0f} mnt) ke {n_anchors} tujuan"
            if n_anchors > 1
            else f"Jarak {scored['anchor_distance_km']:.1f} km (~{scored['est_commute_min']:.0f} mnt)"
        )
        details = {
            "commute": f"{commute_prefix} · Akses jalan {float(cell['road_access_score']):.0f}/100",
            "tranquility": f"Dominasi rumah {round(float(cell['rdtr_res_share']) * 100)}% · Jalan sempit/terbatas {round(float(cell['restricted_road_ratio']) * 100)}%",
            "amenity": f"{int(cell['health_1km'])} faskes, {int(cell['edu_1km'])} sekolah, {int(cell['food_1km'])} kuliner (1 km)",
            "flood_safety": f"Risiko banjir {str(cell['flood_risk_level']).upper()} · ~{int(round(float(cell['dist_river_m'])))} m ke sungai",
            "affordability": f"Indikasi biaya {cell['cost_tier']} (indeks {float(cell['cost_index']):.0f}/100)",
        }
        items: list[FactorContribution] = []
        for p in ("commute", "tranquility", "amenity", "flood_safety", "affordability"):
            contrib = round(w[p] * (sub[p] - 50.0), 2)
            items.append(
                FactorContribution(
                    pillar=p,
                    label=PILLAR_LABELS[p],
                    sub_score=sub[p],
                    weight=w[p],
                    contribution=contrib,
                    direction="positive" if contrib >= 0 else "negative",
                    detail=details[p],
                )
            )
        items.sort(key=lambda x: abs(x.contribution), reverse=True)
        return items

    def _build_survey_checklist(self, cell: dict[str, Any], bottlenecks: list[BottleneckWarning]) -> list[SurveyChecklistItem]:
        items: list[SurveyChecklistItem] = []
        fl = str(cell["flood_risk_level"])
        if fl in ("tinggi", "sedang"):
            items.append(
                SurveyChecklistItem(
                    id="chk_flood",
                    priority="wajib",
                    title="Tanya warga & cek bekas garis air hujan di dinding/pagar",
                    reason=str(cell["flood_note"]),
                )
            )
        if float(cell["restricted_road_ratio"]) >= 0.15 or int(cell["major_roads"]) == 0:
            items.append(
                SurveyChecklistItem(
                    id="chk_road",
                    priority="wajib",
                    title="Uji lebar jalan masuk untuk papasan 2 mobil / truk pindahan",
                    reason=f"Rasio segmen jalan terbatas {round(float(cell['restricted_road_ratio']) * 100)}% atau minim jalan utama langsung.",
                )
            )
        else:
            items.append(
                SurveyChecklistItem(
                    id="chk_road_ok",
                    priority="disarankan",
                    title="Cek parkir tamu & kondisi jalan depan rumah saat malam",
                    reason="Akses jalan relatif baik, tetap pastikan tidak terhalang parkir liar.",
                )
            )

        if str(cell["region_type"]) == "penyangga":
            items.append(
                SurveyChecklistItem(
                    id="chk_water_pdam",
                    priority="wajib",
                    title="Pastikan sumber air bersih (sumur bor vs jaringan PDAM kabupaten)",
                    reason=f"Berada di kawasan penyangga ({cell['kabupaten_kota']}); beberapa klaster baru masih memakai sumur bor.",
                )
            )
        else:
            items.append(
                SurveyChecklistItem(
                    id="chk_water_city",
                    priority="wajib",
                    title="Cek ketersediaan PDAM & kualitas air sumur (bau/warna)",
                    reason="Di area padat dalam Kota Surakarta, kualitas air tanah bisa bervariasi dekat saluran/sungai.",
                )
            )

        if bottlenecks:
            items.append(
                SurveyChecklistItem(
                    id="chk_commute",
                    priority="wajib",
                    title=f"Uji rute berangkat pukul 07.00 sampai 08.00 melewati {bottlenecks[0].name}",
                    reason="Jalur menuju titik tujuan berpotensi melintasi titik padat atau perlintasan sebidang KA.",
                )
            )
        if int(cell["bst_stops_500m"]) == 0:
            items.append(
                SurveyChecklistItem(
                    id="chk_vehicle",
                    priority="disarankan",
                    title="Siapkan kendaraan pribadi untuk mobilitas harian",
                    reason="Tidak ada halte Batik Solo Trans (BST) dalam radius 500 m dari sel ini.",
                )
            )
        return items

    def inspect_cell(
        self,
        h3_id: str,
        profile: ProfileType = "keluarga_muda",
        anchor_lat: Optional[float] = None,
        anchor_lon: Optional[float] = None,
        anchors: Optional[list[AnchorPointInput]] = None,
    ) -> Optional[InspectResponse]:
        self._ensure_cells_loaded()
        cell = self._cells_by_id.get(h3_id)
        if cell is None:
            return None

        resolved_anchors = self._normalize_anchors(anchor_lat, anchor_lon, anchors)
        scored = self._score_cell(cell, profile, resolved_anchors)
        sub = scored["sub_scores"]
        factors = self._build_factor_details(cell, scored)

        # Bottleneck warnings across every anchor leg >= 800m away
        bn_best: dict[str, BottleneckWarning] = {}
        anchor_items: list[AnchorDistanceItem] = scored["anchor_distances"]
        for anc in anchor_items:
            if anc.distance_km < 0.8:
                continue
            for bn in self._ensure_bottlenecks_loaded():
                d_seg = _point_to_segment_dist_m(
                    bn["lat"], bn["lon"], float(cell["lat"]), float(cell["lon"]), anc.lat, anc.lon
                )
                if d_seg <= 550.0:
                    d_round = round(d_seg, 0)
                    prev = bn_best.get(bn["id"])
                    if prev is None or d_round < prev.distance_to_route_m:
                        bn_best[bn["id"]] = BottleneckWarning(
                            id=bn["id"],
                            name=bn["name"],
                            kind=bn["kind"],
                            distance_to_route_m=d_round,
                            note=bn["note"],
                        )
        bottlenecks = sorted(bn_best.values(), key=lambda b: b.distance_to_route_m)

        checklist = self._build_survey_checklist(cell, bottlenecks)

        # Fetch nearby amenities in k-ring 2 (~650m)
        disk_ids = list(h3.grid_disk(h3_id, 2))
        placeholders = ",".join(["?"] * len(disk_ids))
        with self._cursor() as cur:
            poi_rows = cur.execute(
                f"""
                SELECT poi_id, name, amenity_group, COALESCE(NULLIF(taxonomy_primary, ''), basic_category, amenity_group) AS sub_cat,
                       lat, lon, source, address, phone, website, social
                FROM poi_entities
                WHERE h3_id IN ({placeholders})
                  AND trim(coalesce(name, '')) != ''
                  AND amenity_group IN ('health', 'education', 'food', 'retail', 'transit', 'worship', 'kos')
                """,
                disk_ids,
            ).fetchall()

        clat, clon = float(cell["lat"]), float(cell["lon"])
        amenities: list[NearbyAmenity] = []
        for r in poi_rows:
            d_m = round(haversine_m(clat, clon, float(r[4]), float(r[5])), 0)
            if d_m <= 850.0:
                amenities.append(
                    NearbyAmenity(
                        poi_id=str(r[0]),
                        name=str(r[1]),
                        amenity_group=str(r[2]),
                        sub_category=str(r[3]),
                        lat=float(r[4]),
                        lon=float(r[5]),
                        distance_m=d_m,
                        source=str(r[6] or ""),
                        address=str(r[7] or ""),
                        phone=str(r[8] or ""),
                        website=str(r[9] or ""),
                        social=str(r[10] or ""),
                    )
                )
        amenities.sort(key=lambda a: (0 if a.amenity_group in ("health", "education", "transit") else 1, a.distance_m))

        return InspectResponse(
            h3_id=h3_id,
            profile=profile,
            zone_name=str(cell["zone_name"]),
            kelurahan_name=str(cell["kelurahan_name"]),
            kecamatan_name=str(cell["kecamatan_name"]),
            kabupaten_kota=str(cell["kabupaten_kota"]),
            region_type=str(cell["region_type"]),  # type: ignore[arg-type]
            lat=clat,
            lon=clon,
            fit_score=scored["fit_score"],
            commute_score=sub["commute"],
            tranquility_score=sub["tranquility"],
            amenity_score=sub["amenity"],
            flood_safety_score=sub["flood_safety"],
            affordability_score=sub["affordability"],
            verdict_label=scored["verdict_label"],
            verdict_tone=scored["verdict_tone"],
            anchor_distance_km=scored["anchor_distance_km"],
            est_commute_min=scored["est_commute_min"],
            anchor_distances=scored["anchor_distances"],
            flood_risk_level=str(cell["flood_risk_level"]),  # type: ignore[arg-type]
            flood_risk_score=float(cell["flood_risk_score"]),
            flood_note=str(cell["flood_note"]),
            dist_river_m=float(cell["dist_river_m"]),
            cost_index=float(cell["cost_index"]),
            cost_tier=str(cell["cost_tier"]),
            commercial_zone_tier=str(cell["commercial_zone_tier"]),
            perwali_nsr_jt=float(cell["perwali_nsr_jt"]),
            rdtr_res_share=float(cell["rdtr_res_share"]),
            rdtr_comm_share=float(cell["rdtr_comm_share"]),
            dist_ppk_km=float(cell["dist_ppk_km"]),
            dist_campus_km=float(cell["dist_campus_km"]),
            bst_stops_500m=int(cell["bst_stops_500m"]),
            est_population=int(cell["est_population"]),
            wp_pop_2025=float(cell["wp_pop_2025"]),
            wp_youth_share=float(cell["wp_youth_share"]),
            viirs_ntl_2025=float(cell["viirs_ntl_2025"]),
            building_count=int(cell["building_count"]),
            res_buildings=int(cell["res_buildings"]),
            comm_buildings=int(cell["comm_buildings"]),
            building_coverage=float(cell["building_coverage"]),
            road_segments=int(cell["road_segments"]),
            major_roads=int(cell["major_roads"]),
            residential_roads=int(cell["residential_roads"]),
            restricted_road_ratio=float(cell["restricted_road_ratio"]),
            road_access_score=float(cell["road_access_score"]),
            edu_1km=int(cell["edu_1km"]),
            health_1km=int(cell["health_1km"]),
            food_1km=int(cell["food_1km"]),
            retail_1km=int(cell["retail_1km"]),
            transit_1km=int(cell["transit_1km"]),
            worship_1km=int(cell["worship_1km"]),
            kos_1km=int(cell["kos_1km"]),
            archetype_id=int(cell["archetype_id"]),
            archetype_label=str(cell["archetype_label"]),
            archetype_desc=str(cell["archetype_desc"]),
            base_score=50.0,
            factor_contributions=factors,
            bottleneck_warnings=bottlenecks,
            survey_checklist=checklist,
            nearby_amenities=amenities[:36],
            official_data_coverage_note=(
                "Cakupan penuh data resmi Pemkot Surakarta (RDTR, Halte BST, Perwali NSR 24/2024, dan zona banjir BPBD)."
                if bool(cell["is_kota_surakarta"])
                else "Wilayah kabupaten sekitar Kota Surakarta menggunakan proksi data spasial terbuka merata (Overture Maps, Foursquare OS, OSM, WorldPop 2025, VIIRS NTL 2025); layer RDTR, Halte BST, dan NSR resmi hanya tersedia penuh di Kota Surakarta."
            ),
        )

    def find_alternatives(
        self,
        h3_id: str,
        profile: ProfileType = "keluarga_muda",
        anchor_lat: Optional[float] = None,
        anchor_lon: Optional[float] = None,
        anchors: Optional[list[AnchorPointInput]] = None,
        max_shift_meters: int = 1500,
    ) -> Optional[AlternativeResponse]:
        self._ensure_cells_loaded()
        origin_cell = self._cells_by_id.get(h3_id)
        if origin_cell is None:
            return None

        resolved_anchors = self._normalize_anchors(anchor_lat, anchor_lon, anchors)
        origin_scored = self._score_cell(origin_cell, profile, resolved_anchors)
        olat, olon = float(origin_cell["lat"]), float(origin_cell["lon"])

        k_ring = max(3, int(math.ceil(max_shift_meters / 320.0)) + 1)
        candidates: list[tuple[dict[str, Any], dict[str, Any], float]] = []
        for nb in h3.grid_disk(h3_id, k_ring):
            if nb == h3_id:
                continue
            cand = self._cells_by_id.get(nb)
            if cand is None:
                continue
            d_m = haversine_m(olat, olon, float(cand["lat"]), float(cand["lon"]))
            if d_m <= max_shift_meters:
                c_scored = self._score_cell(cand, profile, resolved_anchors)
                candidates.append((cand, c_scored, d_m))

        if not candidates:
            return None

        # Rank by higher fit_score and safer flood risk
        def _rank_key(item: tuple[dict[str, Any], dict[str, Any], float]) -> float:
            c, sc, _ = item
            flood_bonus = 6.0 if str(c["flood_risk_level"]) == "rendah" else 0.0
            return sc["fit_score"] + flood_bonus

        best_cell, best_scored, best_dist_m = max(candidates, key=_rank_key)
        fit_gain = round(best_scored["fit_score"] - origin_scored["fit_score"], 1)
        flood_red = round(float(origin_cell["flood_risk_score"]) - float(best_cell["flood_risk_score"]), 1)

        is_optimal = fit_gain <= 1.0 and flood_red <= 5.0
        target_cell = origin_cell if is_optimal else best_cell
        target_scored = origin_scored if is_optimal else best_scored
        dist_out = 0.0 if is_optimal else round(best_dist_m, 0)

        w = origin_scored["weights"]
        deltas: list[FactorDeltaItem] = []
        for p in ("commute", "tranquility", "amenity", "flood_safety", "affordability"):
            o_sub = origin_scored["sub_scores"][p]
            t_sub = target_scored["sub_scores"][p]
            d_pts = round(w[p] * (t_sub - o_sub), 2)
            verb = "naik" if t_sub >= o_sub else "turun"
            deltas.append(
                FactorDeltaItem(
                    pillar=p,
                    label=PILLAR_LABELS[p],
                    delta_points=d_pts,
                    explanation=f"{verb} dari {o_sub:.0f} ke {t_sub:.0f} ({d_pts:+.1f} poin)",
                )
            )
        deltas.sort(key=lambda d: abs(d.delta_points), reverse=True)

        def _to_alt(c: dict[str, Any], sc: dict[str, Any]) -> AlternativeCellSummary:
            return AlternativeCellSummary(
                h3_id=str(c["h3_id"]),
                zone_name=str(c["zone_name"]),
                kabupaten_kota=str(c["kabupaten_kota"]),
                region_type=str(c["region_type"]),  # type: ignore[arg-type]
                lat=float(c["lat"]),
                lon=float(c["lon"]),
                fit_score=sc["fit_score"],
                flood_risk_level=str(c["flood_risk_level"]),  # type: ignore[arg-type]
                cost_tier=str(c["cost_tier"]),
                anchor_distance_km=sc["anchor_distance_km"],
                est_commute_min=sc["est_commute_min"],
                archetype_label=str(c["archetype_label"]),
                verdict_label=sc["verdict_label"],
            )

        return AlternativeResponse(
            profile=profile,
            origin=_to_alt(origin_cell, origin_scored),
            recommended_shift=_to_alt(target_cell, target_scored),
            shift_distance_m=dist_out,
            fit_gain=round(target_scored["fit_score"] - origin_scored["fit_score"], 1),
            flood_risk_reduction=round(float(origin_cell["flood_risk_score"]) - float(target_cell["flood_risk_score"]), 1),
            is_already_optimal=is_optimal,
            top_deltas=deltas[:4],
        )

    def search_locations(self, query: str, limit: int = 8) -> list[SearchResultItem]:
        q = query.strip()
        if not q:
            presets = self.get_anchor_presets()[:limit]
            return [
                SearchResultItem(
                    kind="preset",
                    label=p.label,
                    sublabel=f"{p.category} · {p.sublabel}",
                    h3_id=p.h3_id,
                    lat=p.lat,
                    lon=p.lon,
                )
                for p in presets
            ]

        pattern = f"%{q}%"
        prefix = f"{q}%"
        results: list[SearchResultItem] = []

        with self._cursor() as cur:
            preset_rows = cur.execute(
                """
                SELECT label, sublabel, category, h3_id, lat, lon
                FROM anchor_presets
                WHERE lower(label) LIKE lower(?) OR lower(sublabel) LIKE lower(?)
                LIMIT 4
                """,
                [pattern, pattern],
            ).fetchall()
            for r in preset_rows:
                results.append(
                    SearchResultItem(
                        kind="preset",
                        label=str(r[0]),
                        sublabel=f"{r[2]} · {r[1]}",
                        h3_id=str(r[3]),
                        lat=float(r[4]),
                        lon=float(r[5]),
                    )
                )

            zone_rows = cur.execute(
                """
                SELECT zone_name, kabupaten_kota,
                       arg_max(h3_id, est_population) AS h3_id,
                       AVG(lat) AS lat, AVG(lon) AS lon,
                       COUNT(*) AS cnt
                FROM h3_cells
                WHERE lower(zone_name) LIKE lower(?)
                   OR lower(kelurahan_name) LIKE lower(?)
                   OR lower(kecamatan_name) LIKE lower(?)
                   OR lower(kabupaten_kota) LIKE lower(?)
                GROUP BY zone_name, kabupaten_kota
                ORDER BY CASE WHEN lower(zone_name) LIKE lower(?) THEN 0 ELSE 1 END, cnt DESC
                LIMIT ?
                """,
                [pattern, pattern, pattern, pattern, prefix, max(3, limit // 2)],
            ).fetchall()
            for r in zone_rows:
                results.append(
                    SearchResultItem(
                        kind="zone",
                        label=str(r[0]),
                        sublabel=f"Kawasan · {r[1]} ({int(r[5])} area)",
                        h3_id=str(r[2]),
                        lat=float(r[3]),
                        lon=float(r[4]),
                    )
                )

            rem = max(1, limit - len(results))
            poi_rows = cur.execute(
                """
                SELECT p.name, p.amenity_group, c.zone_name, c.kabupaten_kota, p.h3_id, p.lat, p.lon
                FROM poi_entities p
                JOIN h3_cells c ON p.h3_id = c.h3_id
                WHERE trim(coalesce(p.name, '')) != ''
                  AND (lower(p.name) LIKE lower(?) OR lower(p.address) LIKE lower(?))
                ORDER BY
                    CASE WHEN lower(p.name) LIKE lower(?) THEN 0 ELSE 1 END,
                    CASE WHEN p.amenity_group IN ('education', 'health', 'transit') THEN 0 ELSE 1 END,
                    p.confidence DESC,
                    length(p.name) ASC
                LIMIT ?
                """,
                [pattern, pattern, prefix, rem + 4],
            ).fetchall()

        seen_labels = {r.label.lower() for r in results}
        for r in poi_rows:
            lbl = str(r[0]).strip()
            if lbl.lower() in seen_labels:
                continue
            seen_labels.add(lbl.lower())
            results.append(
                SearchResultItem(
                    kind="poi",
                    label=lbl,
                    sublabel=f"{r[2]}, {r[3]}",
                    h3_id=str(r[4]),
                    lat=float(r[5]),
                    lon=float(r[6]),
                )
            )
            if len(results) >= limit:
                break

        return results[:limit]
