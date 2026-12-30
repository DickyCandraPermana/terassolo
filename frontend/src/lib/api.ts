import type {
  AlternativeResponse,
  AnchorLandmarkItem,
  AnchorPoint,
  AnchorPreset,
  AreaMarketSummary,
  AuthResponse,
  AvailabilityStatus,
  BoundaryResponse,
  FloodFilterType,
  HealthResponse,
  HexgridResponse,
  InspectResponse,
  LeadClickResponse,
  MethodologyResponse,
  ModerationStatus,
  NLSearchResponse,
  PricePeriodType,
  ProfileMetadata,
  ProfileType,
  PropertyListingItem,
  PropertyType,
  RegionFilterType,
  RoadsResponse,
  SearchResultItem,
  TransactionType,
  UserInfo,
} from "../types/terassolo";
import { getStoredToken } from "./auth";

const API_BASE = "/api/v1";

function authHeaders(extra?: Record<string, string>): HeadersInit {
  const token = getStoredToken();
  return {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(extra ?? {}),
  };
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const body = await res.text();
    let message = `API ${res.status}`;
    try {
      const parsed = JSON.parse(body);
      if (typeof parsed?.detail === "string") message = parsed.detail;
      else message = `${message}: ${body}`;
    } catch {
      message = body ? `${message}: ${body}` : message;
    }
    throw new Error(message);
  }
  if (res.status === 204 || res.status === 205) {
    return undefined as T;
  }
  const text = await res.text();
  if (!text) {
    return undefined as T;
  }
  return JSON.parse(text) as T;
}

export function fetchHealth(signal?: AbortSignal): Promise<HealthResponse> {
  return requestJson(`${API_BASE}/health`, { signal });
}

export function fetchProfiles(signal?: AbortSignal): Promise<ProfileMetadata[]> {
  return requestJson(`${API_BASE}/profiles`, { signal });
}

export function fetchAnchors(signal?: AbortSignal): Promise<AnchorPreset[]> {
  return requestJson(`${API_BASE}/anchors`, { signal });
}

export function fetchMethodology(signal?: AbortSignal): Promise<MethodologyResponse> {
  return requestJson(`${API_BASE}/methodology`, { signal });
}

export function fetchBoundary(signal?: AbortSignal): Promise<BoundaryResponse> {
  return requestJson(`${API_BASE}/boundary`, { signal });
}

export function fetchOfficialRoads(
  tier: "major" | "all" = "all",
  signal?: AbortSignal
): Promise<RoadsResponse> {
  return requestJson(`${API_BASE}/roads?tier=${tier}`, { signal });
}

export function fetchHexgrid(
  profile: ProfileType,
  anchors: AnchorPoint[] = [],
  floodFilter: FloodFilterType = "all",
  regionFilter: RegionFilterType = "all",
  signal?: AbortSignal
): Promise<HexgridResponse> {
  const params = new URLSearchParams({
    profile,
    flood_filter: floodFilter,
    region_filter: regionFilter,
  });
  if (anchors.length > 0) {
    params.set("anchor_lat", String(anchors[0].lat));
    params.set("anchor_lon", String(anchors[0].lon));
    params.set(
      "anchors",
      JSON.stringify(anchors.map(({ label, lat, lon }) => ({ label, lat, lon })))
    );
  }
  return requestJson(`${API_BASE}/hexgrid?${params.toString()}`, { signal });
}

export function inspectCell(
  h3Id: string,
  profile: ProfileType,
  anchors: AnchorPoint[] = [],
  signal?: AbortSignal
): Promise<InspectResponse> {
  const params = new URLSearchParams({ profile });
  if (anchors.length > 0) {
    params.set("anchor_lat", String(anchors[0].lat));
    params.set("anchor_lon", String(anchors[0].lon));
    params.set(
      "anchors",
      JSON.stringify(anchors.map(({ label, lat, lon }) => ({ label, lat, lon })))
    );
  }
  return requestJson(`${API_BASE}/inspect/${encodeURIComponent(h3Id)}?${params.toString()}`, {
    signal,
  });
}

