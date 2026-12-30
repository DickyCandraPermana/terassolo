import { useEffect, useState } from "react";
import {
  AlertTriangle,
  Bookmark,
  Building2,
  Check,
  CheckCircle2,
  ClipboardCheck,
  Compass,
  Copy,
  Download,
  ExternalLink,
  Loader2,
  MapPin,
  Printer,
  Route,
  Scale,
  ShieldAlert,
  TrainFront,
  X,
} from "lucide-react";
import {
  ANCHOR_BADGE_BG,
  buildGoogleMapsUrl,
  buildPropertyLookupUrls,
  buildSingleWhatsappSummary,
  formatAmenityGroup,
  formatCostHint,
  formatFloodBadge,
  formatIdNumber,
  formatPoiSource,
  PROFILE_UI,
} from "../config/brand";
import { fetchAreaMarketSummary, recordLeadClick } from "../lib/api";
import { formatRupiahShort } from "../lib/auth";
import { downloadHexKml } from "../lib/kml";
import type {
  AlternativeResponse,
  AnchorPoint,
  AreaMarketSummary,
  HexCellSummary,
  InspectResponse,
  ProfileType,
} from "../types/terassolo";
import { AlternativeCard } from "./AlternativeCard";
import { FactorWaterfallChart } from "./FactorWaterfallChart";

interface Props {
  profile: ProfileType;
  anchors: AnchorPoint[];
  topRecommendations: HexCellSummary[];
  inspection: InspectResponse | null;
  loadingInspect: boolean;
  alternative: AlternativeResponse | null;
  loadingAlternative: boolean;
  onRunAlternative: () => void;
  onSelectCell: (h3Id: string, shouldFly?: boolean) => void;
  isSavedForCompare: boolean;
  savedCount: number;
  onToggleSaveCompare: (item: InspectResponse) => void;
  onOpenCompare: () => void;
  onClose: () => void;
}

const BADGE_CLASSES: Record<"emerald" | "teal" | "amber" | "rose", string> = {
  emerald:
    "bg-emerald-50 text-emerald-700 ring-emerald-200 dark:bg-emerald-500/15 dark:text-emerald-300 dark:ring-emerald-500/40",
  teal: "bg-teal-50 text-teal-700 ring-teal-200 dark:bg-teal-500/15 dark:text-teal-300 dark:ring-teal-500/40",
  amber:
    "bg-amber-50 text-amber-800 ring-amber-200 dark:bg-amber-500/15 dark:text-amber-200 dark:ring-amber-500/40",
  rose: "bg-rose-50 text-rose-700 ring-rose-200 dark:bg-rose-500/15 dark:text-rose-300 dark:ring-rose-500/40",
};

