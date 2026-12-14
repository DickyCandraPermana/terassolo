import { useCallback, useEffect, useRef, useState } from "react";
import { AlertCircle } from "lucide-react";
import { CompareModal } from "./components/CompareModal";
import { InspectorDrawer } from "./components/InspectorDrawer";
import { LandingPage } from "./components/LandingPage";
import { MethodologyModal } from "./components/MethodologyModal";
import { SoloHexMap } from "./components/SoloHexMap";
import { TopControlBar } from "./components/TopControlBar";
import {
  fetchBoundary,
  fetchHexgrid,
  fetchOfficialRoads,
  findAlternatives,
  inspectCell,
} from "./lib/api";
import type {
  AlternativeResponse,
  AnchorPoint,
  FloodFilterType,
  HexCellSummary,
  InspectResponse,
  ProfileType,
  RegionFilterType,
  SearchResultItem,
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
  anchor: AnchorPoint | null;
} {
  const path = window.location.pathname;
  const params = new URLSearchParams(window.location.search);
  const p = params.get("profil");
  const validProfile: ProfileType =
    p === "pekerja_muda" || p === "perantau_awal" ? p : "keluarga_muda";
  const h3Id = params.get("h3");
  const alat = Number(params.get("anchor_lat"));
  const alon = Number(params.get("anchor_lon"));
  const alabel = params.get("anchor_label");
  const anchor =
    Number.isFinite(alat) && Number.isFinite(alon) && Math.abs(alat) > 0.1
      ? { label: alabel || "Titik Tujuan", lat: alat, lon: alon }
      : null;
  const view = path.startsWith("/cek-lokasi") || Boolean(h3Id) ? "workspace" : "landing";
  return { view, profile: validProfile, h3Id, anchor };
}

