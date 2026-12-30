import { useState } from "react";
import {
  AlertTriangle,
  Loader2,
  MapPin,
  Search,
  SlidersHorizontal,
  X,
} from "lucide-react";
import { runNlSearch } from "../lib/api";
import { formatRupiahShort } from "../lib/auth";
import type {
  NLSearchResponse,
  ProfileType,
  PropertyListingItem,
} from "../types/terassolo";

interface Props {
  profile: ProfileType;
  compact?: boolean;
  onResult?: (res: NLSearchResponse) => void;
  onSelectListing?: (listing: PropertyListingItem) => void;
}

const EXAMPLE_PROMPTS = [
  "Cari tanah minimal 300 m² di Solo dekat SMA 1",
  "Rumah keluarga bebas banjir di Colomadu di bawah 900 juta",
  "Kos murah dekat UNS di bawah 1,2 juta per bulan",
];

export function NaturalSearchBar({
  profile,
  compact = false,
  onResult,
  onSelectListing,
}: Props) {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<NLSearchResponse | null>(null);

  const handleSearch = async (textToRun?: string) => {
    const q = (textToRun ?? query).trim();
    if (q.length < 2) return;
    if (textToRun) setQuery(textToRun);
    setLoading(true);
    setError(null);
    try {
      const res = await runNlSearch(q, profile, 8);
      setResponse(res);
      onResult?.(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Pencarian bahasa alami gagal dijalankan.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={compact ? "w-full" : "w-full rounded-2xl border border-slate-200 bg-white p-3.5 shadow-sm dark:border-slate-800 dark:bg-slate-900"}>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void handleSearch();
        }}
        className="flex items-center gap-2"
      >
        <div className="relative flex-1">
          <Search
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            aria-hidden="true"
          />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ketik kebutuhan hunian alami, mis. rumah bebas banjir dekat SMA 1..."
            className="min-h-[42px] w-full rounded-xl border border-slate-200 bg-stone-50 pl-9 pr-8 text-xs text-slate-900 placeholder:text-slate-500 focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white dark:placeholder:text-slate-400"
          />
          {query && (
            <button
              type="button"
              onClick={() => {
                setQuery("");
                setResponse(null);
                setError(null);
              }}
              aria-label="Hapus pencarian"
              className="absolute right-2 top-1/2 -translate-y-1/2 rounded-md p-1 text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800"
            >
              <X className="h-3.5 w-3.5" aria-hidden="true" />
            </button>
          )}
        </div>
        <button
          type="submit"
          disabled={loading || query.trim().length < 2}
          className="flex min-h-[42px] shrink-0 items-center gap-1.5 rounded-xl bg-teal-600 px-3.5 text-xs font-bold text-white hover:bg-teal-500 disabled:opacity-50"
        >
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          ) : (
            <SlidersHorizontal className="h-3.5 w-3.5" aria-hidden="true" />
          )}
          <span>Cari</span>
        </button>
      </form>

      <div className="mt-2 flex flex-wrap gap-1.5">
        {EXAMPLE_PROMPTS.map((chip) => (
          <button
            key={chip}
            type="button"
            onClick={() => void handleSearch(chip)}
            className="rounded-full border border-slate-200 bg-stone-50 px-2.5 py-1 text-[10px] font-semibold text-slate-600 transition hover:border-teal-400 hover:bg-teal-50 hover:text-teal-800 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-300 dark:hover:border-teal-500"
          >
            {chip}
          </button>
        ))}
      </div>

      {error && (
        <div className="mt-2 rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-[11px] font-semibold text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
          {error}
        </div>
      )}

      {response && (
        <div className="mt-3 space-y-2.5 rounded-xl border border-slate-200 bg-stone-50 p-3 dark:border-slate-800 dark:bg-slate-950">
          <div className="flex flex-wrap items-center justify-between gap-2 text-[10px]">
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="rounded-md bg-teal-600 px-2 py-0.5 font-bold text-white">
                {response.parser_mode === "llm_structured" ? "Parser LLM JSON" : "Parser Aturan Lokal"}
              </span>
              {response.parsed.property_type && (
                <span className="rounded-md bg-white px-2 py-0.5 font-semibold text-slate-700 ring-1 ring-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:ring-slate-700">
                  {response.parsed.property_type}
                </span>
              )}
              {response.parsed.min_land_area_m2 != null && (
                <span className="rounded-md bg-white px-2 py-0.5 font-semibold text-slate-700 ring-1 ring-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:ring-slate-700">
                  LT &ge; {response.parsed.min_land_area_m2} m²
                </span>
              )}
              {response.parsed.max_price_idr != null && (
                <span className="rounded-md bg-white px-2 py-0.5 font-semibold text-slate-700 ring-1 ring-slate-200 dark:bg-slate-900 dark:text-slate-200 dark:ring-slate-700">
                  &le; {formatRupiahShort(response.parsed.max_price_idr, response.parsed.price_period ?? undefined)}
                </span>
              )}
              {response.parsed.avoid_flood_high && (
                <span className="rounded-md bg-emerald-50 px-2 py-0.5 font-semibold text-emerald-700 ring-1 ring-emerald-200 dark:bg-emerald-500/15 dark:text-emerald-300 dark:ring-emerald-500/30">
                  Hindari Banjir Tinggi
                </span>
              )}
              {response.parsed.anchors.map((a) => (
                <span
                  key={a.name}
                  className="rounded-md bg-amber-50 px-2 py-0.5 font-semibold text-amber-800 ring-1 ring-amber-200 dark:bg-amber-500/15 dark:text-amber-300 dark:ring-amber-500/30"
                >
                  Dekat {a.name} (&le; {a.max_km} km)
                </span>
              ))}
            </div>
            <span className="font-mono text-slate-500">
              {response.exact_match_count} cocok pasti · {response.latency_ms.toFixed(0)} ms
            </span>
          </div>

          {response.relaxed && response.relaxation_reason && (
            <div className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 p-2.5 text-[11px] text-amber-900 dark:border-amber-500/30 dark:bg-amber-500/15 dark:text-amber-200">
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-600" aria-hidden="true" />
              <div>
                <p className="font-bold">Kriteria Dilonggarkan Otomatis</p>
                <p className="mt-0.5 leading-snug">{response.relaxation_reason}</p>
              </div>
            </div>
          )}

          {response.listings.length > 0 && (
            <div className="grid gap-2 sm:grid-cols-2">
              {response.listings.slice(0, 4).map((l) => (
                <button
                  key={l.id}
                  type="button"
                  onClick={() => onSelectListing?.(l)}
                  className="flex flex-col items-start rounded-xl border border-slate-200 bg-white p-2.5 text-left transition hover:border-teal-500 dark:border-slate-800 dark:bg-slate-900"
                >
                  <div className="flex w-full items-center justify-between gap-2">
                    <span className="rounded bg-amber-50 px-1.5 py-0.5 text-[9px] font-bold uppercase text-amber-800 dark:bg-amber-500/20 dark:text-amber-200">
                      {l.property_type} · {l.transaction_type}
                    </span>
                    <span className="font-mono text-[11px] font-extrabold text-teal-700 dark:text-teal-300">
                      {formatRupiahShort(l.price_idr, l.price_period)}
                    </span>
                  </div>
                  <div className="mt-1 line-clamp-1 text-[11px] font-bold text-slate-900 dark:text-white">
                    {l.title}
                  </div>
                  <div className="mt-0.5 flex items-center gap-1.5 text-[10px] text-slate-500 dark:text-slate-400">
                    <MapPin className="h-3 w-3 shrink-0 text-teal-600" aria-hidden="true" />
                    <span className="truncate">{l.kabupaten_kota}</span>
                    <span>· LT {l.land_area_m2} m²</span>
                    {l.distance_km != null && <span>· {l.distance_km} km</span>}
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
