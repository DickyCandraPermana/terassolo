export type ProfileType = "keluarga_muda" | "pekerja_muda" | "perantau_awal";
export type FloodFilterType = "all" | "aman" | "waspada";
export type RegionFilterType = "all" | "kota" | "penyangga";
export type MapModeType = "fit" | "flood" | "roads";

export interface AnchorPoint {
  label: string;
  sublabel?: string;
  lat: number;
  lon: number;
  h3_id?: string;
}

export interface AnchorDistanceItem {
  label: string;
  lat: number;
  lon: number;
  distance_km: number;
  est_commute_min: number;
}

export interface AnchorPreset {
  id: string;
  label: string;
  sublabel: string;
  category: string;
  lat: number;
  lon: number;
  h3_id: string;
}

export interface ProfileMetadata {
  profile: ProfileType;
  label: string;
  short_desc: string;
  weights: Record<string, number>;
}

export interface HealthResponse {
  status: string;
  db_path: string;
  total_cells: number;
  kota_cells: number;
  penyangga_cells: number;
  total_pois: number;
  profiles: ProfileMetadata[];
}

export interface ArchetypeSummary {
  archetype_id: number;
  archetype_label: string;
  archetype_desc: string;
  cell_count: number;
  avg_population: number;
  avg_res_buildings: number;
  avg_cost_index: number;
  avg_dist_ppk_km: number;
}

export interface MethodologyResponse {
  total_cells: number;
  kota_cells: number;
  penyangga_cells: number;
  total_pois: number;
  silhouette_score: number;
  davies_bouldin_score: number;
  calinski_harabasz_score: number;
  archetypes: ArchetypeSummary[];
  profiles: ProfileMetadata[];
}

export interface HexCellSummary {
  h3_id: string;
  zone_name: string;
  kelurahan_name: string;
  kecamatan_name: string;
  kabupaten_kota: string;
  region_type: "kota" | "penyangga";
  lat: number;
  lon: number;
  est_population: number;
  res_buildings: number;
  total_pois: number;
  road_segments: number;
  major_roads: number;
  bst_stops_500m: number;
  restricted_road_ratio: number;
  road_access_score: number;
  flood_risk_level: "rendah" | "sedang" | "tinggi";
  flood_risk_score: number;
  cost_index: number;
  cost_tier: string;
  archetype_id: number;
  archetype_label: string;
  anchor_distance_km: number;
  est_commute_min: number;
  fit_score: number;
  commute_score: number;
  tranquility_score: number;
  amenity_score: number;
  flood_safety_score: number;
  affordability_score: number;
  verdict_label: string;
  verdict_tone: "emerald" | "teal" | "amber" | "rose";
}

export interface HexgridResponse {
  profile: ProfileType;
  anchor_lat: number | null;
  anchor_lon: number | null;
  anchors?: AnchorPoint[];
  count: number;
  cells: HexCellSummary[];
  top_recommendations: HexCellSummary[];
}

export interface FactorContribution {
  pillar: string;
  label: string;
  sub_score: number;
  weight: number;
  contribution: number;
  direction: "positive" | "negative";
  detail: string;
}

export interface NearbyAmenity {
  poi_id: string;
  name: string;
  amenity_group: string;
  sub_category: string;
  lat: number;
  lon: number;
  distance_m: number;
  source: string;
  address: string;
  phone: string;
  website: string;
  social: string;
}

export interface BottleneckWarning {
  id: string;
  name: string;
  kind: string;
  distance_to_route_m: number;
  note: string;
}

export interface SurveyChecklistItem {
  id: string;
  priority: "wajib" | "disarankan";
  title: string;
  reason: string;
}

export interface InspectResponse {
  h3_id: string;
  profile: ProfileType;
  zone_name: string;
  kelurahan_name: string;
  kecamatan_name: string;
  kabupaten_kota: string;
  region_type: "kota" | "penyangga";
  lat: number;
  lon: number;
  fit_score: number;
  commute_score: number;
  tranquility_score: number;
  amenity_score: number;
  flood_safety_score: number;
  affordability_score: number;
  verdict_label: string;
  verdict_tone: "emerald" | "teal" | "amber" | "rose";
  anchor_distance_km: number;
  est_commute_min: number;
  anchor_distances?: AnchorDistanceItem[];
  flood_risk_level: "rendah" | "sedang" | "tinggi";
  flood_risk_score: number;
  flood_note: string;
  dist_river_m: number;
  cost_index: number;
  cost_tier: string;
  commercial_zone_tier: string;
  perwali_nsr_jt: number;
  rdtr_res_share: number;
  rdtr_comm_share: number;
  dist_ppk_km: number;
  dist_campus_km: number;
  bst_stops_500m: number;
  est_population: number;
  wp_pop_2025: number;
  wp_youth_share: number;
  viirs_ntl_2025: floatOrNum;
  building_count: number;
  res_buildings: number;
  comm_buildings: number;
  building_coverage: number;
  road_segments: number;
  major_roads: number;
  residential_roads: number;
  restricted_road_ratio: number;
  road_access_score: number;
  edu_1km: number;
  health_1km: number;
  food_1km: number;
  retail_1km: number;
  transit_1km: number;
  worship_1km: number;
  kos_1km: number;
  archetype_id: number;
  archetype_label: string;
  archetype_desc: string;
  base_score: number;
  factor_contributions: FactorContribution[];
  bottleneck_warnings: BottleneckWarning[];
  survey_checklist: SurveyChecklistItem[];
  nearby_amenities: NearbyAmenity[];
  official_data_coverage_note?: string;
}

