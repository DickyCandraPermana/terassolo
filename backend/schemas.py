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
    official_data_coverage_note: str = ""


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


# ---------------------------------------------------------------------------
# Multi-role auth, listings, anchor curation, and LLM-to-spatial schemas
# ---------------------------------------------------------------------------

UserRoleType = Literal["user", "agent", "admin"]
PublicRegisterRoleType = Literal["user", "agent"]
PropertyType = Literal["rumah", "kontrakan", "tanah", "kos"]
TransactionType = Literal["jual", "sewa"]
PricePeriodType = Literal["total", "tahun", "bulan"]
AvailabilityStatusType = Literal["tersedia", "terjual", "tersewa"]
ModerationStatusType = Literal["approved", "pending", "rejected"]


class UserOut(BaseModel):
    id: str
    email: str
    full_name: str
    role: UserRoleType
    phone: str = ""
    agency_name: str = ""
    is_active: bool = True


class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(default="", max_length=200)
    role: PublicRegisterRoleType = "user"
    phone: str = Field(default="", max_length=64)
    agency_name: str = Field(default="", max_length=160)


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=128)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
    user: UserOut


class AnchorLandmarkOut(BaseModel):
    id: str
    slug: str
    name: str
    aliases: list[str] = Field(default_factory=list)
    category: str
    sublabel: str
    kabupaten_kota: str
    lat: float
    lon: float
    h3_id: str
    is_verified: bool = True


class AnchorLandmarkCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=200)
    aliases: list[str] = Field(default_factory=list, max_length=20)
    category: str = Field(default="Kawasan", max_length=64)
    sublabel: str = Field(default="", max_length=200)
    kabupaten_kota: str = Field(default="Kota Surakarta", max_length=100)
    lat: float = Field(ge=-8.0, le=-7.2)
    lon: float = Field(ge=110.5, le=111.2)
    is_verified: bool = True


class AnchorLandmarkUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    aliases: list[str] | None = Field(default=None, max_length=20)
    category: str | None = Field(default=None, max_length=64)
    sublabel: str | None = Field(default=None, max_length=200)
    kabupaten_kota: str | None = Field(default=None, max_length=100)
    lat: float | None = Field(default=None, ge=-8.0, le=-7.2)
    lon: float | None = Field(default=None, ge=110.5, le=111.2)
    is_verified: bool | None = None


class PropertyListingOut(BaseModel):
    id: str
    agent_id: str
    agent_name: str = ""
    agency_name: str = ""
    agent_phone: str = ""
    title: str
    property_type: PropertyType
    transaction_type: TransactionType
    price_idr: int
    price_period: PricePeriodType
    land_area_m2: float
    building_area_m2: float = 0.0
    bedrooms: int = 0
    bathrooms: int = 0
    address_hint: str = ""
    kabupaten_kota: str
    kecamatan_name: str = ""
    kelurahan_name: str = ""
    lat: float
    lon: float
    h3_id: str
    description: str = ""
    contact_url: str = ""
    availability_status: AvailabilityStatusType
    moderation_status: ModerationStatusType
    moderation_note: str = ""
    is_dummy: bool = True
    lead_clicks_count: int = 0
    distance_km: float | None = None
    flood_risk_level: Literal["rendah", "sedang", "tinggi"] | None = None
    fit_score: float | None = None


class PropertyListingCreate(BaseModel):
    title: str = Field(min_length=5, max_length=220)
    property_type: PropertyType
    transaction_type: TransactionType
    price_idr: int = Field(gt=0, le=100_000_000_000)
    price_period: PricePeriodType = "total"
    land_area_m2: float = Field(gt=0, le=100_000)
    building_area_m2: float = Field(default=0.0, ge=0, le=50_000)
    bedrooms: int = Field(default=0, ge=0, le=50)
    bathrooms: int = Field(default=0, ge=0, le=50)
    address_hint: str = Field(default="", max_length=255)
    kabupaten_kota: str = Field(default="Kota Surakarta", max_length=100)
    kecamatan_name: str = Field(default="", max_length=100)
    kelurahan_name: str = Field(default="", max_length=100)
    lat: float = Field(ge=-8.0, le=-7.2)
    lon: float = Field(ge=110.5, le=111.2)
    description: str = Field(default="", max_length=2000)
    contact_url: str = Field(default="", max_length=500)
    availability_status: AvailabilityStatusType = "tersedia"


class PropertyListingUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=5, max_length=220)
    property_type: PropertyType | None = None
    transaction_type: TransactionType | None = None
    price_idr: int | None = Field(default=None, gt=0, le=100_000_000_000)
    price_period: PricePeriodType | None = None
    land_area_m2: float | None = Field(default=None, gt=0, le=100_000)
    building_area_m2: float | None = Field(default=None, ge=0, le=50_000)
    bedrooms: int | None = Field(default=None, ge=0, le=50)
    bathrooms: int | None = Field(default=None, ge=0, le=50)
    address_hint: str | None = Field(default=None, max_length=255)
    kabupaten_kota: str | None = Field(default=None, max_length=100)
    kecamatan_name: str | None = Field(default=None, max_length=100)
    kelurahan_name: str | None = Field(default=None, max_length=100)
    lat: float | None = Field(default=None, ge=-8.0, le=-7.2)
    lon: float | None = Field(default=None, ge=110.5, le=111.2)
    description: str | None = Field(default=None, max_length=2000)
    contact_url: str | None = Field(default=None, max_length=500)
    availability_status: AvailabilityStatusType | None = None


class ModerationPayload(BaseModel):
    moderation_status: ModerationStatusType
    moderation_note: str = Field(default="", max_length=500)


class AreaMarketSummary(BaseModel):
    h3_id: str
    radius_km: float = 1.5
    active_count: int = 0
    sale_count: int = 0
    rent_count: int = 0
    median_sale_price_idr: int | None = None
    median_rent_year_idr: int | None = None
    median_rent_month_idr: int | None = None
    median_price_per_m2_idr: int | None = None
    listings: list[PropertyListingOut] = Field(default_factory=list)


class LeadClickRequest(BaseModel):
    source: str = Field(default="inspector", max_length=48)


class LeadClickResponse(BaseModel):
    listing_id: str
    contact_url: str
    total_clicks: int


class AnchorConstraint(BaseModel):
    name: str
    slug: str | None = None
    max_km: float = Field(default=2.0, gt=0.2, le=25.0)
    lat: float | None = None
    lon: float | None = None
    h3_id: str | None = None


class ParsedSpatialQuery(BaseModel):
    intent: Literal["find_listing", "explore_area", "compare_area"] = "find_listing"
    property_type: PropertyType | None = None
    transaction_type: TransactionType | None = None
    min_land_area_m2: float | None = Field(default=None, ge=0, le=50_000)
    max_price_idr: int | None = Field(default=None, gt=0, le=100_000_000_000)
    price_period: PricePeriodType | None = None
    avoid_flood_high: bool = False
    region_filter: RegionFilterType = "all"
    kabupaten_kota: str | None = None
    profile: ProfileType = "keluarga_muda"
    far_from_center_ok: bool = False
    anchors: list[AnchorConstraint] = Field(default_factory=list, max_length=4)
    unresolved_anchors: list[str] = Field(default_factory=list, max_length=4)


class NLSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=400)
    profile: ProfileType | None = None
    limit: int = Field(default=12, ge=1, le=50)


class NLSearchResponse(BaseModel):
    query: str
    parser_mode: Literal["llm_structured", "deterministic_fallback"]
    parsed: ParsedSpatialQuery
    exact_match_count: int
    relaxed: bool
    relaxation_steps: list[str] = Field(default_factory=list)
    relaxation_reason: str = ""
    unresolved_anchors: list[str] = Field(default_factory=list)
    listings: list[PropertyListingOut] = Field(default_factory=list)
    recommended_cells: list[HexCellSummary] = Field(default_factory=list)
    latency_ms: float = 0.0


class NLHealthResponse(BaseModel):
    total_queries: int = 0
    llm_structured_count: int = 0
    deterministic_fallback_count: int = 0
    fallback_rate_pct: float = 0.0
    relaxed_count: int = 0
    avg_latency_ms: float = 0.0


class SavedComparisonCreate(BaseModel):
    label: str = Field(default="Perbandingan Zona", min_length=1, max_length=160)
    profile: ProfileType = "keluarga_muda"
    h3_ids: list[str] = Field(min_length=1, max_length=3)
    anchors: list[AnchorPointInput] = Field(default_factory=list, max_length=4)
    notes: str = Field(default="", max_length=1000)


class SavedComparisonOut(BaseModel):
    id: str
    user_id: str
    label: str
    profile: ProfileType
    h3_ids: list[str]
    anchors: list[AnchorPointInput] = Field(default_factory=list)
    notes: str = ""
    created_at: str
