import { useEffect, useRef, useState } from "react";
import maplibregl from "maplibre-gl";
import { MapboxOverlay } from "@deck.gl/mapbox";
import { H3HexagonLayer } from "@deck.gl/geo-layers";
import { ArcLayer, GeoJsonLayer, ScatterplotLayer } from "@deck.gl/layers";
import { cellToBoundary, latLngToCell } from "h3-js";
import {
  Box,
  ChevronDown,
  Compass,
  Droplets,
  Eye,
  Globe,
  Home,
  Layers,
  Loader2,
  RotateCcw,
  Route,
  Scale,
  SlidersHorizontal,
  X,
} from "lucide-react";
import {
  ANCHOR_COLORS,
  formatFloodBadge,
  formatIdNumber,
  formatPoiSource,
  formatRoadSource,
  formatRoadTier,
} from "../config/brand";
import type {
  AlternativeResponse,
  AnchorPoint,
  FloodFilterType,
  HexCellSummary,
  MapModeType,
  NearbyAmenity,
  PropertyListingItem,
  RegionFilterType,
} from "../types/terassolo";

interface Props {
  theme: "light" | "dark";
  cells: HexCellSummary[];
  loadingCells: boolean;
  topRecommendations: HexCellSummary[];
  selectedCellId: string | null;
  onSelectCell: (h3Id: string, shouldFly?: boolean) => void;
  onResetFilters: () => void;
  anchors: AnchorPoint[];
  floodFilter: FloodFilterType;
  onChangeFloodFilter: (ff: FloodFilterType) => void;
  regionFilter: RegionFilterType;
  onChangeRegionFilter: (rf: RegionFilterType) => void;
  extruded: boolean;
  onToggleExtruded: () => void;
  showPois: boolean;
  onToggleShowPois: () => void;
  listings: PropertyListingItem[];
  showListings: boolean;
  onToggleShowListings: () => void;
  nearbyAmenities: NearbyAmenity[];
  alternative: AlternativeResponse | null;
  boundaryGeoJson: Record<string, unknown> | null;
  roadsGeoJson: Record<string, unknown> | null;
  focusTarget: { lat: number; lon: number; ts: number } | null;
  savedCount: number;
  onOpenCompare: () => void;
  onClearSaved: () => void;
}

const LIGHT_STYLE = "https://basemaps.cartocdn.com/gl/voyager-gl-style/style.json";
const DARK_STYLE = "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json";

const SATELLITE_STYLE: maplibregl.StyleSpecification = {
  version: 8,
  sources: {
    "esri-satellite": {
      type: "raster",
      tiles: [
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
      ],
      tileSize: 256,
      maxzoom: 19,
    },
    "carto-labels": {
      type: "raster",
      tiles: [
        "https://a.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{z}/{x}/{y}@2x.png",
        "https://b.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{z}/{x}/{y}@2x.png",
      ],
      tileSize: 256,
      maxzoom: 19,
    },
  },
  layers: [
    { id: "esri-satellite-layer", type: "raster", source: "esri-satellite" },
    { id: "carto-labels-layer", type: "raster", source: "carto-labels" },
  ],
};

function getActiveMapStyle(
  theme: "light" | "dark",
  basemap: "map" | "satellite"
): string | maplibregl.StyleSpecification {
  if (basemap === "satellite") return SATELLITE_STYLE;
  return theme === "dark" ? DARK_STYLE : LIGHT_STYLE;
}

function buildFocusHexGeoJson(selectedId: string | null, targetId: string | null) {
  const features: {
    type: "Feature";
    properties: { kind: "selected" | "target" };
    geometry: { type: "Polygon"; coordinates: [number, number][][] };
  }[] = [];

  const addHex = (h3Id: string | null, kind: "selected" | "target") => {
    if (!h3Id) return;
    const ring = cellToBoundary(h3Id, true) as [number, number][];
    if (ring.length === 0) return;
    features.push({
      type: "Feature",
      properties: { kind },
      geometry: { type: "Polygon", coordinates: [[...ring, ring[0]]] },
    });
  };

  addHex(selectedId, "selected");
  if (targetId && targetId !== selectedId) {
    addHex(targetId, "target");
  }
  return { type: "FeatureCollection", features };
}

