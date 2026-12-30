import { useEffect, useRef, useState } from "react";
import {
  Briefcase,
  Building2,
  Compass,
  GraduationCap,
  Home,
  Info,
  LogIn,
  LogOut,
  Moon,
  Search,
  ShieldCheck,
  Sun,
  X,
} from "lucide-react";
import { ANCHOR_BADGE_BG, BRAND, MAX_ANCHORS, PROFILE_UI } from "../config/brand";
import { searchLocations } from "../lib/api";
import type {
  AnchorPoint,
  ProfileType,
  SearchResultItem,
  UserInfo,
} from "../types/terassolo";

interface Props {
  selectedProfile: ProfileType;
  onSelectProfile: (p: ProfileType) => void;
  anchors: AnchorPoint[];
  onAddAnchor: (a: AnchorPoint) => void;
  onRemoveAnchor: (idx: number) => void;
  onClearAnchors: () => void;
  onSelectSearchResult: (item: SearchResultItem) => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
  onOpenMethodology: () => void;
  onGoHome: () => void;
  cellCount: number;
  currentUser: UserInfo | null;
  onOpenAuth: () => void;
  onLogout: () => void;
  onOpenAgentDashboard: () => void;
  onOpenAdminDashboard: () => void;
}

const PROFILE_ICONS: Record<ProfileType, typeof Home> = {
  keluarga_muda: Home,
  pekerja_muda: Briefcase,
  perantau_awal: GraduationCap,
};