export function findAlternatives(
  h3Id: string,
  profile: ProfileType,
  anchors: AnchorPoint[] = [],
  maxShiftMeters = 1500,
  signal?: AbortSignal
): Promise<AlternativeResponse> {
  return requestJson(`${API_BASE}/alternatives`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      h3_id: h3Id,
      profile,
      anchor_lat: anchors[0]?.lat ?? null,
      anchor_lon: anchors[0]?.lon ?? null,
      anchors: anchors.map(({ label, lat, lon }) => ({ label, lat, lon })),
      max_shift_meters: maxShiftMeters,
    }),
    signal,
  });
}

export function searchLocations(
  query: string,
  limit = 8,
  signal?: AbortSignal
): Promise<SearchResultItem[]> {
  const params = new URLSearchParams({ q: query, limit: String(limit) });
  return requestJson(`${API_BASE}/search?${params.toString()}`, { signal });
}

// ---------------------------------------------------------------------------
// Auth, NL search, listings, area market summary, agent & admin APIs
// ---------------------------------------------------------------------------

export function loginAccount(email: string, password: string): Promise<AuthResponse> {
  return requestJson(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

export function registerAccount(payload: {
  email: string;
  password: string;
  full_name: string;
  role: "user" | "agent";
  phone?: string;
  agency_name?: string;
}): Promise<AuthResponse> {
  return requestJson(`${API_BASE}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function logoutAccount(): Promise<{ status: string }> {
  return requestJson(`${API_BASE}/auth/logout`, {
    method: "POST",
    headers: authHeaders(),
  });
}

export function fetchCurrentUser(signal?: AbortSignal): Promise<UserInfo> {
  return requestJson(`${API_BASE}/auth/me`, {
    headers: authHeaders(),
    signal,
  });
}

export function refreshAuthSession(signal?: AbortSignal): Promise<AuthResponse> {
  return requestJson(`${API_BASE}/auth/refresh`, {
    method: "POST",
    credentials: "include",
    signal,
  });
}

export function runNlSearch(
  query: string,
  profile?: ProfileType,
  limit = 12,
  signal?: AbortSignal
): Promise<NLSearchResponse> {
  return requestJson(`${API_BASE}/search/nl`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ query, profile: profile ?? null, limit }),
    signal,
  });
}

export function fetchPublicListings(
  params?: {
    property_type?: PropertyType;
    transaction_type?: TransactionType;
    limit?: number;
  },
  signal?: AbortSignal
): Promise<PropertyListingItem[]> {
  const qs = new URLSearchParams();
  if (params?.property_type) qs.set("property_type", params.property_type);
  if (params?.transaction_type) qs.set("transaction_type", params.transaction_type);
  qs.set("limit", String(params?.limit ?? 150));
  return requestJson(`${API_BASE}/listings?${qs.toString()}`, { signal });
}

export function fetchAreaMarketSummary(
  h3Id: string,
  radiusKm = 1.5,
  signal?: AbortSignal
): Promise<AreaMarketSummary> {
  return requestJson(
    `${API_BASE}/listings/area-summary/${encodeURIComponent(h3Id)}?radius_km=${radiusKm}`,
    { signal }
  );
}

export function recordLeadClick(
  listingId: string,
  source = "inspector"
): Promise<LeadClickResponse> {
  return requestJson(`${API_BASE}/listings/${encodeURIComponent(listingId)}/lead-click`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ source }),
  });
}

export function fetchAgentListings(signal?: AbortSignal): Promise<PropertyListingItem[]> {
  return requestJson(`${API_BASE}/agent/listings`, {
    headers: authHeaders(),
    signal,
  });
}

export function createAgentListing(payload: {
  title: string;
  property_type: PropertyType;
  transaction_type: TransactionType;
  price_idr: number;
  price_period: PricePeriodType;
  land_area_m2: number;
  building_area_m2?: number;
  bedrooms?: number;
  bathrooms?: number;
  address_hint?: string;
  kabupaten_kota: string;
  lat: number;
  lon: number;
  description?: string;
}): Promise<PropertyListingItem> {
  return requestJson(`${API_BASE}/agent/listings`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(payload),
  });
}

export function updateAgentListing(
  listingId: string,
  payload: Partial<{
    title: string;
    property_type: PropertyType;
    transaction_type: TransactionType;
    price_idr: number;
    price_period: PricePeriodType;
    land_area_m2: number;
    building_area_m2: number;
    address_hint: string;
    kabupaten_kota: string;
    lat: number;
    lon: number;
    description: string;
    availability_status: AvailabilityStatus;
  }>
): Promise<PropertyListingItem> {
  return requestJson(`${API_BASE}/agent/listings/${encodeURIComponent(listingId)}`, {
    method: "PATCH",
    headers: authHeaders(),
    body: JSON.stringify(payload),
  });
}

export function deleteAgentListing(listingId: string): Promise<void> {
  return requestJson(`${API_BASE}/agent/listings/${encodeURIComponent(listingId)}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
}

export function fetchAdminListings(
  moderationStatus?: ModerationStatus,
  signal?: AbortSignal
): Promise<PropertyListingItem[]> {
  const qs = moderationStatus ? `?moderation_status=${moderationStatus}` : "";
  return requestJson(`${API_BASE}/admin/listings${qs}`, {
    headers: authHeaders(),
    signal,
  });
}

export function moderateAdminListing(
  listingId: string,
  moderationStatus: ModerationStatus,
  moderationNote = ""
): Promise<PropertyListingItem> {
  return requestJson(`${API_BASE}/admin/listings/${encodeURIComponent(listingId)}/moderate`, {
    method: "PATCH",
    headers: authHeaders(),
    body: JSON.stringify({
      moderation_status: moderationStatus,
      moderation_note: moderationNote,
    }),
  });
}

export function fetchAdminAnchors(signal?: AbortSignal): Promise<AnchorLandmarkItem[]> {
  return requestJson(`${API_BASE}/admin/anchors`, {
    headers: authHeaders(),
    signal,
  });
}

export function createAdminAnchor(payload: {
  slug: string;
  name: string;
  aliases: string[];
  category: string;
  sublabel: string;
  kabupaten_kota: string;
  lat: number;
  lon: number;
  is_verified: boolean;
}): Promise<AnchorLandmarkItem> {
  return requestJson(`${API_BASE}/admin/anchors`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(payload),
  });
}

export function updateAdminAnchor(
  anchorId: string,
  payload: Partial<{
    name: string;
    aliases: string[];
    category: string;
    sublabel: string;
    kabupaten_kota: string;
    lat: number;
    lon: number;
    is_verified: boolean;
  }>
): Promise<AnchorLandmarkItem> {
  return requestJson(`${API_BASE}/admin/anchors/${encodeURIComponent(anchorId)}`, {
    method: "PATCH",
    headers: authHeaders(),
    body: JSON.stringify(payload),
  });
}

export function deleteAdminAnchor(anchorId: string): Promise<void> {
  return requestJson(`${API_BASE}/admin/anchors/${encodeURIComponent(anchorId)}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
}

export interface AdminNLHealth {
  total_queries: number;
  llm_structured_count: number;
  deterministic_fallback_count: number;
  fallback_rate_pct: number;
  relaxed_count: number;
  avg_latency_ms: number;
}

export function fetchAdminNlHealth(signal?: AbortSignal): Promise<AdminNLHealth> {
  return requestJson(`${API_BASE}/admin/nl-health`, {
    headers: authHeaders(),
    signal,
  });
}