function fitToRgba(
  cell: HexCellSummary,
  isSelected: boolean,
  isTarget: boolean,
  isDark: boolean,
  opacityPct: number
): [number, number, number, number] {
  const factor = Math.max(0, Math.min(100, opacityPct)) / 100;
  const fillAlpha = Math.round(255 * factor);
  const accentAlpha = factor === 0 ? 0 : Math.max(110, Math.round(245 * factor));
  if (isTarget) return isDark ? [16, 185, 129, accentAlpha] : [5, 150, 105, accentAlpha];
  if (isSelected) return isDark ? [45, 212, 191, accentAlpha] : [13, 148, 136, accentAlpha];
  if (cell.flood_risk_level === "tinggi") {
    return isDark ? [244, 63, 94, fillAlpha] : [225, 29, 72, fillAlpha];
  }
  if (cell.fit_score >= 70) {
    return isDark ? [16, 185, 129, fillAlpha] : [5, 150, 105, fillAlpha];
  }
  if (cell.fit_score >= 52) {
    return isDark ? [20, 184, 166, fillAlpha] : [15, 118, 110, fillAlpha];
  }
  return isDark ? [245, 158, 11, fillAlpha] : [217, 119, 6, fillAlpha];
}

function floodToRgba(
  cell: HexCellSummary,
  isSelected: boolean,
  isDark: boolean,
  opacityPct: number
): [number, number, number, number] {
  const factor = Math.max(0, Math.min(100, opacityPct)) / 100;
  const fillAlpha = Math.round(255 * factor);
  if (isSelected) return isDark ? [45, 212, 191, 240] : [13, 148, 136, 240];
  if (cell.flood_risk_level === "tinggi") return isDark ? [244, 63, 94, fillAlpha] : [225, 29, 72, fillAlpha];
  if (cell.flood_risk_level === "sedang") return isDark ? [245, 158, 11, fillAlpha] : [217, 119, 6, fillAlpha];
  return [16, 185, 129, fillAlpha];
}