export function TopControlBar({
  selectedProfile,
  onSelectProfile,
  anchors,
  onAddAnchor,
  onRemoveAnchor,
  onClearAnchors,
  onSelectSearchResult,
  theme,
  onToggleTheme,
  onOpenMethodology,
  onGoHome,
  cellCount,
  currentUser,
  onOpenAuth,
  onLogout,
  onOpenAgentDashboard,
  onOpenAdminDashboard,
}: Props) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDocClick);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDocClick);
      document.removeEventListener("keydown", onKey);
    };
  }, []);

  useEffect(() => {
    const ctrl = new AbortController();
    const timer = window.setTimeout(() => {
      searchLocations(query, 8, ctrl.signal)
        .then(setResults)
        .catch(() => {
          /* ignore aborted */
        });
    }, 160);
    return () => {
      ctrl.abort();
      window.clearTimeout(timer);
    };
  }, [query]);

  const atLimit = anchors.length >= MAX_ANCHORS;

  return (
    <header className="z-20 border-b border-slate-200 bg-white px-4 py-2.5 shadow-xs dark:border-slate-800 dark:bg-slate-900">
      <div className="flex flex-wrap items-center justify-between gap-2.5">
        <button
          type="button"
          onClick={onGoHome}
          className="flex min-h-[44px] md:min-h-[38px] items-center gap-2.5 rounded-xl pr-2 text-left transition hover:opacity-90"
          title="Kembali ke beranda TerasSolo"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white shadow-xs">
            <Home className="h-4 w-4" aria-hidden="true" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-base font-extrabold tracking-tight text-slate-900 dark:text-white">
                {BRAND.name}
              </span>
              <span className="rounded-full bg-teal-50 px-2 py-0.5 text-[11px] font-semibold text-teal-700 ring-1 ring-teal-200 dark:bg-teal-500/15 dark:text-teal-300 dark:ring-teal-500/30">
                {BRAND.city}
              </span>
            </div>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              {BRAND.tagline} · {cellCount.toLocaleString("id-ID")} zona
            </p>
          </div>
        </button>

        {/* Search & Profile Controls */}
        <div className="flex w-full flex-wrap items-center gap-2 lg:w-auto lg:flex-nowrap">
          <div ref={wrapRef} className="relative min-w-[220px] flex-1 sm:w-72 lg:w-80">
            <label htmlFor="workspace-anchor-search" className="sr-only">
              Tambah titik tujuan atau cari kawasan Solo Raya
            </label>
            <Search
              className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400"
              aria-hidden="true"
            />
            <input
              id="workspace-anchor-search"
              type="text"
              value={query}
              onFocus={() => setOpen(true)}
              onChange={(e) => {
                setQuery(e.target.value);
                setOpen(true);
              }}
              placeholder={
                atLimit
                  ? `Sudah ${MAX_ANCHORS} titik tujuan (hapus salah satu untuk ganti)`
                  : anchors.length > 0
                  ? `Tambah titik tujuan lagi (${anchors.length}/${MAX_ANCHORS})...`
                  : "Set titik tujuan (UNS, UMS, kantor, stasiun)..."
              }
              className="min-h-[44px] md:min-h-[40px] w-full rounded-xl border border-slate-200 bg-stone-50/80 pl-8 pr-9 text-xs text-slate-900 placeholder:text-slate-500 focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100 dark:placeholder:text-slate-400 dark:focus:border-teal-400"
            />
            {query && (
              <button
                type="button"
                onClick={() => {
                  setQuery("");
                  setOpen(true);
                }}
                aria-label="Hapus ketikan"
                className="absolute right-1.5 top-1/2 -translate-y-1/2 rounded-lg p-1.5 text-slate-400 hover:bg-slate-200/70 dark:hover:bg-slate-800"
              >
                <X className="h-3.5 w-3.5" aria-hidden="true" />
              </button>
            )}

            {open && results.length > 0 && (
              <div className="absolute left-0 right-0 z-40 mt-1 max-h-72 overflow-y-auto rounded-xl border border-slate-200 bg-white p-1.5 shadow-xl dark:border-slate-700 dark:bg-slate-900">
                <div className="px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  {atLimit
                    ? "Maksimal 4 titik tujuan (hapus salah satu dulu)"
                    : "Tambah ke daftar titik tujuan"}
                </div>
                {results.map((item) => (
                  <button
                    key={`${item.kind}-${item.h3_id}-${item.label}`}
                    type="button"
                    disabled={atLimit}
                    onClick={() => {
                      if (atLimit) return;
                      setQuery("");
                      setOpen(false);
                      onAddAnchor({
                        label: item.label,
                        sublabel: item.sublabel,
                        lat: item.lat,
                        lon: item.lon,
                        h3_id: item.h3_id,
                      });
                      onSelectSearchResult(item);
                    }}
                    className="flex min-h-[44px] w-full items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-xs transition hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-50 dark:hover:bg-slate-800"
                  >
                    <div className="min-w-0">
                      <div className="truncate font-semibold text-slate-900 dark:text-white">
                        {item.label}
                      </div>
                      <div className="truncate text-[10px] text-slate-500 dark:text-slate-400">
                        {item.sublabel}
                      </div>
                    </div>
                    <span className="shrink-0 rounded-md bg-teal-50 px-2 py-0.5 text-[10px] font-bold text-teal-700 dark:bg-teal-500/15 dark:text-teal-300">
                      {atLimit ? "Penuh" : "+ Tujuan"}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* 3 Profile Switcher */}
          <div
            className="flex items-center gap-1 rounded-xl border border-slate-200 bg-stone-50 p-1 dark:border-slate-800 dark:bg-slate-950"
            role="group"
            aria-label="Pilih profil pendatang"
          >
            {(["keluarga_muda", "pekerja_muda", "perantau_awal"] as ProfileType[]).map((p) => {
              const Icon = PROFILE_ICONS[p];
              const active = selectedProfile === p;
              return (
                <button
                  key={p}
                  type="button"
                  onClick={() => onSelectProfile(p)}
                  aria-label={PROFILE_UI[p].label}
                  className={`flex min-h-[40px] md:min-h-[34px] items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                    active
                      ? "bg-teal-600 text-white shadow-xs"
                      : "text-slate-600 hover:bg-white hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-white"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" aria-hidden="true" />
                  <span className="hidden sm:inline">{PROFILE_UI[p].label}</span>
                </button>
              );
            })}
          </div>

          <button
            type="button"
            onClick={onOpenMethodology}
            className="flex min-h-[44px] md:min-h-[38px] items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
            title="Sumber Data dan Cara Kerja"
            aria-label="Sumber Data dan Cara Kerja"
          >
            <Info className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" aria-hidden="true" />
            <span className="hidden xl:inline">Data &amp; Cara Kerja</span>
          </button>

          {currentUser ? (
            <div className="flex items-center gap-1.5">
              {(currentUser.role === "agent" || currentUser.role === "admin") && (
                <button
                  type="button"
                  onClick={onOpenAgentDashboard}
                  className="flex min-h-[40px] md:min-h-[38px] items-center gap-1 rounded-xl border border-amber-200 bg-amber-50 px-2.5 text-xs font-bold text-amber-800 hover:bg-amber-100 dark:border-amber-500/30 dark:bg-amber-500/15 dark:text-amber-200"
                >
                  <Building2 className="h-3.5 w-3.5" aria-hidden="true" />
                  <span className="hidden sm:inline">Agen</span>
                </button>
              )}
              {currentUser.role === "admin" && (
                <button
                  type="button"
                  onClick={onOpenAdminDashboard}
                  className="flex min-h-[40px] md:min-h-[38px] items-center gap-1 rounded-xl border border-teal-200 bg-teal-50 px-2.5 text-xs font-bold text-teal-700 hover:bg-teal-100 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
                >
                  <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
                  <span className="hidden sm:inline">Admin</span>
                </button>
              )}
              <button
                type="button"
                onClick={onLogout}
                title={`Keluar (${currentUser.email})`}
                aria-label="Keluar akun"
                className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 hover:bg-rose-50 hover:text-rose-600 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
              >
                <LogOut className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>
          ) : (
            <button
              type="button"
              onClick={onOpenAuth}
              className="flex min-h-[40px] md:min-h-[38px] items-center gap-1.5 rounded-xl border border-teal-200 bg-teal-50 px-2.5 text-xs font-bold text-teal-700 hover:bg-teal-100 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
            >
              <LogIn className="h-3.5 w-3.5" aria-hidden="true" />
              <span className="hidden sm:inline">Masuk</span>
            </button>
          )}

          <button
            type="button"
            onClick={onToggleTheme}
            aria-label={theme === "dark" ? "Aktifkan mode terang" : "Aktifkan mode gelap"}
            className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            {theme === "dark" ? (
              <Sun className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Moon className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {/* Active Multi-Anchor Chips Strip */}
      {anchors.length > 0 && (
        <div className="mt-2 flex flex-wrap items-center gap-1.5 border-t border-slate-100 pt-2 dark:border-slate-800/80">
          <span className="flex items-center gap-1 text-[11px] font-semibold text-slate-500 dark:text-slate-400">
            <Compass className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" aria-hidden="true" />
            <span>
              {anchors.length > 1
                ? `Titik Tujuan Seimbang (${anchors.length}/${MAX_ANCHORS}):`
                : "Titik Tujuan:"}
            </span>
          </span>
          {anchors.map((anc, idx) => (
            <span
              key={`${anc.label}-${anc.lat}-${anc.lon}`}
              className="inline-flex min-h-[30px] items-center gap-1.5 rounded-full border border-slate-200 bg-stone-50 pl-1.5 pr-1.5 py-0.5 text-[11px] font-semibold text-slate-800 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-200"
            >
              <span
                className={`flex h-4 w-4 shrink-0 items-center justify-center rounded-full text-[9px] font-extrabold text-white ${
                  ANCHOR_BADGE_BG[idx % ANCHOR_BADGE_BG.length]
                }`}
              >
                {idx + 1}
              </span>
              <span className="max-w-[170px] truncate">{anc.label}</span>
              <button
                type="button"
                onClick={() => onRemoveAnchor(idx)}
                aria-label={`Hapus titik tujuan ${anc.label}`}
                className="rounded-full p-0.5 text-slate-400 hover:bg-slate-200 hover:text-slate-700 dark:hover:bg-slate-800 dark:hover:text-white"
              >
                <X className="h-3 w-3" aria-hidden="true" />
              </button>
            </span>
          ))}
          {anchors.length >= 2 && (
            <button
              type="button"
              onClick={onClearAnchors}
              className="ml-1 rounded-lg px-2 py-1 text-[10px] font-bold text-slate-500 hover:bg-slate-100 hover:text-rose-600 dark:text-slate-400 dark:hover:bg-slate-800"
            >
              Hapus semua
            </button>
          )}
        </div>
      )}
    </header>
  );
}