type floatOrNum = number;

export interface AlternativeCellSummary {
  h3_id: string;
  zone_name: string;
  kabupaten_kota: string;
  region_type: "kota" | "penyangga";
  lat: number;
  lon: number;
  fit_score: number;
  flood_risk_level: "rendah" | "sedang" | "tinggi";
  cost_tier: string;
  anchor_distance_km: number;
  est_commute_min: number;
  archetype_label: string;
  verdict_label: string;
}

export interface FactorDeltaItem {
  pillar: string;
  label: string;
  delta_points: number;
  explanation: string;
}

export interface AlternativeResponse {
  profile: ProfileType;
  origin: AlternativeCellSummary;
  recommended_shift: AlternativeCellSummary;
  shift_distance_m: number;
  fit_gain: number;
  flood_risk_reduction: number;
  is_already_optimal: boolean;
  top_deltas: FactorDeltaItem[];
}

export interface BoundaryResponse {
  name: string;
  area_km2: number;
  geojson: Record<string, unknown>;
}

export interface RoadsResponse {
  count: number;
  geojson: Record<string, unknown>;
}

export interface SearchResultItem {
  kind: "preset" | "zone" | "poi";
  label: string;
  sublabel: string;
  h3_id: string;
  lat: number;
  lon: number;
}

export interface ShiftArrival {
  originH3Id: string;
  originZone: string;
  targetH3Id: string;
  distanceM: number;
  fitGain: number;
}

export type UserRole = "user" | "agent" | "admin";
export type PropertyType = "rumah" | "kontrakan" | "tanah" | "kos";
export type TransactionType = "jual" | "sewa";
export type PricePeriodType = "total" | "tahun" | "bulan";
export type AvailabilityStatus = "tersedia" | "terjual" | "tersewa";
export type ModerationStatus = "approved" | "pending" | "rejected";

export interface UserInfo {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  phone: string;
  agency_name: string;
  is_active: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: UserInfo;
}

export interface AnchorLandmarkItem {
  id: string;
  slug: string;
  name: string;
  aliases: string[];
  category: string;
  sublabel: string;
  kabupaten_kota: string;
  lat: number;
  lon: number;
  h3_id: string;
  is_verified: boolean;
}

export interface PropertyListingItem {
  id: string;
  agent_id: string;
  agent_name: string;
  agency_name: string;
  agent_phone: string;
  title: string;
  property_type: PropertyType;
  transaction_type: TransactionType;
  price_idr: number;
  price_period: PricePeriodType;
  land_area_m2: number;
  building_area_m2: number;
  bedrooms: number;
  bathrooms: number;
  address_hint: string;
  kabupaten_kota: string;
  kecamatan_name: string;
  kelurahan_name: string;
  lat: number;
  lon: number;
  h3_id: string;
  description: string;
  contact_url: string;
  availability_status: AvailabilityStatus;
  moderation_status: ModerationStatus;
  moderation_note: string;
  is_dummy: boolean;
  lead_clicks_count: number;
  distance_km: number | null;
  flood_risk_level: "rendah" | "sedang" | "tinggi" | null;
  fit_score: number | null;
}

export interface AreaMarketSummary {
  h3_id: string;
  radius_km: number;
  active_count: number;
  sale_count: number;
  rent_count: number;
  median_sale_price_idr: number | null;
  median_rent_year_idr: number | null;
  median_rent_month_idr: number | null;
  median_price_per_m2_idr: number | null;
  listings: PropertyListingItem[];
}

export interface LeadClickResponse {
  listing_id: string;
  contact_url: string;
  total_clicks: number;
}

export interface ParsedAnchorConstraint {
  name: string;
  slug: string | null;
  max_km: number;
  lat: number | null;
  lon: number | null;
  h3_id: string | null;
}

export interface ParsedSpatialQuery {
  intent: "find_listing" | "explore_area" | "compare_area";
  property_type: PropertyType | null;
  transaction_type: TransactionType | null;
  min_land_area_m2: number | null;
  max_price_idr: number | null;
  price_period: PricePeriodType | null;
  avoid_flood_high: boolean;
  region_filter: RegionFilterType;
  kabupaten_kota: string | null;
  profile: ProfileType;
  far_from_center_ok: boolean;
  anchors: ParsedAnchorConstraint[];
}

export interface NLSearchResponse {
  query: string;
  parser_mode: "llm_structured" | "deterministic_fallback";
  parsed: ParsedSpatialQuery;
  exact_match_count: number;
  relaxed: boolean;
  relaxation_steps: string[];
  relaxation_reason: string;
  unresolved_anchors: string[];
  listings: PropertyListingItem[];
  recommended_cells: HexCellSummary[];
  latency_ms: number;
}
