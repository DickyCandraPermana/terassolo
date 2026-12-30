import { useCallback, useEffect, useRef, useState } from "react";
import { AlertCircle } from "lucide-react";
import { AdminDashboardModal } from "./components/AdminDashboardModal";
import { AgentDashboardModal } from "./components/AgentDashboardModal";
import { AuthModal } from "./components/AuthModal";
import { CompareModal } from "./components/CompareModal";
import { InspectorDrawer } from "./components/InspectorDrawer";
import { LandingPage } from "./components/LandingPage";
import { MethodologyModal } from "./components/MethodologyModal";
import { NaturalSearchBar } from "./components/NaturalSearchBar";
import { SoloHexMap } from "./components/SoloHexMap";
import { TopControlBar } from "./components/TopControlBar";
import { isSameAnchor, MAX_ANCHORS } from "./config/brand";
import {
  fetchBoundary,
  fetchCurrentUser,
  fetchHexgrid,
  fetchOfficialRoads,
  fetchPublicListings,
  findAlternatives,
  inspectCell,
  logoutAccount,
  refreshAuthSession,
} from "./lib/api";
import { clearAuthSession, getStoredToken, getStoredUser, saveAuthSession } from "./lib/auth";
import type {
  AlternativeResponse,
  AnchorPoint,
  FloodFilterType,
  HexCellSummary,
  InspectResponse,
  ProfileType,
  PropertyListingItem,
  RegionFilterType,
  SearchResultItem,
  UserInfo,
} from "./types/terassolo";

const COMPARE_STORAGE_KEY = "terassolo-compare-v1";

function isAbortError(err: unknown): boolean {
  return err instanceof DOMException && err.name === "AbortError";
}

function getInitialTheme(): "light" | "dark" {
  try {
    return localStorage.getItem("terassolo-theme") === "dark" ? "dark" : "light";
  } catch {
    return "light";
  }
}

