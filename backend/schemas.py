"""Pydantic v2 request and response schemas for TerasSolo API."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ProfileType = Literal["keluarga_muda", "pekerja_muda", "perantau_awal"]
FloodFilterType = Literal["all", "aman", "waspada"]
RegionFilterType = Literal["all", "kota", "penyangga"]


class AnchorPreset(BaseModel):
    id: str
    label: str
    sublabel: str
    category: str
    lat: float
    lon: float
    h3_id: str


class AnchorPointInput(BaseModel):
    label: str = Field(default="Titik Tujuan", max_length=120)
    lat: float = Field(ge=-8.0, le=-7.2)
    lon: float = Field(ge=110.5, le=111.2)


class AnchorDistanceItem(BaseModel):
    label: str
    lat: float
    lon: float
    distance_km: float
    est_commute_min: float


class ProfileMetadata(BaseModel):
    profile: ProfileType
    label: str
    short_desc: str
    weights: dict[str, float]


class HealthResponse(BaseModel):
    status: str
    db_path: str
    total_cells: int
    kota_cells: int
    penyangga_cells: int
    total_pois: int
    profiles: list[ProfileMetadata]


class ArchetypeSummary(BaseModel):
    archetype_id: int
    archetype_label: str
    archetype_desc: str
    cell_count: int
    avg_population: float
    avg_res_buildings: float
    avg_cost_index: float
    avg_dist_ppk_km: float


class MethodologyResponse(BaseModel):
    total_cells: int
    kota_cells: int
    penyangga_cells: int
    total_pois: int
    silhouette_score: float
    davies_bouldin_score: float
    calinski_harabasz_score: float
    archetypes: list[ArchetypeSummary]
    profiles: list[ProfileMetadata]


class HexCellSummary(BaseModel):
    h3_id: str
    zone_name: str
    kelurahan_name: str = ""
    kecamatan_name: str = ""
    kabupaten_kota: str
    region_type: Literal["kota", "penyangga"]
    lat: float
    lon: float
    est_population: int
    res_buildings: int
    total_pois: int
    road_segments: int
    major_roads: int
    bst_stops_500m: int
    restricted_road_ratio: float
    road_access_score: float
    flood_risk_level: Literal["rendah", "sedang", "tinggi"]
    flood_risk_score: float
    cost_index: float
    cost_tier: str
    archetype_id: int
    archetype_label: str
    anchor_distance_km: float
    est_commute_min: float
    fit_score: float
    commute_score: float
    tranquility_score: float
    amenity_score: float
    flood_safety_score: float
    affordability_score: float
    verdict_label: str
    verdict_tone: Literal["emerald", "teal", "amber", "rose"]


class HexgridResponse(BaseModel):
    profile: ProfileType
    anchor_lat: float | None = None
    anchor_lon: float | None = None
    anchors: list[AnchorPointInput] = Field(default_factory=list)
    count: int
    cells: list[HexCellSummary]
    top_recommendations: list[HexCellSummary]


class FactorContribution(BaseModel):
    pillar: str
    label: str
    sub_score: float
    weight: float
    contribution: float
    direction: Literal["positive", "negative"]
    detail: str


class NearbyAmenity(BaseModel):
    poi_id: str
    name: str
    amenity_group: str
    sub_category: str
    lat: float
    lon: float
    distance_m: float
    source: str = ""
    address: str = ""
    phone: str = ""
    website: str = ""
    social: str = ""


class BottleneckWarning(BaseModel):
    id: str
    name: str
    kind: str
    distance_to_route_m: float
    note: str


class SurveyChecklistItem(BaseModel):
    id: str
    priority: Literal["wajib", "disarankan"]
    title: str
    reason: str


class InspectResponse(BaseModel):
    h3_id: str
    profile: ProfileType
    zone_name: str
    kelurahan_name: str = ""
    kecamatan_name: str = ""
    kabupaten_kota: str
    region_type: Literal["kota", "penyangga"]
    lat: float
    lon: float
    fit_score: float
    commute_score: float
    tranquility_score: float
    amenity_score: float
    flood_safety_score: float
    affordability_score: float
    verdict_label: str
    verdict_tone: Literal["emerald", "teal", "amber", "rose"]
    anchor_distance_km: float
    est_commute_min: float
    anchor_distances: list[AnchorDistanceItem] = Field(default_factory=list)
    flood_risk_level: Literal["rendah", "sedang", "tinggi"]
    flood_risk_score: float
    flood_note: str
    dist_river_m: float
    cost_index: float
    cost_tier: str
    commercial_zone_tier: str
    perwali_nsr_jt: float
    rdtr_res_share: float
    rdtr_comm_share: float
    dist_ppk_km: float
    dist_campus_km: float
    bst_stops_500m: int
    est_population: int
    wp_pop_2025: float
    wp_youth_share: float
    viirs_ntl_2025: float
    building_count: int
    res_buildings: int
    comm_buildings: int
    building_coverage: float
    road_segments: int
    major_roads: int
    residential_roads: int
    restricted_road_ratio: float
    road_access_score: float
    edu_1km: int
    health_1km: int
    food_1km: int
    retail_1km: int
    transit_1km: int
    worship_1km: int
    kos_1km: int
    archetype_id: int
    archetype_label: str
    archetype_desc: str
    base_score: float
    factor_contributions: list[FactorContribution]
    bottleneck_warnings: list[BottleneckWarning]
    survey_checklist: list[SurveyChecklistItem]
    nearby_amenities: list[NearbyAmenity]


class AlternativeRequest(BaseModel):
    h3_id: str
    profile: ProfileType = "keluarga_muda"
    anchor_lat: float | None = None
    anchor_lon: float | None = None
    anchors: list[AnchorPointInput] = Field(default_factory=list, max_length=4)
    max_shift_meters: int = Field(default=1500, ge=300, le=3000)


class AlternativeCellSummary(BaseModel):
    h3_id: str
    zone_name: str
    kabupaten_kota: str
    region_type: Literal["kota", "penyangga"]
    lat: float
    lon: float
    fit_score: float
    flood_risk_level: Literal["rendah", "sedang", "tinggi"]
    cost_tier: str
    anchor_distance_km: float
    est_commute_min: float
    archetype_label: str
    verdict_label: str


class FactorDeltaItem(BaseModel):
    pillar: str
    label: str
    delta_points: float
    explanation: str


class AlternativeResponse(BaseModel):
    profile: ProfileType
    origin: AlternativeCellSummary
    recommended_shift: AlternativeCellSummary
    shift_distance_m: float
    fit_gain: float
    flood_risk_reduction: float
    is_already_optimal: bool
    top_deltas: list[FactorDeltaItem]


class BoundaryResponse(BaseModel):
    name: str
    area_km2: float
    geojson: dict[str, Any]


class RoadsResponse(BaseModel):
    count: int
    geojson: dict[str, Any]


class SearchResultItem(BaseModel):
    kind: Literal["preset", "zone", "poi"]
    label: str
    sublabel: str
    h3_id: str
    lat: float
    lon: float