export function App() {
  const initialRoute = useRef(parseRouteState());
  const [view, setView] = useState<"landing" | "workspace">(initialRoute.current.view);
  const [theme, setTheme] = useState<"light" | "dark">(getInitialTheme);

  const [selectedProfile, setSelectedProfile] = useState<ProfileType>(initialRoute.current.profile);
  const [anchor, setAnchor] = useState<AnchorPoint | null>(initialRoute.current.anchor);
  const [floodFilter, setFloodFilter] = useState<FloodFilterType>("all");
  const [regionFilter, setRegionFilter] = useState<RegionFilterType>("all");

  const [cells, setCells] = useState<HexCellSummary[]>([]);
  const [loadingGrid, setLoadingGrid] = useState(false);
  const [topRecommendations, setTopRecommendations] = useState<HexCellSummary[]>([]);
  const [boundaryGeoJson, setBoundaryGeoJson] = useState<Record<string, unknown> | null>(null);
  const [roadsGeoJson, setRoadsGeoJson] = useState<Record<string, unknown> | null>(null);

  const [extruded, setExtruded] = useState(true);
  const [showPois, setShowPois] = useState(true);
  const [showMethodology, setShowMethodology] = useState(false);
  const [showCompare, setShowCompare] = useState(false);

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

  useEffect(() => {
    const onPopState = () => {
      const next = parseRouteState();
      setView(next.view);
      setSelectedProfile(next.profile);
      setAnchor(next.anchor);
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
    if (view !== "workspace") return;
    const ctrl = new AbortController();
    setLoadingGrid(true);
    setErrorMsg(null);
    fetchHexgrid(selectedProfile, anchor, floodFilter, regionFilter, ctrl.signal)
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
  }, [view, selectedProfile, anchor, floodFilter, regionFilter, reloadNonce]);

  const handleSelectCell = useCallback(
    async (
      h3Id: string,
      shouldFly = false,
      profileOverride?: ProfileType,
      anchorOverride?: AnchorPoint | null
    ) => {
      const prof = profileOverride ?? selectedProfile;
      const anc = anchorOverride !== undefined ? anchorOverride : anchor;
      inspectAbortRef.current?.abort();
      const ctrl = new AbortController();
      inspectAbortRef.current = ctrl;

      setSelectedCellId(h3Id);
      setAlternative(null);
      setLoadingInspect(true);
      setErrorMsg(null);
      try {
        const res = await inspectCell(h3Id, prof, anc, ctrl.signal);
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
    [selectedProfile, anchor]
  );

  useEffect(() => {
    if (view === "workspace" && selectedCellId && !pendingSelectId) {
      void handleSelectCell(selectedCellId, false, selectedProfile, anchor);
    }
  }, [selectedProfile, anchor]);

  useEffect(() => {
    if (view === "workspace" && pendingSelectId) {
      const tid = pendingSelectId;
      setPendingSelectId(null);
      void handleSelectCell(tid, true, selectedProfile, anchor);
    }
  }, [view, pendingSelectId, selectedProfile, anchor, handleSelectCell]);

  const navigateToWorkspace = useCallback(
    (opts?: { profile?: ProfileType; h3Id?: string; anchor?: AnchorPoint | null }) => {
      const nextProf = opts?.profile ?? selectedProfile;
      const nextAnc = opts?.anchor !== undefined ? opts.anchor : anchor;
      const params = new URLSearchParams({ profil: nextProf });
      if (opts?.h3Id) params.set("h3", opts.h3Id);
      if (nextAnc) {
        params.set("anchor_lat", String(nextAnc.lat));
        params.set("anchor_lon", String(nextAnc.lon));
        params.set("anchor_label", nextAnc.label);
      }
      window.history.pushState(null, "", `/cek-lokasi?${params.toString()}`);
      setSelectedProfile(nextProf);
      setAnchor(nextAnc ?? null);
      setPendingSelectId(opts?.h3Id ?? null);
      setView("workspace");
      if (nextAnc && !opts?.h3Id) {
        setFocusTarget({ lat: nextAnc.lat, lon: nextAnc.lon, ts: Date.now() });
      }
    },
    [selectedProfile, anchor]
  );

  const navigateToLanding = useCallback(() => {
    window.history.pushState(null, "", "/");
    setView("landing");
  }, []);

  const handleRunAlternative = useCallback(async () => {
    if (!selectedCellId) return;
    setLoadingAlternative(true);
    setErrorMsg(null);
    try {
      const alt = await findAlternatives(selectedCellId, selectedProfile, anchor, 1500);
      setAlternative(alt);
    } catch {
      setErrorMsg("Belum dapat mencari zona alternatif di sekitar titik ini.");
    } finally {
      setLoadingAlternative(false);
    }
  }, [selectedCellId, selectedProfile, anchor]);

  const handleSelectSearchResult = useCallback(
    (item: SearchResultItem) => {
      setFocusTarget({ lat: item.lat, lon: item.lon, ts: Date.now() });
      if (item.kind === "zone") {
        void handleSelectCell(item.h3_id, true, selectedProfile, {
          label: item.label,
          sublabel: item.sublabel,
          lat: item.lat,
          lon: item.lon,
          h3_id: item.h3_id,
        });
      } else {
        inspectAbortRef.current?.abort();
        setSelectedCellId(null);
        setInspection(null);
        setAlternative(null);
        setLoadingInspect(false);
      }
    },
    [handleSelectCell, selectedProfile]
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
            anchor={anchor}
            onSetAnchor={setAnchor}
            onSelectSearchResult={handleSelectSearchResult}
            theme={theme}
            onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
            onOpenMethodology={() => setShowMethodology(true)}
            onGoHome={navigateToLanding}
            cellCount={cells.length}
          />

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
                anchor={anchor}
                floodFilter={floodFilter}
                onChangeFloodFilter={setFloodFilter}
                regionFilter={regionFilter}
                onChangeRegionFilter={setRegionFilter}
                extruded={extruded}
                onToggleExtruded={() => setExtruded((e) => !e)}
                showPois={showPois}
                onToggleShowPois={() => setShowPois((p) => !p)}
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
              anchor={anchor}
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
        anchor={anchor}
        onClose={() => setShowCompare(false)}
        onFocusCell={(hid) => void handleSelectCell(hid, true)}
        onRemoveItem={(hid) => setSavedLocations((prev) => prev.filter((x) => x.h3_id !== hid))}
      />

      <MethodologyModal open={showMethodology} onClose={() => setShowMethodology(false)} />
    </>
  );
}

export default App;