function getInitialSaved(): InspectResponse[] {
  try {
    const raw = localStorage.getItem(COMPARE_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.slice(0, 3) : [];
  } catch {
    return [];
  }
}

function parseRouteState(): {
  view: "landing" | "workspace";
  profile: ProfileType;
  h3Id: string | null;
  anchors: AnchorPoint[];
} {
  const path = window.location.pathname;
  const params = new URLSearchParams(window.location.search);
  const p = params.get("profil");
  const validProfile: ProfileType =
    p === "pekerja_muda" || p === "perantau_awal" ? p : "keluarga_muda";
  const h3Id = params.get("h3");

  let anchors: AnchorPoint[] = [];
  const rawAnchors = params.get("anchors");
  if (rawAnchors) {
    try {
      const parsed = JSON.parse(rawAnchors);
      if (Array.isArray(parsed)) {
        anchors = parsed
          .filter(
            (a) =>
              a &&
              typeof a === "object" &&
              Number.isFinite(Number(a.lat)) &&
              Number.isFinite(Number(a.lon))
          )
          .slice(0, MAX_ANCHORS)
          .map((a) => ({
            label: String(a.label || "Titik Tujuan"),
            sublabel: a.sublabel ? String(a.sublabel) : undefined,
            lat: Number(a.lat),
            lon: Number(a.lon),
            h3_id: a.h3_id ? String(a.h3_id) : undefined,
          }));
      }
    } catch {
      /* ignore malformed anchors query */
    }
  }

  if (anchors.length === 0) {
    const alat = Number(params.get("anchor_lat"));
    const alon = Number(params.get("anchor_lon"));
    const alabel = params.get("anchor_label");
    if (Number.isFinite(alat) && Number.isFinite(alon) && Math.abs(alat) > 0.1) {
      anchors = [{ label: alabel || "Titik Tujuan", lat: alat, lon: alon }];
    }
  }

  const view = path.startsWith("/cek-lokasi") || Boolean(h3Id) ? "workspace" : "landing";
  return { view, profile: validProfile, h3Id, anchors };
}

function appendAnchorUnique(list: AnchorPoint[], next: AnchorPoint): AnchorPoint[] {
  if (list.length >= MAX_ANCHORS || list.some((a) => isSameAnchor(a, next))) {
    return list;
  }
  return [...list, next];
}

export function App() {
  const initialRoute = useRef(parseRouteState());
  const [view, setView] = useState<"landing" | "workspace">(initialRoute.current.view);
  const [theme, setTheme] = useState<"light" | "dark">(getInitialTheme);

  const [selectedProfile, setSelectedProfile] = useState<ProfileType>(initialRoute.current.profile);
  const [anchors, setAnchors] = useState<AnchorPoint[]>(initialRoute.current.anchors);
  const [floodFilter, setFloodFilter] = useState<FloodFilterType>("all");
  const [regionFilter, setRegionFilter] = useState<RegionFilterType>("all");

  const [cells, setCells] = useState<HexCellSummary[]>([]);
  const [loadingGrid, setLoadingGrid] = useState(false);
  const [topRecommendations, setTopRecommendations] = useState<HexCellSummary[]>([]);
  const [boundaryGeoJson, setBoundaryGeoJson] = useState<Record<string, unknown> | null>(null);
  const [roadsGeoJson, setRoadsGeoJson] = useState<Record<string, unknown> | null>(null);

  const [extruded, setExtruded] = useState(true);
  const [showPois, setShowPois] = useState(true);
  const [showListings, setShowListings] = useState(true);
  const [listings, setListings] = useState<PropertyListingItem[]>([]);
  const [listingsNonce, setListingsNonce] = useState(0);
  const [showMethodology, setShowMethodology] = useState(false);
  const [showCompare, setShowCompare] = useState(false);
  const [currentUser, setCurrentUser] = useState<UserInfo | null>(getStoredUser);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showAgentModal, setShowAgentModal] = useState(false);
  const [showAdminModal, setShowAdminModal] = useState(false);

  const [savedLocations, setSavedLocations] = useState<InspectResponse[]>(getInitialSaved);
  const [selectedCellId, setSelectedCellId] = useState<string | null>(initialRoute.current.h3Id);
  const [pendingSelectId, setPendingSelectId] = useState<string | null>(
    initialRoute.current.h3Id
  );
  const [inspection, setInspection] = useState<InspectResponse | null>(null);
  const [loadingInspect, setLoadingInspect] = useState(false);

  const [alternative, setAlternative] = useState<AlternativeResponse | null>(null);
  const [loadingAlternative, setLoadingAlternative] = useState(false);
  const [focusTarget, setFocusTarget] = useState<{ lat: number; lon: number; ts: number } | null>(
    null
  );
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [reloadNonce, setReloadNonce] = useState(0);

  const inspectAbortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
    try {
      localStorage.setItem("terassolo-theme", theme);
    } catch {
      /* ignore */
    }
  }, [theme]);

  useEffect(() => {
    try {
      localStorage.setItem(COMPARE_STORAGE_KEY, JSON.stringify(savedLocations));
    } catch {
      /* ignore */
    }
  }, [savedLocations]);

  // Verify stored JWT session on mount; attempt refresh cookie rotation if expired
  useEffect(() => {
    if (!getStoredToken()) return;
    const ac = new AbortController();
    fetchCurrentUser(ac.signal)
      .then((user) => setCurrentUser(user))
      .catch(async (err) => {
        if (isAbortError(err)) return;
        try {
          const refreshed = await refreshAuthSession(ac.signal);
          saveAuthSession(refreshed.access_token, refreshed.user);
          setCurrentUser(refreshed.user);
        } catch {
          clearAuthSession();
          setCurrentUser(null);
        }
      });
    return () => ac.abort();
  }, []);

  useEffect(() => {
    const onPopState = () => {
      const next = parseRouteState();
      setView(next.view);
      setSelectedProfile(next.profile);
      setAnchors(next.anchors);
      setPendingSelectId(next.h3Id);
    };
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  useEffect(() => {
    fetchBoundary()
      .then((res) => setBoundaryGeoJson(res.geojson))
      .catch(() => {});
    fetchOfficialRoads("all")
      .then((res) => setRoadsGeoJson(res.geojson))
      .catch(() => {});
  }, []);

  useEffect(() => {
    fetchPublicListings({ limit: 150 })
      .then(setListings)
      .catch(() => {});
  }, [listingsNonce]);

  useEffect(() => {
    if (view !== "workspace") return;
    const ctrl = new AbortController();
    setLoadingGrid(true);
    setErrorMsg(null);
    fetchHexgrid(selectedProfile, anchors, floodFilter, regionFilter, ctrl.signal)
      .then((res) => {
        setCells(res.cells);
        setTopRecommendations(res.top_recommendations);
      })
      .catch((err) => {
        if (!isAbortError(err)) {
          setErrorMsg("Gagal memuat data peta Solo Raya. Periksa koneksi lalu coba muat ulang.");
        }
      })
      .finally(() => {
        if (!ctrl.signal.aborted) setLoadingGrid(false);
      });
    return () => ctrl.abort();
  }, [view, selectedProfile, anchors, floodFilter, regionFilter, reloadNonce]);

  const handleSelectCell = useCallback(
    async (
      h3Id: string,
      shouldFly = false,
      profileOverride?: ProfileType,
      anchorsOverride?: AnchorPoint[]
    ) => {
      const prof = profileOverride ?? selectedProfile;
      const ancs = anchorsOverride !== undefined ? anchorsOverride : anchors;
      inspectAbortRef.current?.abort();
      const ctrl = new AbortController();
      inspectAbortRef.current = ctrl;

      setSelectedCellId(h3Id);
      setAlternative(null);
      setLoadingInspect(true);
      setErrorMsg(null);
      try {
        const res = await inspectCell(h3Id, prof, ancs, ctrl.signal);
        setInspection(res);
        if (shouldFly) {
          setFocusTarget({ lat: res.lat, lon: res.lon, ts: Date.now() });
        }
      } catch (err) {
        if (!isAbortError(err)) {
          setErrorMsg("Detail zona ini gagal dimuat. Silakan pilih ulang atau coba lagi.");
        }
      } finally {
        if (inspectAbortRef.current === ctrl) {
          setLoadingInspect(false);
        }
      }
    },
    [selectedProfile, anchors]
  );

  useEffect(() => {
    if (view === "workspace" && selectedCellId && !pendingSelectId) {
      void handleSelectCell(selectedCellId, false, selectedProfile, anchors);
    }
  }, [selectedProfile, anchors]);

  useEffect(() => {
    if (view === "workspace" && pendingSelectId) {
      const tid = pendingSelectId;
      setPendingSelectId(null);
      void handleSelectCell(tid, true, selectedProfile, anchors);
    }
  }, [view, pendingSelectId, selectedProfile, anchors, handleSelectCell]);

  const navigateToWorkspace = useCallback(
    (opts?: { profile?: ProfileType; h3Id?: string; anchors?: AnchorPoint[] }) => {
      const nextProf = opts?.profile ?? selectedProfile;
      const nextAnchors = opts?.anchors !== undefined ? opts.anchors : anchors;
      const params = new URLSearchParams({ profil: nextProf });
      if (opts?.h3Id) params.set("h3", opts.h3Id);
      if (nextAnchors.length > 0) {
        params.set(
          "anchors",
          JSON.stringify(nextAnchors.map(({ label, lat, lon }) => ({ label, lat, lon })))
        );
      }
      window.history.pushState(null, "", `/cek-lokasi?${params.toString()}`);
      setSelectedProfile(nextProf);
      setAnchors(nextAnchors);
      setPendingSelectId(opts?.h3Id ?? null);
      setView("workspace");
      if (nextAnchors.length > 0 && !opts?.h3Id) {
        const meanLat = nextAnchors.reduce((s, a) => s + a.lat, 0) / nextAnchors.length;
        const meanLon = nextAnchors.reduce((s, a) => s + a.lon, 0) / nextAnchors.length;
        setFocusTarget({ lat: meanLat, lon: meanLon, ts: Date.now() });
      }
    },
    [selectedProfile, anchors]
  );

  const navigateToLanding = useCallback(() => {
    window.history.pushState(null, "", "/");
    setView("landing");
  }, []);

  const handleAddAnchor = useCallback((next: AnchorPoint) => {
    setAnchors((prev) => appendAnchorUnique(prev, next));
  }, []);

  const handleRemoveAnchor = useCallback((idx: number) => {
    setAnchors((prev) => prev.filter((_, i) => i !== idx));
  }, []);

  const handleClearAnchors = useCallback(() => {
    setAnchors([]);
  }, []);

  const handleRunAlternative = useCallback(async () => {
    if (!selectedCellId) return;
    setLoadingAlternative(true);
    setErrorMsg(null);
    try {
      const alt = await findAlternatives(selectedCellId, selectedProfile, anchors, 1500);
      setAlternative(alt);
    } catch {
      setErrorMsg("Belum dapat mencari zona alternatif di sekitar titik ini.");
    } finally {
      setLoadingAlternative(false);
    }
  }, [selectedCellId, selectedProfile, anchors]);

  const handleSelectSearchResult = useCallback(
    (item: SearchResultItem) => {
      const nextAnchors = appendAnchorUnique(anchors, {
        label: item.label,
        sublabel: item.sublabel,
        lat: item.lat,
        lon: item.lon,
        h3_id: item.h3_id,
      });
      setFocusTarget({ lat: item.lat, lon: item.lon, ts: Date.now() });
      if (item.kind === "zone") {
        void handleSelectCell(item.h3_id, true, selectedProfile, nextAnchors);
      } else {
        inspectAbortRef.current?.abort();
        setSelectedCellId(null);
        setInspection(null);
        setAlternative(null);
        setLoadingInspect(false);
      }
    },
    [anchors, handleSelectCell, selectedProfile]
  );

  const handleToggleSaveCompare = useCallback((item: InspectResponse) => {
    setSavedLocations((prev) => {
      const exists = prev.some((x) => x.h3_id === item.h3_id);
      if (exists) return prev.filter((x) => x.h3_id !== item.h3_id);
      if (prev.length >= 3) return [...prev.slice(1), item];
      return [...prev, item];
    });
  }, []);

  return (
    <>
      {view === "landing" ? (
        <LandingPage
          theme={theme}
          onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
          onOpenWorkspace={navigateToWorkspace}
          onOpenMethodology={() => setShowMethodology(true)}
        />
      ) : (
        <div className="flex h-screen w-screen flex-col overflow-hidden bg-stone-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
          <TopControlBar
            selectedProfile={selectedProfile}
            onSelectProfile={setSelectedProfile}
            anchors={anchors}
            onAddAnchor={handleAddAnchor}
            onRemoveAnchor={handleRemoveAnchor}
            onClearAnchors={handleClearAnchors}
            onSelectSearchResult={handleSelectSearchResult}
            theme={theme}
            onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
            onOpenMethodology={() => setShowMethodology(true)}
            onGoHome={navigateToLanding}
            cellCount={cells.length}
            currentUser={currentUser}
            onOpenAuth={() => setShowAuthModal(true)}
            onLogout={() => {
              void logoutAccount().catch(() => {});
              clearAuthSession();
              setCurrentUser(null);
              setShowAgentModal(false);
              setShowAdminModal(false);
            }}
            onOpenAgentDashboard={() => setShowAgentModal(true)}
            onOpenAdminDashboard={() => setShowAdminModal(true)}
          />

          <div className="border-b border-slate-200 bg-white px-4 py-2 dark:border-slate-800 dark:bg-slate-900">
            <NaturalSearchBar
              profile={selectedProfile}
              compact
              onResult={(res) => {
                if (res.listings.length > 0) {
                  setListings(res.listings);
                  setShowListings(true);
                }
              }}
              onSelectListing={(listing) => {
                setFocusTarget({ lat: listing.lat, lon: listing.lon, ts: Date.now() });
                void handleSelectCell(listing.h3_id, true);
              }}
            />
          </div>

          {errorMsg && (
            <div className="flex flex-wrap items-center justify-between gap-2 bg-rose-600 px-4 py-2 text-xs font-semibold text-white">
              <span className="flex items-center gap-2">
                <AlertCircle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                {errorMsg}
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setReloadNonce((n) => n + 1)}
                  className="rounded-lg bg-white/20 px-2.5 py-1 text-[11px] font-bold hover:bg-white/30"
                >
                  Coba Lagi
                </button>
                <button
                  type="button"
                  onClick={() => setErrorMsg(null)}
                  className="rounded-lg px-2 py-1 text-[11px] hover:bg-rose-700"
                >
                  Tutup
                </button>
              </div>
            </div>
          )}

          <main className="relative flex flex-1 overflow-hidden">
            <div className="relative flex-1">
              <SoloHexMap
                theme={theme}
                cells={cells}
                loadingCells={loadingGrid}
                topRecommendations={topRecommendations}
                selectedCellId={selectedCellId}
                onSelectCell={(hid, fly) => void handleSelectCell(hid, fly)}
                onResetFilters={() => {
                  setFloodFilter("all");
                  setRegionFilter("all");
                }}
                anchors={anchors}
                floodFilter={floodFilter}
                onChangeFloodFilter={setFloodFilter}
                regionFilter={regionFilter}
                onChangeRegionFilter={setRegionFilter}
                extruded={extruded}
                onToggleExtruded={() => setExtruded((e) => !e)}
                showPois={showPois}
                onToggleShowPois={() => setShowPois((p) => !p)}
                listings={listings}
                showListings={showListings}
                onToggleShowListings={() => setShowListings((v) => !v)}
                nearbyAmenities={inspection?.nearby_amenities ?? []}
                alternative={alternative}
                boundaryGeoJson={boundaryGeoJson}
                roadsGeoJson={roadsGeoJson}
                focusTarget={focusTarget}
                savedCount={savedLocations.length}
                onOpenCompare={() => setShowCompare(true)}
                onClearSaved={() => setSavedLocations([])}
              />
            </div>

            <InspectorDrawer
              profile={selectedProfile}
              anchors={anchors}
              topRecommendations={topRecommendations}
              inspection={inspection}
              loadingInspect={loadingInspect}
              alternative={alternative}
              loadingAlternative={loadingAlternative}
              onRunAlternative={() => void handleRunAlternative()}
              onSelectCell={(hid, fly) => void handleSelectCell(hid, fly)}
              isSavedForCompare={
                inspection ? savedLocations.some((s) => s.h3_id === inspection.h3_id) : false
              }
              savedCount={savedLocations.length}
              onToggleSaveCompare={handleToggleSaveCompare}
              onOpenCompare={() => setShowCompare(true)}
              onClose={() => {
                setInspection(null);
                setSelectedCellId(null);
                setAlternative(null);
              }}
            />
          </main>
        </div>
      )}

      <CompareModal
        open={showCompare}
        items={savedLocations}
        anchors={anchors}
        onClose={() => setShowCompare(false)}
        onFocusCell={(hid) => void handleSelectCell(hid, true)}
        onRemoveItem={(hid) => setSavedLocations((prev) => prev.filter((x) => x.h3_id !== hid))}
      />

      <MethodologyModal open={showMethodology} onClose={() => setShowMethodology(false)} />

      <AuthModal
        open={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onAuthenticated={(user) => setCurrentUser(user)}
      />

      <AgentDashboardModal
        open={showAgentModal}
        onClose={() => setShowAgentModal(false)}
        onChanged={() => setListingsNonce((n) => n + 1)}
      />

      <AdminDashboardModal
        open={showAdminModal}
        onClose={() => setShowAdminModal(false)}
        onChanged={() => setListingsNonce((n) => n + 1)}
      />
    </>
  );
}

export default App;