export function InspectorDrawer({
  profile,
  anchors,
  topRecommendations,
  inspection,
  loadingInspect,
  alternative,
  loadingAlternative,
  onRunAlternative,
  onSelectCell,
  isSavedForCompare,
  savedCount,
  onToggleSaveCompare,
  onOpenCompare,
  onClose,
}: Props) {
  const [copiedWa, setCopiedWa] = useState(false);
  const [activeTab, setActiveTab] = useState<"lingkungan" | "fasilitas" | "properti">("lingkungan");
  const [groupFilter, setGroupFilter] = useState<string>("all");
  const [areaSummary, setAreaSummary] = useState<AreaMarketSummary | null>(null);
  const [loadingArea, setLoadingArea] = useState(false);
  const [clickedCounts, setClickedCounts] = useState<Record<string, number>>({});

  useEffect(() => {
    setGroupFilter("all");
  }, [inspection?.h3_id]);

  useEffect(() => {
    if (!inspection?.h3_id) {
      setAreaSummary(null);
      return;
    }
    const ctrl = new AbortController();
    setLoadingArea(true);
    fetchAreaMarketSummary(inspection.h3_id, 1.5, ctrl.signal)
      .then(setAreaSummary)
      .catch(() => {
        /* ignore aborted */
      })
      .finally(() => {
        if (!ctrl.signal.aborted) setLoadingArea(false);
      });
    return () => ctrl.abort();
  }, [inspection?.h3_id]);

  if (!inspection && !loadingInspect) {
    return (
      <aside className="hidden md:flex w-[400px] shrink-0 flex-col overflow-y-auto border-l border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-950/95">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-teal-50 text-teal-600 ring-1 ring-teal-200 dark:bg-slate-900 dark:text-teal-400 dark:ring-slate-800">
            <Compass className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-sm font-extrabold text-slate-900 dark:text-white">
              {anchors.length > 1
                ? `Rekomendasi Seimbang (${anchors.length} Tujuan)`
                : anchors.length === 1
                ? `Rekomendasi dekat ${anchors[0].label}`
                : "Mulai Kenali Zona Solo Raya"}
            </h2>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              Profil aktif: {PROFILE_UI[profile].label}
            </p>
          </div>
        </div>

        {anchors.length > 1 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {anchors.map((a, idx) => (
              <span
                key={`${a.label}-${a.lat}-${a.lon}`}
                className="inline-flex items-center gap-1 rounded-full bg-stone-100 px-2 py-0.5 text-[10px] font-semibold text-slate-700 dark:bg-slate-900 dark:text-slate-300"
              >
                <span
                  className={`flex h-3.5 w-3.5 items-center justify-center rounded-full text-[8px] font-extrabold text-white ${
                    ANCHOR_BADGE_BG[idx % ANCHOR_BADGE_BG.length]
                  }`}
                >
                  {idx + 1}
                </span>
                <span className="max-w-[140px] truncate">{a.label}</span>
              </span>
            ))}
          </div>
        )}

        <p className="mt-3 text-xs leading-relaxed text-slate-600 dark:text-slate-400">
          {anchors.length > 1
            ? "Skor zona disusun agar jarak tempuhmu ke semua titik tujuan tetap seimbang. Klik salah satu rekomendasi atau area peta."
            : "Pilih salah satu rekomendasi berikut atau klik area mana saja di peta untuk melihat skor hunian, keamanan banjir, serta checklist survei lapangan."}
        </p>

        {topRecommendations.length > 0 && (
          <div className="mt-4 space-y-2">
            <div className="flex items-center justify-between text-[11px] font-bold text-slate-700 dark:text-slate-300">
              <span className="flex items-center gap-1.5">
                <MapPin className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" aria-hidden="true" />
                Top 5 Zona untuk Profilmu
              </span>
              <span className="text-[10px] font-medium text-slate-500 dark:text-slate-400">
                Klik untuk detail
              </span>
            </div>
            {topRecommendations.map((rec, idx) => {
              const fb = formatFloodBadge(rec.flood_risk_level);
              return (
                <button
                  key={rec.h3_id}
                  type="button"
                  onClick={() => onSelectCell(rec.h3_id, true)}
                  className="w-full rounded-xl border border-slate-200 bg-stone-50/70 p-3 text-left transition hover:border-teal-400 hover:bg-teal-50/40 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-teal-500"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <div className="flex items-center gap-1.5">
                        <span className="flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-teal-600 text-[10px] font-bold text-white">
                          {idx + 1}
                        </span>
                        <span className="truncate text-xs font-bold text-slate-900 dark:text-white">
                          {rec.zone_name}
                        </span>
                      </div>
                      <p className="mt-0.5 truncate text-[11px] text-slate-500 dark:text-slate-400">
                        {rec.kelurahan_name ? `${rec.kelurahan_name}, ` : ""}
                        {rec.kabupaten_kota} · {rec.archetype_label}
                      </p>
                    </div>
                    <span className="shrink-0 rounded-lg bg-emerald-50 px-2 py-0.5 text-xs font-extrabold tabular-nums text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300">
                      {rec.fit_score.toFixed(0)}
                    </span>
                  </div>
                  <div className="mt-2 flex flex-wrap items-center gap-2 text-[10px] text-slate-600 dark:text-slate-300">
                    <span className="tabular-nums">
                      {formatIdNumber(rec.anchor_distance_km)} km (~{rec.est_commute_min.toFixed(0)} mnt)
                    </span>
                    <span>·</span>
                    <span
                      className={
                        fb.tone === "emerald"
                          ? "font-semibold text-emerald-700 dark:text-emerald-400"
                          : "font-semibold text-amber-700 dark:text-amber-300"
                      }
                    >
                      {fb.label}
                    </span>
                    <span>·</span>
                    <span>Biaya {rec.cost_tier}</span>
                  </div>
                </button>
              );
            })}
          </div>
        )}
      </aside>
    );
  }

  if (loadingInspect || !inspection) {
    return (
      <aside className="fixed inset-0 z-30 flex w-full flex-col items-center justify-center bg-white p-6 md:static md:w-[420px] md:shrink-0 md:border-l md:border-slate-200 dark:bg-slate-950 dark:md:border-slate-800">
        <Loader2 className="h-7 w-7 animate-spin text-teal-600 dark:text-teal-400" aria-hidden="true" />
        <p className="mt-3 text-xs font-semibold text-slate-600 dark:text-slate-300">
          Memuat profil lingkungan, jarak komuter, dan info banjir...
        </p>
      </aside>
    );
  }

  const floodBadge = formatFloodBadge(inspection.flood_risk_level);
  const costInfo = formatCostHint(inspection.cost_tier);
  const lookupUrls = buildPropertyLookupUrls(inspection);

  const filteredAmenities =
    groupFilter === "all"
      ? inspection.nearby_amenities
      : inspection.nearby_amenities.filter((a) => a.amenity_group === groupFilter);

  const handleCopyWa = async () => {
    try {
      await navigator.clipboard.writeText(
        buildSingleWhatsappSummary(inspection, anchors, alternative)
      );
      setCopiedWa(true);
      window.setTimeout(() => setCopiedWa(false), 1800);
    } catch {
      /* ignore clipboard denial */
    }
  };

  return (
    <aside className="fixed inset-0 z-30 flex w-full flex-col overflow-hidden bg-stone-50 md:static md:w-[420px] md:shrink-0 md:border-l md:border-slate-200 dark:bg-slate-950 dark:md:border-slate-800">
      {/* Header */}
      <div className="border-b border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-bold text-slate-700 dark:bg-slate-800 dark:text-slate-200">
                {inspection.kabupaten_kota}
              </span>
              <span className="rounded-full bg-teal-50 px-2 py-0.5 text-[10px] font-bold text-teal-700 dark:bg-teal-500/15 dark:text-teal-300">
                {inspection.archetype_label}
              </span>
              <span className="font-mono text-[10px] text-slate-500 dark:text-slate-400">
                #{inspection.h3_id.slice(-6)}
              </span>
            </div>
            <h2 className="mt-1.5 truncate text-base font-extrabold text-slate-900 dark:text-white">
              {inspection.zone_name}
            </h2>
            <p className="truncate text-[11px] text-slate-500 dark:text-slate-400">
              {inspection.kelurahan_name
                ? `Kel. ${inspection.kelurahan_name}, Kec. ${inspection.kecamatan_name}`
                : `Kawasan ${inspection.kecamatan_name}`}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Tutup panel inspeksi"
            className="flex h-11 w-11 md:h-9 md:w-9 shrink-0 items-center justify-center rounded-xl border border-slate-200 text-slate-500 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        {/* Quick Top 5 Switcher Strip */}
        {topRecommendations.length > 0 && (
          <div className="mt-2.5 flex items-center gap-1 overflow-x-auto pb-0.5">
            <span className="shrink-0 text-[10px] font-semibold text-slate-500 dark:text-slate-400">
              Top 5:
            </span>
            {topRecommendations.map((rec, idx) => {
              const active = rec.h3_id === inspection.h3_id;
              return (
                <button
                  key={rec.h3_id}
                  type="button"
                  onClick={() => onSelectCell(rec.h3_id, true)}
                  title={`${rec.zone_name} (${rec.fit_score.toFixed(0)})`}
                  className={`shrink-0 rounded-lg px-2 py-1 text-[10px] font-bold tabular-nums transition ${
                    active
                      ? "bg-teal-600 text-white"
                      : "bg-stone-100 text-slate-700 hover:bg-teal-50 dark:bg-slate-800 dark:text-slate-300"
                  }`}
                >
                  #{idx + 1} {rec.zone_name.split("&")[0].trim()}
                </button>
              );
            })}
          </div>
        )}

        {/* Verdict & 3 KPIs */}
        <div className="mt-3 flex flex-wrap items-center gap-1.5">
          <span
            className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-bold ring-1 ${
              BADGE_CLASSES[inspection.verdict_tone]
            }`}
          >
            {inspection.verdict_tone === "rose" ? (
              <ShieldAlert className="h-3.5 w-3.5" aria-hidden="true" />
            ) : inspection.verdict_tone === "amber" ? (
              <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            {inspection.verdict_label}
          </span>
        </div>

        <div className="mt-3 grid grid-cols-3 gap-2">
          <div className="rounded-xl border border-slate-200 bg-stone-50 p-2.5 dark:border-slate-800 dark:bg-slate-950">
            <div className="text-[10px] font-semibold text-slate-500 dark:text-slate-400">
              Skor Hunian
            </div>
            <div className="mt-0.5 text-lg font-extrabold tabular-nums text-teal-700 dark:text-teal-300">
              {inspection.fit_score.toFixed(0)}
              <span className="text-[11px] font-semibold text-slate-400">/100</span>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-stone-50 p-2.5 dark:border-slate-800 dark:bg-slate-950">
            <div className="text-[10px] font-semibold text-slate-500 dark:text-slate-400">
              {anchors.length > 1
                ? "Rata-rata Tujuan"
                : anchors.length === 1
                ? "Ke Tujuan"
                : "Ke Pusat"}
            </div>
            <div className="mt-0.5 text-sm font-extrabold tabular-nums text-slate-900 dark:text-white">
              {formatIdNumber(inspection.anchor_distance_km)} km
            </div>
            <div className="text-[10px] tabular-nums text-slate-500 dark:text-slate-400">
              ~{inspection.est_commute_min.toFixed(0)} mnt
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-stone-50 p-2.5 dark:border-slate-800 dark:bg-slate-950">
            <div className="text-[10px] font-semibold text-slate-500 dark:text-slate-400">
              Banjir / Biaya
            </div>
            <div
              className={`mt-0.5 text-xs font-extrabold ${
                floodBadge.tone === "rose"
                  ? "text-rose-600 dark:text-rose-400"
                  : floodBadge.tone === "amber"
                  ? "text-amber-700 dark:text-amber-300"
                  : "text-emerald-700 dark:text-emerald-400"
              }`}
            >
              {inspection.flood_risk_level === "rendah"
                ? "Aman"
                : inspection.flood_risk_level === "sedang"
                ? "Waspada"
                : "Rawan"}
            </div>
            <div className="truncate text-[10px] text-slate-500 dark:text-slate-400">
              {inspection.cost_tier}
            </div>
          </div>
        </div>

        {/* Action Row */}
        <div className="mt-3 flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => onToggleSaveCompare(inspection)}
            className={`flex min-h-[44px] md:min-h-[36px] flex-1 items-center justify-center gap-1.5 rounded-xl border px-2.5 py-1.5 text-xs font-bold transition ${
              isSavedForCompare
                ? "border-teal-600 bg-teal-600 text-white"
                : "border-slate-200 bg-white text-slate-800 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            }`}
          >
            <Bookmark className="h-3.5 w-3.5" aria-hidden="true" />
            <span>{isSavedForCompare ? "Tersimpan" : "Bandingkan"}</span>
          </button>

          {savedCount > 0 && (
            <button
              type="button"
              onClick={onOpenCompare}
              aria-label={`Buka perbandingan (${savedCount} tersimpan)`}
              className="flex min-h-[44px] md:min-h-[36px] items-center gap-1 rounded-xl border border-teal-200 bg-teal-50 px-2.5 py-1.5 text-xs font-bold text-teal-700 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
            >
              <Scale className="h-3.5 w-3.5" aria-hidden="true" />
              <span>({savedCount})</span>
            </button>
          )}

          <button
            type="button"
            onClick={handleCopyWa}
            className="flex min-h-[44px] md:min-h-[36px] items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-bold text-slate-800 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
            title="Salin ringkasan dan checklist survei ke WhatsApp"
          >
            {copiedWa ? (
              <Check className="h-3.5 w-3.5 text-emerald-600" aria-hidden="true" />
            ) : (
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            <span>{copiedWa ? "Tersalin" : "WA + Checklist"}</span>
          </button>

          <button
            type="button"
            onClick={() => window.print()}
            aria-label="Cetak ringkasan"
            className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
          >
            <Printer className="h-3.5 w-3.5" aria-hidden="true" />
          </button>

          <button
            type="button"
            onClick={() => downloadHexKml(inspection, alternative)}
            aria-label="Unduh batas area KML"
            className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
          >
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>

        {/* Sub-tabs */}
        <div className="mt-3 grid grid-cols-3 gap-1 rounded-xl bg-slate-100 p-1 dark:bg-slate-800">
          <button
            type="button"
            onClick={() => setActiveTab("lingkungan")}
            className={`min-h-[40px] md:min-h-[32px] rounded-lg text-[11px] font-bold transition ${
              activeTab === "lingkungan"
                ? "bg-white text-slate-900 shadow-xs dark:bg-slate-900 dark:text-white"
                : "text-slate-600 dark:text-slate-400"
            }`}
          >
            Lingkungan
          </button>
          <button
            type="button"
            onClick={() => setActiveTab("fasilitas")}
            className={`min-h-[40px] md:min-h-[32px] rounded-lg text-[11px] font-bold transition ${
              activeTab === "fasilitas"
                ? "bg-white text-slate-900 shadow-xs dark:bg-slate-900 dark:text-white"
                : "text-slate-600 dark:text-slate-400"
            }`}
          >
            Fasilitas ({inspection.nearby_amenities.length})
          </button>
          <button
            type="button"
            onClick={() => setActiveTab("properti")}
            className={`min-h-[40px] md:min-h-[32px] rounded-lg text-[11px] font-bold transition ${
              activeTab === "properti"
                ? "bg-white text-slate-900 shadow-xs dark:bg-slate-900 dark:text-white"
                : "text-slate-600 dark:text-slate-400"
            }`}
          >
            Properti ({areaSummary?.active_count ?? 0})
          </button>
        </div>
      </div>

      {/* Scrollable Body */}
      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {activeTab === "lingkungan" ? (
          <>
            {/* Per-anchor breakdown when >= 2 anchors are active */}
            {inspection.anchor_distances && inspection.anchor_distances.length > 1 && (
              <div className="rounded-2xl border border-teal-200 bg-white p-3.5 text-xs dark:border-teal-500/30 dark:bg-slate-900">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-xs font-bold text-slate-900 dark:text-white">
                    Jarak ke Tiap Titik Tujuan ({inspection.anchor_distances.length})
                  </h3>
                  <span className="text-[10px] font-semibold text-teal-700 dark:text-teal-300">
                    Rata-rata {formatIdNumber(inspection.anchor_distance_km)} km
                  </span>
                </div>
                <ul className="mt-2.5 space-y-2">
                  {inspection.anchor_distances.map((ad, idx) => (
                    <li
                      key={`${ad.label}-${idx}`}
                      className="flex items-center justify-between gap-2 rounded-xl bg-stone-50 px-2.5 py-2 dark:bg-slate-950"
                    >
                      <div className="flex min-w-0 items-center gap-2">
                        <span
                          className={`flex h-4 w-4 shrink-0 items-center justify-center rounded-full text-[9px] font-extrabold text-white ${
                            ANCHOR_BADGE_BG[idx % ANCHOR_BADGE_BG.length]
                          }`}
                        >
                          {idx + 1}
                        </span>
                        <span className="truncate font-semibold text-slate-800 dark:text-slate-200">
                          {ad.label}
                        </span>
                      </div>
                      <span className="shrink-0 font-bold tabular-nums text-slate-900 dark:text-white">
                        {formatIdNumber(ad.distance_km)} km (~{ad.est_commute_min.toFixed(0)} mnt)
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Bottleneck Warning */}
            {inspection.bottleneck_warnings.length > 0 && (
              <div className="rounded-2xl border border-amber-200 bg-amber-50/90 p-3.5 text-xs dark:border-amber-500/30 dark:bg-amber-500/15">
                <div className="flex items-start gap-2">
                  <TrainFront className="mt-0.5 h-4 w-4 shrink-0 text-amber-700 dark:text-amber-300" aria-hidden="true" />
                  <div>
                    <p className="font-bold text-amber-900 dark:text-amber-200">
                      Catatan Rute Komuter ({inspection.bottleneck_warnings[0].name})
                    </p>
                    <p className="mt-1 text-[11px] leading-relaxed text-amber-800 dark:text-amber-300">
                      {inspection.bottleneck_warnings[0].note}
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* Archetype & Flood context */}
            <div className="rounded-2xl border border-slate-200 bg-white p-3.5 text-xs dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-xs font-bold text-slate-900 dark:text-white">
                  Karakter: {inspection.archetype_label}
                </h3>
                <span className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">
                  {costInfo.hint.split("(")[0].trim()}
                </span>
              </div>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
                {inspection.archetype_desc}
              </p>
              <div className="mt-2.5 rounded-xl border border-slate-100 bg-stone-50 p-2.5 text-[11px] dark:border-slate-800 dark:bg-slate-950">
                <span className="font-bold text-slate-800 dark:text-slate-200">
                  Cek Banjir &amp; Sungai:{" "}
                </span>
                <span className="text-slate-600 dark:text-slate-400">{inspection.flood_note}</span>
              </div>
              {inspection.official_data_coverage_note && (
                <div className="mt-2 rounded-xl border border-[#E5DFD3] bg-[#F7F5F0] p-2.5 text-[11px] text-[#44403C] dark:border-[#302C28] dark:bg-[#11100E] dark:text-[#D6D1C7]">
                  <span className="font-bold text-[#1B4332] dark:text-[#52B788]">
                    Cakupan Data Wilayah:{" "}
                  </span>
                  <span>{inspection.official_data_coverage_note}</span>
                </div>
              )}
            </div>

            {/* Alternative shift CTA / Result */}
            {alternative ? (
              <AlternativeCard
                alternative={alternative}
                onJumpToShift={(hid) => onSelectCell(hid, true)}
              />
            ) : (
              <button
                type="button"
                onClick={onRunAlternative}
                disabled={loadingAlternative}
                className="flex min-h-[44px] w-full items-center justify-center gap-2 rounded-2xl bg-teal-600 px-4 py-2.5 text-xs font-bold text-white shadow-xs transition hover:bg-teal-500 disabled:opacity-60"
              >
                {loadingAlternative ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Compass className="h-4 w-4" aria-hidden="true" />
                )}
                <span>Carikan Alternatif Lebih Nyaman (&lt; 1,5 km)</span>
              </button>
            )}

            {/* Factor Waterfall */}
            <FactorWaterfallChart
              baseScore={inspection.base_score}
              fitScore={inspection.fit_score}
              contributions={inspection.factor_contributions}
            />

            {/* Physical Metrics Snapshot */}
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              <div className="rounded-2xl border border-slate-200 bg-white p-3 dark:border-slate-800 dark:bg-slate-900">
                <div className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-500 dark:text-slate-400">
                  <Building2 className="h-3.5 w-3.5 text-teal-600" aria-hidden="true" />
                  <span>Hunian &amp; Warga</span>
                </div>
                <div className="mt-1.5 text-sm font-extrabold tabular-nums text-slate-900 dark:text-white">
                  {inspection.res_buildings} rumah
                </div>
                <p className="mt-0.5 text-[10px] text-slate-500 dark:text-slate-400">
                  ~{inspection.est_population.toLocaleString("id-ID")} penduduk · kepadatan{" "}
                  {Math.round(inspection.building_coverage * 100)}%
                </p>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-3 dark:border-slate-800 dark:bg-slate-900">
                <div className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-500 dark:text-slate-400">
                  <Route className="h-3.5 w-3.5 text-teal-600" aria-hidden="true" />
                  <span>Jalan &amp; BST</span>
                </div>
                <div className="mt-1.5 text-sm font-extrabold tabular-nums text-slate-900 dark:text-white">
                  Skor Jalan {inspection.road_access_score.toFixed(0)}/100
                </div>
                <p className="mt-0.5 text-[10px] text-slate-500 dark:text-slate-400">
                  {inspection.bst_stops_500m} halte BST (500 m) · {inspection.major_roads} jalan utama
                </p>
              </div>
            </div>

            {/* Survey Checklist */}
            <div className="rounded-2xl border border-slate-200 bg-white p-3.5 dark:border-slate-800 dark:bg-slate-900">
              <div className="mb-2.5 flex items-center gap-2">
                <ClipboardCheck className="h-4 w-4 text-teal-600 dark:text-teal-400" aria-hidden="true" />
                <h3 className="text-xs font-bold text-slate-900 dark:text-white">
                  Checklist Wajib Saat Survei Lokasi
                </h3>
              </div>
              <ul className="space-y-2.5">
                {inspection.survey_checklist.map((chk) => (
                  <li key={chk.id} className="text-[11px]">
                    <div className="flex items-start gap-2">
                      <span
                        className={`mt-0.5 shrink-0 rounded px-1.5 py-0.5 text-[9px] font-extrabold uppercase ${
                          chk.priority === "wajib"
                            ? "bg-amber-100 text-amber-800 dark:bg-amber-500/20 dark:text-amber-300"
                            : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"
                        }`}
                      >
                        {chk.priority}
                      </span>
                      <div>
                        <p className="font-bold text-slate-800 dark:text-slate-200">{chk.title}</p>
                        <p className="mt-0.5 text-slate-500 dark:text-slate-400">{chk.reason}</p>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            </div>

            {/* Property Search Links */}
            <div className="rounded-2xl border border-slate-200 bg-white p-3.5 dark:border-slate-800 dark:bg-slate-900">
              <h3 className="text-xs font-bold text-slate-900 dark:text-white">
                Cari Unit Tersedia di Zona Ini
              </h3>
              <div className="mt-2.5 flex flex-wrap gap-2">
                <a
                  href={lookupUrls.rentHouseUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-xl border border-slate-200 bg-stone-50 px-2.5 py-1.5 text-[11px] font-semibold text-slate-700 hover:border-teal-500 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-300"
                >
                  <span>Cari Kontrakan</span>
                  <ExternalLink className="h-3 w-3" aria-hidden="true" />
                </a>
                <a
                  href={lookupUrls.buyHouseUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-xl border border-slate-200 bg-stone-50 px-2.5 py-1.5 text-[11px] font-semibold text-slate-700 hover:border-teal-500 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-300"
                >
                  <span>Cari Rumah Dijual</span>
                  <ExternalLink className="h-3 w-3" aria-hidden="true" />
                </a>
                <a
                  href={lookupUrls.kosUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-xl border border-slate-200 bg-stone-50 px-2.5 py-1.5 text-[11px] font-semibold text-slate-700 hover:border-teal-500 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-300"
                >
                  <span>Cari Kos Awal</span>
                  <ExternalLink className="h-3 w-3" aria-hidden="true" />
                </a>
                <a
                  href={buildGoogleMapsUrl(inspection.lat, inspection.lon, inspection.zone_name)}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex min-h-[36px] items-center gap-1 rounded-xl border border-teal-200 bg-teal-50 px-2.5 py-1.5 text-[11px] font-semibold text-teal-700 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
                >
                  <MapPin className="h-3 w-3" aria-hidden="true" />
                  <span>Lihat di Google Maps</span>
                </a>
              </div>
            </div>
          </>
        ) : activeTab === "properti" ? (
          <div className="space-y-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-3.5 text-xs dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-xs font-bold text-slate-900 dark:text-white">
                  Ringkasan Pasar Radius 1,5 km
                </h3>
                <span className="rounded-full bg-amber-50 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:bg-amber-500/20 dark:text-amber-200">
                  Data Dummy Terkalibrasi
                </span>
              </div>
              {loadingArea ? (
                <div className="flex justify-center py-6">
                  <Loader2 className="h-5 w-5 animate-spin text-teal-600" aria-hidden="true" />
                </div>
              ) : areaSummary ? (
                <div className="mt-2.5 grid grid-cols-2 gap-2">
                  <div className="rounded-xl bg-stone-50 p-2.5 dark:bg-slate-950">
                    <div className="text-[10px] font-semibold text-slate-500">Median Harga Jual</div>
                    <div className="mt-0.5 font-mono text-xs font-extrabold text-teal-700 dark:text-teal-300">
                      {formatRupiahShort(areaSummary.median_sale_price_idr)}
                    </div>
                    <div className="text-[10px] text-slate-400">{areaSummary.sale_count} unit dijual</div>
                  </div>
                  <div className="rounded-xl bg-stone-50 p-2.5 dark:bg-slate-950">
                    <div className="text-[10px] font-semibold text-slate-500">Median Sewa / Tahun</div>
                    <div className="mt-0.5 font-mono text-xs font-extrabold text-emerald-700 dark:text-emerald-300">
                      {formatRupiahShort(areaSummary.median_rent_year_idr, "tahun")}
                    </div>
                    <div className="text-[10px] text-slate-400">{areaSummary.rent_count} unit disewa</div>
                  </div>
                </div>
              ) : null}
            </div>

            {areaSummary && areaSummary.listings.length === 0 ? (
              <div className="rounded-2xl border border-slate-200 bg-white p-6 text-center text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900">
                Belum ada listing dummy aktif dalam radius 1,5 km dari zona ini.
              </div>
            ) : (
              <div className="space-y-2.5">
                {(areaSummary?.listings ?? []).map((item) => {
                  const clickCount = clickedCounts[item.id] ?? item.lead_clicks_count;
                  return (
                    <div
                      key={item.id}
                      className="rounded-2xl border border-slate-200 bg-white p-3 text-xs dark:border-slate-800 dark:bg-slate-900"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="rounded bg-amber-50 px-1.5 py-0.5 text-[10px] font-bold uppercase text-amber-800 dark:bg-amber-500/20 dark:text-amber-200">
                          {item.property_type} · {item.transaction_type}
                        </span>
                        <span className="font-mono text-xs font-extrabold text-teal-700 dark:text-teal-300">
                          {formatRupiahShort(item.price_idr, item.price_period)}
                        </span>
                      </div>
                      <h4 className="mt-1.5 font-bold text-slate-900 dark:text-white">{item.title}</h4>
                      <p className="mt-0.5 text-[10px] text-slate-500">
                        LT {item.land_area_m2} m² · LB {item.building_area_m2} m² · {item.distance_km ?? "-"} km · {item.agency_name || item.agent_name}
                      </p>
                      <div className="mt-2.5 flex items-center justify-between gap-2">
                        <span className="text-[10px] font-semibold text-slate-500">
                          {clickCount} klik kontak
                        </span>
                        <button
                          type="button"
                          onClick={async () => {
                            try {
                              const res = await recordLeadClick(item.id, "inspector");
                              setClickedCounts((prev) => ({ ...prev, [item.id]: res.total_clicks }));
                              window.open(res.contact_url, "_blank", "noopener,noreferrer");
                            } catch {
                              /* ignore */
                            }
                          }}
                          className="inline-flex min-h-[34px] items-center gap-1 rounded-xl bg-teal-600 px-3 text-[11px] font-bold text-white hover:bg-teal-500"
                        >
                          <span>Hubungi Agen</span>
                          <ExternalLink className="h-3 w-3" aria-hidden="true" />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        ) : (
          <div className="space-y-3">
            <div className="flex flex-wrap gap-1.5">
              {[
                { key: "all", label: "Semua" },
                { key: "health", label: `Faskes (${inspection.health_1km})` },
                { key: "education", label: `Sekolah (${inspection.edu_1km})` },
                { key: "retail", label: `Belanja (${inspection.retail_1km})` },
                { key: "food", label: `Kuliner (${inspection.food_1km})` },
                { key: "transit", label: `Transit (${inspection.transit_1km})` },
              ].map((t) => (
                <button
                  key={t.key}
                  type="button"
                  onClick={() => setGroupFilter(t.key)}
                  className={`min-h-[34px] rounded-full px-2.5 py-1 text-[11px] font-semibold transition ${
                    groupFilter === t.key
                      ? "bg-teal-600 text-white"
                      : "bg-white text-slate-600 ring-1 ring-slate-200 dark:bg-slate-900 dark:text-slate-300 dark:ring-slate-800"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            {filteredAmenities.length === 0 ? (
              <div className="rounded-2xl border border-slate-200 bg-white p-6 text-center text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900">
                Tidak ada fasilitas kategori ini dalam radius sekitar 850 m.
              </div>
            ) : (
              <div className="space-y-2">
                {filteredAmenities.map((poi) => (
                  <div
                    key={poi.poi_id}
                    className="rounded-xl border border-slate-200 bg-white p-3 text-xs dark:border-slate-800 dark:bg-slate-900"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <p className="truncate font-bold text-slate-900 dark:text-white">
                          {poi.name}
                        </p>
                        <p className="mt-0.5 text-[10px] text-slate-500 dark:text-slate-400">
                          {formatAmenityGroup(poi.amenity_group)} · {formatPoiSource(poi.source)}
                        </p>
                      </div>
                      <span className="shrink-0 rounded-md bg-slate-100 px-1.5 py-0.5 text-[10px] font-bold tabular-nums text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                        {poi.distance_m.toFixed(0)} m
                      </span>
                    </div>
                    {poi.address && (
                      <p className="mt-1 truncate text-[10px] text-slate-500">{poi.address}</p>
                    )}
                    <div className="mt-2 flex items-center gap-3 text-[10px] font-semibold">
                      <a
                        href={buildGoogleMapsUrl(poi.lat, poi.lon, poi.name)}
                        target="_blank"
                        rel="noreferrer"
                        className="text-teal-700 hover:underline dark:text-teal-300"
                      >
                        Buka di Maps
                      </a>
                      {poi.website && (
                        <a
                          href={poi.website}
                          target="_blank"
                          rel="noreferrer"
                          className="text-slate-600 hover:underline dark:text-slate-400"
                        >
                          Situs
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </aside>
  );
}