export function SoloHexMap({
  theme,
  cells,
  loadingCells,
  topRecommendations,
  selectedCellId,
  onSelectCell,
  onResetFilters,
  anchors,
  floodFilter,
  onChangeFloodFilter,
  regionFilter,
  onChangeRegionFilter,
  extruded,
  onToggleExtruded,
  showPois,
  onToggleShowPois,
  listings,
  showListings,
  onToggleShowListings,
  nearbyAmenities,
  alternative,
  boundaryGeoJson,
  roadsGeoJson,
  focusTarget,
  savedCount,
  onOpenCompare,
  onClearSaved,
}: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const overlayRef = useRef<MapboxOverlay | null>(null);
  const lastStyleKeyRef = useRef<string>(`${theme}-map`);
  const onSelectRef = useRef(onSelectCell);
  onSelectRef.current = onSelectCell;

  const [basemap, setBasemap] = useState<"map" | "satellite">("map");
  const [mapMode, setMapMode] = useState<MapModeType>("fit");
  const [showRoadCorridors, setShowRoadCorridors] = useState(false);
  const [showMobileOptions, setShowMobileOptions] = useState(false);
  const [showMobileTop, setShowMobileTop] = useState(false);
  const [hexOpacity, setHexOpacity] = useState<number>(68);
  const [hoverInfo, setHoverInfo] = useState<{
    x: number;
    y: number;
    cell: HexCellSummary;
  } | null>(null);
  const [poiHoverInfo, setPoiHoverInfo] = useState<{
    x: number;
    y: number;
    poi: NearbyAmenity;
  } | null>(null);
  const [anchorHover, setAnchorHover] = useState<{
    x: number;
    y: number;
    index: number;
    label: string;
  } | null>(null);
  const [roadHover, setRoadHover] = useState<{
    x: number;
    y: number;
    name: string;
    tier: string;
    source: string;
  } | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: getActiveMapStyle(theme, basemap),
      center: [110.805, -7.565],
      zoom: 11.9,
      pitch: 42,
      bearing: -10,
      attributionControl: false,
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "bottom-right");

    const overlay = new MapboxOverlay({
      interleaved: false,
      layers: [],
    });
    map.addControl(overlay);

    mapRef.current = map;
    overlayRef.current = overlay;
    lastStyleKeyRef.current = `${theme}-${basemap}`;

    return () => {
      map.remove();
      mapRef.current = null;
      overlayRef.current = null;
    };
  }, []);

  useEffect(() => {
    const nextKey = `${theme}-${basemap}`;
    if (!mapRef.current || lastStyleKeyRef.current === nextKey) return;
    lastStyleKeyRef.current = nextKey;
    mapRef.current.setStyle(getActiveMapStyle(theme, basemap));
  }, [theme, basemap]);

  useEffect(() => {
    if (!focusTarget || !mapRef.current) return;
    mapRef.current.flyTo({
      center: [focusTarget.lon, focusTarget.lat],
      zoom: 13.5,
      pitch: 46,
      duration: 850,
    });
  }, [focusTarget]);

  useEffect(() => {
    if (!overlayRef.current) return;
    const isDark = theme === "dark";
    const targetCellId =
      alternative && !alternative.is_already_optimal
        ? alternative.recommended_shift.h3_id
        : null;
    const selectedCell = selectedCellId
      ? cells.find((c) => c.h3_id === selectedCellId) ?? null
      : null;
    const cellIdSet = new Set(cells.map((c) => c.h3_id));
    const displayRoads = showRoadCorridors || mapMode === "roads";
    const layers: unknown[] = [];

    if (boundaryGeoJson) {
      layers.push(
        new GeoJsonLayer({
          id: "surakarta-boundary-layer",
          data: boundaryGeoJson as never,
          pickable: false,
          stroked: true,
          filled: false,
          getLineColor: isDark ? [45, 212, 191, 165] : [15, 118, 110, 190],
          lineWidthMinPixels: 2,
        })
      );
    }

    const showExtruded = extruded && hexOpacity > 0 && mapMode !== "roads";
    layers.push(
      new H3HexagonLayer<HexCellSummary>({
        id: "soloraya-h3-layer",
        data: cells,
        pickable: true,
        wireframe: true,
        filled: true,
        extruded: showExtruded,
        elevationScale: showExtruded ? 4.8 : 0,
        getHexagon: (d) => d.h3_id,
        getElevation: (d) => d.fit_score,
        getFillColor: (d) => {
          if (mapMode === "flood") {
            return floodToRgba(d, d.h3_id === selectedCellId, isDark, hexOpacity);
          }
          if (mapMode === "roads") {
            const alpha = Math.round(255 * (hexOpacity / 100));
            if (d.h3_id === selectedCellId) return [13, 148, 136, 240];
            if (d.road_access_score >= 65) return [16, 185, 129, alpha];
            if (d.road_access_score >= 40) return [245, 158, 11, alpha];
            return [148, 163, 184, Math.round(alpha * 0.65)];
          }
          return fitToRgba(d, d.h3_id === selectedCellId, d.h3_id === targetCellId, isDark, hexOpacity);
        },
        getLineColor: (d) => {
          if (d.h3_id === selectedCellId) return isDark ? [45, 212, 191, 255] : [13, 148, 136, 255];
          if (d.h3_id === targetCellId) return [16, 185, 129, 255];
          return isDark ? [148, 163, 184, 55] : [71, 85, 105, 70];
        },
        lineWidthMinPixels: 1,
        updateTriggers: {
          getFillColor: [selectedCellId, targetCellId, isDark, hexOpacity, mapMode],
          getLineColor: [selectedCellId, targetCellId, isDark],
          getElevation: [extruded, hexOpacity > 0, mapMode],
        },
        onHover: (info) => {
          setAnchorHover(null);
          setRoadHover(null);
          if (info.object) {
            setHoverInfo({ x: info.x, y: info.y, cell: info.object as HexCellSummary });
          } else {
            setHoverInfo(null);
          }
        },
        onClick: (info) => {
          if (info.object) {
            onSelectRef.current((info.object as HexCellSummary).h3_id, false);
          }
        },
      })
    );

    if (displayRoads && roadsGeoJson) {
      layers.push(
        new GeoJsonLayer({
          id: "official-roads-layer",
          data: roadsGeoJson as never,
          pickable: true,
          autoHighlight: true,
          highlightColor: [255, 255, 255, 180],
          stroked: true,
          filled: false,
          lineWidthUnits: "pixels",
          getLineWidth: (f: { properties?: { tier?: string } }) =>
            f.properties?.tier === "arteri" ? 3.2 : f.properties?.tier === "kolektor" ? 2.2 : 1.5,
          getLineColor: (f: { properties?: { tier?: string } }) =>
            f.properties?.tier === "arteri"
              ? [217, 119, 6, 225]
              : f.properties?.tier === "kolektor"
              ? [2, 132, 199, 205]
              : [100, 116, 139, 175],
          onHover: (info) => {
            const obj = info.object as
              | { properties?: { remark?: string; tier?: string; source?: string } }
              | undefined;
            if (obj?.properties) {
              setHoverInfo(null);
              setPoiHoverInfo(null);
              setAnchorHover(null);
              setRoadHover({
                x: info.x,
                y: info.y,
                name: obj.properties.remark || "Ruas Jalan Utama Solo Raya",
                tier: obj.properties.tier || "lokal",
                source: obj.properties.source || "pemkot_surakarta",
              });
            } else {
              setRoadHover(null);
            }
          },
          onClick: (info) => {
            if (info.coordinate && info.coordinate.length >= 2) {
              const hid = latLngToCell(info.coordinate[1], info.coordinate[0], 9);
              if (cellIdSet.has(hid)) {
                onSelectRef.current(hid, false);
              }
            }
          },
        })
      );
    }

    if (selectedCellId || targetCellId) {
      layers.push(
        new GeoJsonLayer({
          id: "selected-hex-boundary",
          data: buildFocusHexGeoJson(selectedCellId, targetCellId) as never,
          pickable: false,
          stroked: true,
          filled: false,
          getLineColor: (f: { properties?: { kind?: string } }) =>
            f.properties?.kind === "target" ? [5, 150, 105, 255] : [13, 148, 136, 255],
          lineWidthMinPixels: 3,
        })
      );
    }

    if (anchors.length > 0 && selectedCell) {
      const arcData = anchors
        .map((anc, idx) => ({ from: selectedCell, to: anc, idx }))
        .filter(({ from, to }) => {
          const dLat = Math.abs(from.lat - to.lat);
          const dLon = Math.abs(from.lon - to.lon);
          return dLat > 0.002 || dLon > 0.002;
        });
      if (arcData.length > 0) {
        layers.push(
          new ArcLayer({
            id: "anchor-commute-arcs",
            data: arcData,
            pickable: false,
            getWidth: 2.5,
            getHeight: 0.28,
            getSourcePosition: (d: { from: HexCellSummary; to: AnchorPoint }) => [d.from.lon, d.from.lat, 30],
            getTargetPosition: (d: { from: HexCellSummary; to: AnchorPoint }) => [d.to.lon, d.to.lat, 65],
            getSourceColor: [20, 184, 166, 175],
            getTargetColor: (d: { idx: number }) => {
              const rgb = ANCHOR_COLORS[d.idx % ANCHOR_COLORS.length];
              return [rgb[0], rgb[1], rgb[2], 235];
            },
          })
        );
      }
    }

    if (anchors.length > 0) {
      const pinData = anchors.map((anc, idx) => ({ ...anc, idx }));
      layers.push(
        new ScatterplotLayer<AnchorPoint & { idx: number }>({
          id: "anchor-point-pins",
          data: pinData,
          pickable: true,
          radiusMinPixels: 10,
          radiusMaxPixels: 14,
          getPosition: (d) => [d.lon, d.lat, 90],
          getFillColor: (d) => {
            const rgb = ANCHOR_COLORS[d.idx % ANCHOR_COLORS.length];
            return [rgb[0], rgb[1], rgb[2], 255];
          },
          getLineColor: [255, 255, 255, 255],
          stroked: true,
          lineWidthMinPixels: 3,
          onHover: (info) => {
            if (info.object) {
              const obj = info.object as AnchorPoint & { idx: number };
              setHoverInfo(null);
              setPoiHoverInfo(null);
              setRoadHover(null);
              setAnchorHover({
                x: info.x,
                y: info.y,
                index: obj.idx,
                label: obj.label,
              });
            } else {
              setAnchorHover(null);
            }
          },
        })
      );
    }

    if (showListings && listings.length > 0) {
      layers.push(
        new ScatterplotLayer<PropertyListingItem>({
          id: "dummy-listings-layer",
          data: listings,
          pickable: true,
          radiusMinPixels: 6,
          radiusMaxPixels: 10,
          getPosition: (d) => [d.lon, d.lat, 55],
          getFillColor: (d) =>
            d.transaction_type === "sewa" ? [5, 150, 105, 240] : [217, 119, 6, 240],
          getLineColor: [255, 255, 255, 255],
          stroked: true,
          lineWidthMinPixels: 1.5,
          onClick: (info) => {
            if (info.object) {
              onSelectRef.current((info.object as PropertyListingItem).h3_id, false);
            }
          },
        })
      );
    }

    if (showPois && nearbyAmenities.length > 0) {
      layers.push(
        new ScatterplotLayer<NearbyAmenity>({
          id: "nearby-amenities-layer",
          data: nearbyAmenities,
          pickable: true,
          radiusMinPixels: 5,
          radiusMaxPixels: 9,
          getPosition: (d) => [d.lon, d.lat, 40],
          getFillColor: (d) =>
            d.amenity_group === "health" || d.amenity_group === "education"
              ? [13, 148, 136, 235]
              : [217, 119, 6, 225],
          getLineColor: isDark ? [15, 23, 42, 255] : [255, 255, 255, 255],
          stroked: true,
          lineWidthMinPixels: 1.5,
          onHover: (info) => {
            if (info.object) {
              setHoverInfo(null);
              setAnchorHover(null);
              setPoiHoverInfo({ x: info.x, y: info.y, poi: info.object as NearbyAmenity });
            } else {
              setPoiHoverInfo(null);
            }
          },
        })
      );
    }

    if (alternative && !alternative.is_already_optimal) {
      layers.push(
        new ArcLayer<AlternativeResponse>({
          id: "alternative-arc-layer",
          data: [alternative],
          pickable: false,
          getWidth: 4.5,
          getHeight: 0.4,
          getSourcePosition: (d) => [d.origin.lon, d.origin.lat, 35],
          getTargetPosition: (d) => [d.recommended_shift.lon, d.recommended_shift.lat, 45],
          getSourceColor: [225, 29, 72, 240],
          getTargetColor: [5, 150, 105, 240],
        })
      );
    }

    overlayRef.current.setProps({ layers: layers as never });
  }, [
    cells,
    selectedCellId,
    theme,
    extruded,
    showPois,
    listings,
    showListings,
    nearbyAmenities,
    alternative,
    boundaryGeoJson,
    roadsGeoJson,
    showRoadCorridors,
    basemap,
    mapMode,
    hexOpacity,
    anchors,
  ]);

  const mapWidth = containerRef.current?.clientWidth ?? 900;
  const mapHeight = containerRef.current?.clientHeight ?? 650;

  return (
    <div className="relative h-full w-full overflow-hidden bg-stone-100 dark:bg-slate-950">
      <div ref={containerRef} className="h-full w-full" />

      {/* Top-Left Map Controls (Solid surfaces, no excessive blur) */}
      <div className="pointer-events-auto absolute left-3 top-3 z-10 flex max-w-[calc(100%-24px)] flex-wrap items-center gap-1.5">
        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          {[
            { value: "all" as RegionFilterType, label: "Solo Raya" },
            { value: "kota" as RegionFilterType, label: "Kota Solo" },
            { value: "penyangga" as RegionFilterType, label: "Penyangga" },
          ].map((r) => (
            <button
              key={r.value}
              type="button"
              onClick={() => onChangeRegionFilter(r.value)}
              className={`min-h-[38px] sm:min-h-[30px] rounded-lg px-2.5 text-[11px] font-bold transition ${
                regionFilter === r.value
                  ? "bg-teal-600 text-white"
                  : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
              }`}
            >
              {r.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          {[
            { value: "all" as FloodFilterType, label: "Semua" },
            { value: "aman" as FloodFilterType, label: "Aman Banjir" },
          ].map((f) => (
            <button
              key={f.value}
              type="button"
              onClick={() => onChangeFloodFilter(f.value)}
              className={`min-h-[38px] sm:min-h-[30px] rounded-lg px-2.5 text-[11px] font-bold transition ${
                floodFilter === f.value
                  ? "bg-emerald-600 text-white"
                  : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <button
            type="button"
            onClick={() => setMapMode("fit")}
            className={`min-h-[38px] sm:min-h-[30px] rounded-lg px-2 text-[11px] font-bold transition ${
              mapMode === "fit"
                ? "bg-slate-900 text-white dark:bg-teal-500"
                : "text-slate-600 dark:text-slate-300"
            }`}
          >
            Skor Hunian
          </button>
          <button
            type="button"
            onClick={() => setMapMode("flood")}
            className={`flex min-h-[38px] sm:min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold transition ${
              mapMode === "flood"
                ? "bg-rose-600 text-white"
                : "text-slate-600 dark:text-slate-300"
            }`}
          >
            <Droplets className="h-3 w-3" aria-hidden="true" />
            <span>Banjir</span>
          </button>
          <button
            type="button"
            onClick={() => setMapMode("roads")}
            className={`flex min-h-[38px] sm:min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold transition ${
              mapMode === "roads"
                ? "bg-amber-600 text-white"
                : "text-slate-600 dark:text-slate-300"
            }`}
          >
            <Route className="h-3 w-3" aria-hidden="true" />
            <span>Jalan</span>
          </button>
        </div>

        {/* Mobile View Options Toggle */}
        <div className="relative md:hidden">
          <button
            type="button"
            onClick={() => setShowMobileOptions((v) => !v)}
            className="flex min-h-[40px] items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-2.5 text-[11px] font-bold text-slate-700 shadow-xs dark:border-slate-800 dark:bg-slate-900 dark:text-slate-200"
          >
            <SlidersHorizontal className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Tampilan</span>
          </button>
          {showMobileOptions && (
            <div className="absolute left-0 top-12 z-30 flex w-48 flex-col gap-1 rounded-xl border border-slate-200 bg-white p-1.5 shadow-xl dark:border-slate-700 dark:bg-slate-900">
              <button
                type="button"
                onClick={onToggleExtruded}
                className="flex min-h-[40px] items-center justify-between rounded-lg px-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                <span>Bentuk 3D</span>
                <span className="text-teal-600">{extruded ? "Aktif" : "Mati"}</span>
              </button>
              <button
                type="button"
                onClick={onToggleShowPois}
                className="flex min-h-[40px] items-center justify-between rounded-lg px-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                <span>Titik Fasilitas</span>
                <span className="text-teal-600">{showPois ? "Aktif" : "Mati"}</span>
              </button>
              <button
                type="button"
                onClick={() => setShowRoadCorridors((v) => !v)}
                className="flex min-h-[40px] items-center justify-between rounded-lg px-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                <span>Koridor Jalan</span>
                <span className="text-teal-600">{showRoadCorridors ? "Aktif" : "Mati"}</span>
              </button>
              <button
                type="button"
                onClick={() => setBasemap((b) => (b === "map" ? "satellite" : "map"))}
                className="flex min-h-[40px] items-center justify-between rounded-lg px-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                <span>Latar Peta</span>
                <span className="text-teal-600">{basemap === "satellite" ? "Satelit" : "Peta"}</span>
              </button>
            </div>
          )}
        </div>

        {/* Desktop Layer Toggles */}
        <div className="hidden md:flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 shadow-xs dark:border-slate-800 dark:bg-slate-900">
          <button
            type="button"
            onClick={onToggleExtruded}
            className={`flex min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold ${
              extruded ? "bg-teal-50 text-teal-700 dark:bg-teal-500/15 dark:text-teal-300" : "text-slate-500"
            }`}
          >
            <Box className="h-3 w-3" aria-hidden="true" />
            <span>3D</span>
          </button>
          <button
            type="button"
            onClick={onToggleShowPois}
            className={`flex min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold ${
              showPois ? "bg-teal-50 text-teal-700 dark:bg-teal-500/15 dark:text-teal-300" : "text-slate-500"
            }`}
          >
            <Eye className="h-3 w-3" aria-hidden="true" />
            <span>Fasilitas</span>
          </button>
          <button
            type="button"
            onClick={onToggleShowListings}
            className={`flex min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold ${
              showListings ? "bg-amber-50 text-amber-800 dark:bg-amber-500/20 dark:text-amber-200" : "text-slate-500"
            }`}
          >
            <Home className="h-3 w-3" aria-hidden="true" />
            <span>Listing</span>
          </button>
          <button
            type="button"
            onClick={() => setShowRoadCorridors((v) => !v)}
            className={`flex min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold ${
              showRoadCorridors ? "bg-amber-50 text-amber-800 dark:bg-amber-500/20 dark:text-amber-200" : "text-slate-500"
            }`}
          >
            <Layers className="h-3 w-3" aria-hidden="true" />
            <span>Koridor</span>
          </button>
          <button
            type="button"
            onClick={() => setBasemap((b) => (b === "map" ? "satellite" : "map"))}
            className={`flex min-h-[30px] items-center gap-1 rounded-lg px-2 text-[11px] font-bold ${
              basemap === "satellite" ? "bg-slate-900 text-white" : "text-slate-600 dark:text-slate-300"
            }`}
          >
            <Globe className="h-3 w-3" aria-hidden="true" />
            <span>{basemap === "satellite" ? "Satelit" : "Peta"}</span>
          </button>
        </div>

        {loadingCells && (
          <div className="flex items-center gap-1.5 rounded-xl border border-teal-200 bg-white px-2.5 py-1.5 text-[11px] font-semibold text-teal-700 shadow-xs dark:border-teal-500/30 dark:bg-slate-900 dark:text-teal-300">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            <span>Memuat peta...</span>
          </div>
        )}
      </div>

      {/* Empty Map Filter State */}
      {!loadingCells && cells.length === 0 && (
        <div className="pointer-events-auto absolute left-1/2 top-1/2 z-20 w-72 -translate-x-1/2 -translate-y-1/2 rounded-2xl border border-slate-200 bg-white p-4 text-center shadow-xl dark:border-slate-700 dark:bg-slate-900">
          <p className="text-xs font-bold text-slate-900 dark:text-white">
            Tidak ada zona yang cocok dengan filter ini
          </p>
          <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">
            Kembalikan filter wilayah atau banjir untuk melihat semua zona Solo Raya.
          </p>
          <button
            type="button"
            onClick={onResetFilters}
            className="mt-3 inline-flex min-h-[40px] items-center gap-1.5 rounded-xl bg-teal-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-teal-500"
          >
            <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Reset Filter</span>
          </button>
        </div>
      )}

      {/* Bottom-Left Legend (Dynamic by mapMode) + Mobile Top 5 Sheet */}
      <div className="pointer-events-auto absolute bottom-3 left-3 z-10 flex max-w-[calc(100%-70px)] flex-col gap-2">
        {!selectedCellId && topRecommendations.length > 0 && (
          <div className="md:hidden">
            {showMobileTop && (
              <div className="mb-2 max-h-60 w-72 overflow-y-auto rounded-2xl border border-slate-200 bg-white p-2 shadow-xl dark:border-slate-700 dark:bg-slate-900">
                <div className="mb-1.5 flex items-center justify-between px-1.5 text-[11px] font-bold text-slate-700 dark:text-slate-200">
                  <span>Top 5 Zona Rekomendasi</span>
                  <button
                    type="button"
                    onClick={() => setShowMobileTop(false)}
                    aria-label="Tutup daftar top 5"
                    className="rounded p-1 text-slate-400"
                  >
                    <X className="h-3.5 w-3.5" aria-hidden="true" />
                  </button>
                </div>
                <div className="space-y-1">
                  {topRecommendations.map((rec, idx) => (
                    <button
                      key={rec.h3_id}
                      type="button"
                      onClick={() => {
                        setShowMobileTop(false);
                        onSelectCell(rec.h3_id, true);
                      }}
                      className="flex min-h-[44px] w-full items-center justify-between gap-2 rounded-xl px-2.5 py-2 text-left text-xs hover:bg-teal-50 dark:hover:bg-slate-800"
                    >
                      <div className="min-w-0">
                        <div className="truncate font-bold text-slate-900 dark:text-white">
                          #{idx + 1} {rec.zone_name}
                        </div>
                        <div className="truncate text-[10px] text-slate-500">
                          {rec.kabupaten_kota} · {formatIdNumber(rec.anchor_distance_km)} km
                        </div>
                      </div>
                      <span className="shrink-0 rounded-md bg-emerald-50 px-1.5 py-0.5 text-xs font-extrabold tabular-nums text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300">
                        {rec.fit_score.toFixed(0)}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}
            <button
              type="button"
              onClick={() => setShowMobileTop((v) => !v)}
              className="flex min-h-[44px] items-center gap-2 rounded-xl border border-teal-200 bg-white px-3.5 py-2 text-xs font-bold text-slate-900 shadow-lg dark:border-teal-500/30 dark:bg-slate-900 dark:text-white"
            >
              <Compass className="h-4 w-4 text-teal-600" aria-hidden="true" />
              <span>Top 5 Rekomendasi ({topRecommendations[0].zone_name})</span>
              <ChevronDown
                className={`h-3.5 w-3.5 transition ${showMobileTop ? "rotate-180" : ""}`}
                aria-hidden="true"
              />
            </button>
          </div>
        )}

        <div className="rounded-xl border border-slate-200/90 bg-white/95 px-3 py-2 text-[11px] shadow-md backdrop-blur-sm dark:border-slate-800 dark:bg-slate-900/95">
          {mapMode === "fit" && (
            <div className="flex flex-wrap items-center gap-3 font-semibold text-slate-700 dark:text-slate-300">
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-600" />
                Sangat Cocok (&ge;70)
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-teal-600" />
                Cocok (52 sampai 69)
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-amber-500" />
                Moderat (&lt;52)
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-rose-600" />
                Rawan Banjir Tinggi
              </span>
            </div>
          )}
          {mapMode === "flood" && (
            <div className="flex flex-wrap items-center gap-3 font-semibold text-slate-700 dark:text-slate-300">
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-600" />
                Relatif Aman Banjir
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-amber-500" />
                Waspada Genangan
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-rose-600" />
                Rawan Banjir Tinggi
              </span>
            </div>
          )}
          {mapMode === "roads" && (
            <div className="flex flex-wrap items-center gap-3 font-semibold text-slate-700 dark:text-slate-300">
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-600" />
                Akses Baik (&ge;65)
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-amber-500" />
                Akses Sedang (40 sampai 64)
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-slate-400" />
                Jalan Lingkungan Sempit (&lt;40)
              </span>
            </div>
          )}

          {(showRoadCorridors || mapMode === "roads") && (
            <div className="mt-1.5 flex flex-wrap items-center gap-3 border-t border-slate-200/80 pt-1.5 text-[10px] font-semibold text-slate-600 dark:border-slate-800 dark:text-slate-300">
              <span className="flex items-center gap-1.5">
                <span className="h-0.5 w-4 rounded bg-amber-600" />
                Arteri / Tol
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-0.5 w-4 rounded bg-sky-600" />
                Kolektor Solo Raya
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-0.5 w-4 rounded bg-slate-500" />
                Lokal Surakarta
              </span>
            </div>
          )}

          <div className="mt-1.5 flex items-center gap-2 text-[10px] text-slate-500 dark:text-slate-400">
            <label htmlFor="hex-opacity-slider">Transparansi</label>
            <input
              id="hex-opacity-slider"
              type="range"
              min={15}
              max={95}
              value={hexOpacity}
              onChange={(e) => setHexOpacity(Number(e.target.value))}
              className="h-1.5 w-24 accent-teal-600"
            />
            <span className="tabular-nums">{hexOpacity}%</span>
          </div>
        </div>
      </div>

      {/* Bottom-Center Floating Compare Tray */}
      {savedCount > 0 && (
        <div className="pointer-events-auto absolute bottom-3 left-1/2 z-20 flex -translate-x-1/2 items-center gap-2 rounded-2xl border border-slate-200 bg-white px-3.5 py-2 shadow-xl dark:border-slate-700 dark:bg-slate-900">
          <span className="text-xs font-bold text-slate-800 dark:text-slate-200">
            {savedCount}/3 lokasi disimpan
          </span>
          <button
            type="button"
            onClick={onOpenCompare}
            className="flex min-h-[36px] items-center gap-1.5 rounded-xl bg-teal-600 px-3 py-1 text-xs font-bold text-white hover:bg-teal-500"
          >
            <Scale className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Bandingkan</span>
          </button>
          <button
            type="button"
            onClick={onClearSaved}
            aria-label="Hapus semua simpanan"
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800"
          >
            <X className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>
      )}

      {/* Hover Tooltip */}
      {hoverInfo && (
        <div
          className="pointer-events-none absolute z-30 w-60 rounded-xl border border-slate-200 bg-white/95 p-2.5 text-xs shadow-xl backdrop-blur-sm dark:border-slate-700 dark:bg-slate-900/95"
          style={{
            left: Math.min(Math.max(12, hoverInfo.x + 14), mapWidth - 252),
            top: Math.min(Math.max(12, hoverInfo.y + 14), mapHeight - 135),
          }}
        >
          <div className="flex items-start justify-between gap-2">
            <div>
              <div className="font-extrabold text-slate-900 dark:text-white">
                {hoverInfo.cell.zone_name}
              </div>
              <div className="text-[10px] text-slate-500 dark:text-slate-400">
                {hoverInfo.cell.kelurahan_name ? `${hoverInfo.cell.kelurahan_name}, ` : ""}
                {hoverInfo.cell.kabupaten_kota}
              </div>
            </div>
            <span className="rounded-md bg-teal-50 px-1.5 py-0.5 text-xs font-extrabold tabular-nums text-teal-700 dark:bg-teal-500/15 dark:text-teal-300">
              {hoverInfo.cell.fit_score.toFixed(0)}
            </span>
          </div>
          <div className="mt-1.5 text-[10px] font-semibold text-slate-700 dark:text-slate-300">
            {hoverInfo.cell.archetype_label}
          </div>
          <div className="mt-1 flex items-center justify-between text-[10px] text-slate-500 dark:text-slate-400">
            <span className="tabular-nums">
              {formatIdNumber(hoverInfo.cell.anchor_distance_km)} km (~{hoverInfo.cell.est_commute_min.toFixed(0)} mnt)
            </span>
            <span>{formatFloodBadge(hoverInfo.cell.flood_risk_level).label}</span>
          </div>
        </div>
      )}

      {poiHoverInfo && (
        <div
          className="pointer-events-none absolute z-30 max-w-[220px] rounded-xl border border-slate-200 bg-white p-2 text-[11px] shadow-lg dark:border-slate-700 dark:bg-slate-900"
          style={{
            left: Math.min(Math.max(12, poiHoverInfo.x + 12), mapWidth - 230),
            top: Math.min(Math.max(12, poiHoverInfo.y + 12), mapHeight - 80),
          }}
        >
          <div className="truncate font-bold text-slate-900 dark:text-white">
            {poiHoverInfo.poi.name}
          </div>
          <div className="text-[10px] text-slate-500 dark:text-slate-400">
            {poiHoverInfo.poi.distance_m.toFixed(0)} m · {formatPoiSource(poiHoverInfo.poi.source)}
          </div>
        </div>
      )}

      {anchorHover && (
        <div
          className="pointer-events-none absolute z-30 max-w-[230px] rounded-xl border border-teal-200 bg-teal-50 p-2 text-[11px] shadow-lg dark:border-teal-500/30 dark:bg-slate-900"
          style={{
            left: Math.min(Math.max(12, anchorHover.x + 12), mapWidth - 240),
            top: Math.min(Math.max(12, anchorHover.y + 12), mapHeight - 70),
          }}
        >
          <div className="text-[10px] font-bold uppercase text-teal-700 dark:text-teal-300">
            Titik Tujuan #{anchorHover.index + 1}
          </div>
          <div className="truncate font-bold text-slate-900 dark:text-white">
            {anchorHover.label}
          </div>
        </div>
      )}

      {roadHover && (
        <div
          className="pointer-events-none absolute z-30 max-w-[240px] rounded-xl border border-amber-200 bg-white p-2 text-[11px] shadow-lg dark:border-slate-700 dark:bg-slate-900"
          style={{
            left: Math.min(Math.max(12, roadHover.x + 12), mapWidth - 250),
            top: Math.min(Math.max(12, roadHover.y + 12), mapHeight - 75),
          }}
        >
          <div className="truncate font-bold text-slate-900 dark:text-white">
            {roadHover.name}
          </div>
          <div className="text-[10px] text-slate-500 dark:text-slate-400">
            {formatRoadTier(roadHover.tier)} · {formatRoadSource(roadHover.source)}
          </div>
        </div>
      )}
    </div>
  );
}
