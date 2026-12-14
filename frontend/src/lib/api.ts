import type {
  AlternativeResponse,
  AnchorPoint,
  AnchorPreset,
  BoundaryResponse,
  FloodFilterType,
  HealthResponse,
  HexgridResponse,
  InspectResponse,
  MethodologyResponse,
  ProfileMetadata,
  ProfileType,
  RegionFilterType,
  RoadsResponse,
  SearchResultItem,
} from "../types/terassolo";

const API_BASE = "/api/v1";

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  return res.json() as Promise<T>;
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
