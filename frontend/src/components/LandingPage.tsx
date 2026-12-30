import { useCallback, useEffect, useRef, useState } from "react";
import {
  ArrowRight,
  Briefcase,
  Check,
  ChevronDown,
  ChevronUp,
  GraduationCap,
  Home,
  Info,
  Loader2,
  MapPin,
  Moon,
  Search,
  ShieldCheck,
  Sun,
  X,
} from "lucide-react";
import {
  ANCHOR_BADGE_BG,
  BRAND,
  formatFloodBadge,
  formatIdNumber,
  isSameAnchor,
  MAX_ANCHORS,
  PROFILE_UI,
} from "../config/brand";
import { fetchAnchors, fetchHealth, fetchHexgrid, searchLocations } from "../lib/api";
import { NaturalSearchBar } from "./NaturalSearchBar";
import type {
  AnchorPoint,
  AnchorPreset,
  HealthResponse,
  HexCellSummary,
  ProfileType,
  SearchResultItem,
} from "../types/terassolo";

interface Props {
  theme: "light" | "dark";
  onToggleTheme: () => void;
  onOpenWorkspace: (opts?: {
    profile?: ProfileType;
    h3Id?: string;
    anchors?: AnchorPoint[];
  }) => void;
  onOpenMethodology: () => void;
}

const PROFILE_ICONS: Record<ProfileType, typeof Home> = {
  keluarga_muda: Home,
  pekerja_muda: Briefcase,
  perantau_awal: GraduationCap,
};

const FAQ_ITEMS: { q: string; a: string }[] = [
  {
    q: "Bagaimana jika saya belum hafal nama kecamatan atau wilayah di Solo?",
    a: "Cukup pilih profilmu lalu pasang satu sampai empat titik tujuan harian, misalnya tempat kerja kamu, tempat kerja pasangan, kampus UNS, Stasiun Balapan, atau Bandara Adi Soemarmo. Peta langsung menyusun zona terbaik di antara titik itu.",
  },
  {
    q: "Apakah cakupannya hanya di dalam Kota Surakarta?",
    a: "Banyak pekerja di Solo justru memilih tinggal di wilayah penyangga karena suasananya lebih tenang dan lahannya lebih lega. Cakupan kami meliputi Kota Surakarta bersama Solo Baru, Colomadu, Kartasura hingga Tugu Kartasura, UMS Pabelan, Baki, Palur, serta Ngemplak.",
  },
  {
    q: "Dari mana informasi banjir, fasilitas harian, dan kondisi lingkungan berasal?",
    a: "Data peta berasal dari rekaman terbuka bangunan, jaringan jalan, jalur sungai utama, fasilitas umum, dan pemetaan kelurahan rawan banjir dari BPBD Surakarta. Rincian tiap sumber data dapat dibuka lewat menu Sumber Data & Cara Kerja di bagian bawah halaman.",
  },
  {
    q: "Apa arti label Karakter Kawasan pada tiap zona?",
    a: "Setiap zona dikelompokkan berdasarkan kepadatan rumah, aktivitas malam, kelengkapan fasilitas harian, serta lebar akses jalan. Hasilnya terbagi ke dalam lima karakter lingkungan agar kamu mudah membayangkan suasananya sebelum datang.",
  },
  {
    q: "Apakah TerasSolo menggantikan survei fisik langsung?",
    a: "TerasSolo bekerja sebagai saringan awal supaya kamu tidak membuang waktu mendatangi lingkungan yang kurang cocok. Setiap zona juga dilengkapi daftar cek wajib saat survei, termasuk lebar jalan masuk, sumber air bersih, dan tanda bekas genangan.",
  },
];

export function LandingPage({
  theme,
  onToggleTheme,
  onOpenWorkspace,
  onOpenMethodology,
}: Props) {
  const [heroProfile, setHeroProfile] = useState<ProfileType>("keluarga_muda");
  const [showcaseProfile, setShowcaseProfile] = useState<ProfileType>("keluarga_muda");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [presets, setPresets] = useState<AnchorPreset[]>([]);
  const [selectedAnchors, setSelectedAnchors] = useState<AnchorPoint[]>([]);

  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SearchResultItem[]>([]);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const searchWrapRef = useRef<HTMLDivElement | null>(null);

  const [heroTop, setHeroTop] = useState<HexCellSummary[]>([]);
  const [heroAll, setHeroAll] = useState<HexCellSummary[]>([]);
  const [loadingHero, setLoadingHero] = useState(true);
  const [heroError, setHeroError] = useState<string | null>(null);

  const [showcaseTop, setShowcaseTop] = useState<HexCellSummary[]>([]);
  const [showcaseAll, setShowcaseAll] = useState<HexCellSummary[]>([]);
  const [loadingShowcase, setLoadingShowcase] = useState(true);
  const [showcaseError, setShowcaseError] = useState<string | null>(null);

  const [openFaq, setOpenFaq] = useState<number | null>(0);

  useEffect(() => {
    const ctrl = new AbortController();
    fetchHealth(ctrl.signal).then(setHealth).catch(() => {});
    fetchAnchors(ctrl.signal)
      .then((list) => {
        setPresets(list);
        if (list.length > 0) {
          setSelectedAnchors([
            {
              label: list[0].label,
              sublabel: list[0].sublabel,
              lat: list[0].lat,
              lon: list[0].lon,
              h3_id: list[0].h3_id,
            },
          ]);
        }
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, []);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (searchWrapRef.current && !searchWrapRef.current.contains(e.target as Node)) {
        setDropdownOpen(false);
      }
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setDropdownOpen(false);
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
      searchLocations(query, 7, ctrl.signal).then(setSearchResults).catch(() => {});
    }, 150);
    return () => {
      ctrl.abort();
      window.clearTimeout(timer);
    };
  }, [query]);

  const addSelectedAnchor = useCallback((next: AnchorPoint) => {
    setSelectedAnchors((prev) => {
      if (prev.length >= MAX_ANCHORS || prev.some((a) => isSameAnchor(a, next))) {
        return prev;
      }
      return [...prev, next];
    });
  }, []);

  const togglePresetAnchor = useCallback((preset: AnchorPreset) => {
    const pt: AnchorPoint = {
      label: preset.label,
      sublabel: preset.sublabel,
      lat: preset.lat,
      lon: preset.lon,
      h3_id: preset.h3_id,
    };
    setSelectedAnchors((prev) => {
      const existsIdx = prev.findIndex((a) => isSameAnchor(a, pt));
      if (existsIdx >= 0) {
        return prev.filter((_, i) => i !== existsIdx);
      }
      if (prev.length >= MAX_ANCHORS) return prev;
      return [...prev, pt];
    });
  }, []);

  const loadHeroPreview = useCallback(
    (signal?: AbortSignal) => {
      setLoadingHero(true);
      setHeroError(null);
      fetchHexgrid(heroProfile, selectedAnchors, "all", "all", signal)
        .then((res) => {
          setHeroTop(res.top_recommendations);
          setHeroAll(res.cells);
        })
        .catch((err) => {
          if (!(err instanceof DOMException && err.name === "AbortError")) {
            setHeroError("Data contoh Solo Raya belum dapat dimuat.");
          }
        })
        .finally(() => {
          if (!signal?.aborted) setLoadingHero(false);
        });
    },
    [heroProfile, selectedAnchors]
  );

  const loadShowcase = useCallback(
    (signal?: AbortSignal) => {
      setLoadingShowcase(true);
      setShowcaseError(null);
      fetchHexgrid(showcaseProfile, selectedAnchors, "all", "all", signal)
        .then((res) => {
          setShowcaseTop(res.top_recommendations);
          setShowcaseAll(res.cells);
        })
        .catch((err) => {
          if (!(err instanceof DOMException && err.name === "AbortError")) {
            setShowcaseError("Daftar contoh zona belum dapat dimuat.");
          }
        })
        .finally(() => {
          if (!signal?.aborted) setLoadingShowcase(false);
        });
    },
    [showcaseProfile, selectedAnchors]
  );

  useEffect(() => {
    const ctrl = new AbortController();
    loadHeroPreview(ctrl.signal);
    return () => ctrl.abort();
  }, [loadHeroPreview]);

  useEffect(() => {
    const ctrl = new AbortController();
    loadShowcase(ctrl.signal);
    return () => ctrl.abort();
  }, [loadShowcase]);

  const pickContrast = (topList: HexCellSummary[], allList: HexCellSummary[]) => {
    const best = topList[0] ?? null;
    const risky =
      [...allList]
        .filter((c) => c.flood_risk_level === "tinggi")
        .sort((a, b) => b.flood_risk_score - a.flood_risk_score)[0] ??
      [...allList].sort((a, b) => a.fit_score - b.fit_score)[0] ??
      null;
    return { best, risky };
  };

  const heroPair = pickContrast(heroTop, heroAll);
  const showcasePair = pickContrast(showcaseTop, showcaseAll);

  const handleHeroSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onOpenWorkspace({
      profile: heroProfile,
      anchors: selectedAnchors,
      h3Id: heroPair.best?.h3_id,
    });
  };

  return (
    <div className="min-h-screen bg-[#FAFAF8] text-slate-900 dark:bg-[#0B1120] dark:text-slate-100">
      {/* Header & Navigation (Solid surface, no glassmorphism) */}
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-[#FAFAF8] dark:border-slate-800 dark:bg-[#0B1120]">
        <nav
          aria-label="Navigasi utama"
          className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6"
        >
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white shadow-xs">
              <Home className="h-4 w-4" aria-hidden="true" />
            </div>
            <span className="text-base font-extrabold tracking-tight">{BRAND.name}</span>
            <span className="rounded-full bg-teal-50 px-2.5 py-0.5 text-[11px] font-bold text-teal-700 ring-1 ring-teal-200 dark:bg-teal-500/15 dark:text-teal-300 dark:ring-teal-500/30">
              {BRAND.city}
            </span>
          </div>

          <div className="hidden items-center gap-6 text-xs font-semibold text-slate-600 md:flex dark:text-slate-300">
            <a href="#cara-kerja" className="hover:text-teal-700 dark:hover:text-teal-300">
              Cara Kerja
            </a>
            <a href="#contoh-soloraya" className="hover:text-teal-700 dark:hover:text-teal-300">
              Contoh Solo Raya
            </a>
            <a href="#pertanyaan" className="hover:text-teal-700 dark:hover:text-teal-300">
              Pertanyaan
            </a>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onToggleTheme}
              aria-label={theme === "dark" ? "Aktifkan mode terang" : "Aktifkan mode gelap"}
              className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-200"
            >
              {theme === "dark" ? (
                <Sun className="h-4 w-4" aria-hidden="true" />
              ) : (
                <Moon className="h-4 w-4" aria-hidden="true" />
              )}
            </button>
            <button
              type="button"
              onClick={() => onOpenWorkspace({ profile: heroProfile, anchors: selectedAnchors })}
              className="flex min-h-[44px] md:min-h-[38px] items-center rounded-xl bg-teal-600 px-3.5 py-2 text-xs font-bold text-white shadow-xs transition hover:bg-teal-500"
            >
              Buka Peta Solo Raya
            </button>
          </div>
        </nav>
      </header>

      <main>
        {/* Hero Split */}
        <section className="mx-auto grid max-w-6xl items-start gap-8 px-4 pb-16 pt-10 sm:px-6 lg:grid-cols-12 lg:pt-14">
          <div className="lg:col-span-7">
            <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 sm:text-4xl lg:text-[46px] lg:leading-[1.12] dark:text-white">
              {BRAND.heroHeadline}
            </h1>
            <p className="mt-3 max-w-xl text-sm leading-relaxed text-slate-600 sm:text-base dark:text-slate-300">
              {BRAND.heroSubtitle}
            </p>

            {/* Orientation Widget */}
            <form
              onSubmit={handleHeroSubmit}
              className="mt-6 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900"
            >
              <div className="text-xs font-bold text-slate-900 dark:text-white">
                1. Siapa kamu saat pindah ke Solo?
              </div>
              <div className="mt-2 grid gap-2 sm:grid-cols-3">
                {(["keluarga_muda", "pekerja_muda", "perantau_awal"] as ProfileType[]).map((p) => {
                  const Icon = PROFILE_ICONS[p];
                  const active = heroProfile === p;
                  return (
                    <button
                      key={p}
                      type="button"
                      onClick={() => setHeroProfile(p)}
                      className={`flex min-h-[56px] flex-col items-start rounded-xl border p-2.5 text-left transition ${
                        active
                          ? "border-teal-600 bg-teal-50/70 ring-1 ring-teal-600 dark:border-teal-400 dark:bg-teal-500/15"
                          : "border-slate-200 bg-stone-50/60 hover:border-slate-300 dark:border-slate-800 dark:bg-slate-950"
                      }`}
                    >
                      <div className="flex items-center gap-1.5 text-xs font-extrabold text-slate-900 dark:text-white">
                        <Icon className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" aria-hidden="true" />
                        <span>{PROFILE_UI[p].label}</span>
                      </div>
                      <span className="mt-1 text-[10px] leading-snug text-slate-500 dark:text-slate-400">
                        {PROFILE_UI[p].badge}
                      </span>
                    </button>
                  );
                })}
              </div>

              <label
                htmlFor="hero-anchor-input"
                className="mt-4 block text-xs font-bold text-slate-900 dark:text-white"
              >
                2. Di mana titik tujuan harianmu? (bisa pilih sampai {MAX_ANCHORS} titik)
              </label>

              {selectedAnchors.length > 0 && (
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {selectedAnchors.map((anc, idx) => (
                    <span
                      key={`${anc.label}-${anc.lat}-${anc.lon}`}
                      className="inline-flex min-h-[32px] items-center gap-1.5 rounded-full border border-teal-200 bg-teal-50/70 pl-1.5 pr-2 py-0.5 text-[11px] font-semibold text-teal-900 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-200"
                    >
                      <span
                        className={`flex h-4 w-4 shrink-0 items-center justify-center rounded-full text-[9px] font-extrabold text-white ${
                          ANCHOR_BADGE_BG[idx % ANCHOR_BADGE_BG.length]
                        }`}
                      >
                        {idx + 1}
                      </span>
                      <span className="max-w-[190px] truncate">{anc.label}</span>
                      <button
                        type="button"
                        onClick={() =>
                          setSelectedAnchors((prev) => prev.filter((_, i) => i !== idx))
                        }
                        aria-label={`Hapus titik tujuan ${anc.label}`}
                        className="rounded-full p-0.5 text-teal-700 hover:bg-teal-200/70 dark:text-teal-200 dark:hover:bg-teal-500/30"
                      >
                        <X className="h-3 w-3" aria-hidden="true" />
                      </button>
                    </span>
                  ))}
                </div>
              )}

              <div ref={searchWrapRef} className="relative mt-2">
                <Search
                  className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
                  aria-hidden="true"
                />
                <input
                  id="hero-anchor-input"
                  type="text"
                  value={query}
                  onFocus={() => setDropdownOpen(true)}
                  onChange={(e) => {
                    setQuery(e.target.value);
                    setDropdownOpen(true);
                  }}
                  placeholder={
                    selectedAnchors.length >= MAX_ANCHORS
                      ? `Sudah ${MAX_ANCHORS} titik tujuan (hapus salah satu untuk ganti)`
                      : selectedAnchors.length > 0
                      ? `Tambah titik tujuan lagi (${selectedAnchors.length}/${MAX_ANCHORS})...`
                      : "Cari UNS, UMS, Solo Balapan, Solo Baru, Kartasura..."
                  }
                  className="min-h-[44px] w-full rounded-xl border border-slate-200 bg-stone-50 pl-9 pr-3 text-xs text-slate-900 placeholder:text-slate-500 focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white dark:placeholder:text-slate-400"
                />
                {dropdownOpen && searchResults.length > 0 && (
                  <div className="absolute left-0 right-0 z-30 mt-1 max-h-56 overflow-y-auto rounded-xl border border-slate-200 bg-white p-1.5 shadow-xl dark:border-slate-700 dark:bg-slate-900">
                    {searchResults.map((item) => {
                      const full = selectedAnchors.length >= MAX_ANCHORS;
                      return (
                        <button
                          key={`${item.kind}-${item.h3_id}-${item.label}`}
                          type="button"
                          disabled={full}
                          onClick={() => {
                            addSelectedAnchor({
                              label: item.label,
                              sublabel: item.sublabel,
                              lat: item.lat,
                              lon: item.lon,
                              h3_id: item.h3_id,
                            });
                            setQuery("");
                            setDropdownOpen(false);
                          }}
                          className="flex min-h-[44px] w-full items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-xs hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-50 dark:hover:bg-slate-800"
                        >
                          <div className="min-w-0">
                            <div className="truncate font-semibold text-slate-900 dark:text-white">
                              {item.label}
                            </div>
                            <div className="truncate text-[10px] text-slate-500 dark:text-slate-400">
                              {item.sublabel}
                            </div>
                          </div>
                          <span className="shrink-0 text-[10px] font-bold text-teal-700 dark:text-teal-300">
                            {full ? "Maks. 4" : "+ Tambah"}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>

              {presets.length > 0 && (
                <div className="mt-2.5">
                  <div className="flex flex-wrap gap-1.5">
                    {presets.slice(0, 6).map((p) => {
                      const activeIdx = selectedAnchors.findIndex((a) =>
                        isSameAnchor(a, { label: p.label, lat: p.lat, lon: p.lon })
                      );
                      const active = activeIdx >= 0;
                      const full = !active && selectedAnchors.length >= MAX_ANCHORS;
                      return (
                        <button
                          key={p.id}
                          type="button"
                          disabled={full}
                          onClick={() => togglePresetAnchor(p)}
                          className={`min-h-[34px] rounded-full px-3 py-1 text-[11px] font-semibold transition disabled:opacity-45 ${
                            active
                              ? "bg-teal-600 text-white"
                              : "bg-stone-100 text-slate-700 hover:bg-stone-200 dark:bg-slate-800 dark:text-slate-300"
                          }`}
                        >
                          {active ? `${activeIdx + 1}. ` : "+ "}
                          {p.label.split("(")[0].trim()}
                        </button>
                      );
                    })}
                  </div>
                  <p className="mt-1.5 text-[11px] text-slate-500 dark:text-slate-400">
                    Pilih lebih dari satu titik jika kamu dan pasangan beraktivitas di lokasi berbeda.
                  </p>
                </div>
              )}

              <button
                type="submit"
                className="mt-4 flex min-h-[46px] w-full items-center justify-center gap-2 rounded-xl bg-teal-600 px-4 py-2.5 text-sm font-bold text-white shadow-xs transition hover:bg-teal-500"
              >
                <span>Temukan Zona Cocok di Peta</span>
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </button>
            </form>

            <p className="mt-3 text-[11px] font-medium text-slate-500 dark:text-slate-400">
              {health
                ? `Gratis tanpa akun · ${health.total_cells.toLocaleString("id-ID")} zona Solo Raya (${health.kota_cells} Kota Surakarta dan ${health.penyangga_cells.toLocaleString("id-ID")} penyangga) · ${health.total_pois.toLocaleString("id-ID")} titik fasilitas`
                : "Gratis tanpa akun · Mencakup Kota Surakarta, Solo Baru, Colomadu, Kartasura, Palur, serta Ngemplak"}
            </p>

            <div className="mt-5">
              <div className="mb-1.5 text-xs font-bold text-slate-900 dark:text-white">
                Atau langsung ketik kebutuhan hunian dengan bahasa alami
              </div>
              <NaturalSearchBar
                profile={heroProfile}
                onSelectListing={(listing) =>
                  onOpenWorkspace({
                    profile: heroProfile,
                    anchors: selectedAnchors,
                    h3Id: listing.h3_id,
                  })
                }
              />
            </div>
          </div>

          {/* Hero Right Card: Live Solo Raya Contrast */}
          <div className="lg:col-span-5">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-extrabold uppercase tracking-wider text-teal-700 dark:text-teal-300">
                  Simulasi Nyata Solo Raya
                </span>
                <span className="rounded-full bg-stone-100 px-2.5 py-0.5 text-[10px] font-bold text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                  {PROFILE_UI[heroProfile].label}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                {selectedAnchors.length > 1
                  ? `Titik seimbang untuk ${selectedAnchors.length} tujuan: ${selectedAnchors
                      .map((a) => a.label.split("(")[0].trim())
                      .join(" + ")}`
                  : selectedAnchors.length === 1
                  ? `Patokan tujuan: ${selectedAnchors[0].label}`
                  : "Patokan tujuan: Pusat Kota Solo"}
              </p>

              {loadingHero && !heroPair.best ? (
                <div className="flex flex-col items-center py-12 text-xs text-slate-500">
                  <Loader2 className="h-5 w-5 animate-spin text-teal-600" aria-hidden="true" />
                  <span className="mt-2">Memuat contoh zona Solo Raya...</span>
                </div>
              ) : heroError ? (
                <div className="py-10 text-center text-xs text-rose-600 dark:text-rose-400">
                  <p>{heroError}</p>
                  <button
                    type="button"
                    onClick={() => loadHeroPreview()}
                    className="mt-3 min-h-[38px] rounded-xl bg-rose-50 px-3 py-1.5 font-bold text-rose-700 hover:bg-rose-100 dark:bg-rose-500/15 dark:text-rose-300"
                  >
                    Coba Lagi
                  </button>
                </div>
              ) : heroPair.best && heroPair.risky ? (
                <div className="mt-4 space-y-3">
                  <div className="rounded-xl border border-rose-200 bg-rose-50/70 p-3.5 dark:border-rose-500/30 dark:bg-rose-500/10">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold text-rose-700 dark:text-rose-300">
                        Area Perlu Waspada
                      </span>
                      <span className="font-mono text-xs font-extrabold text-rose-700 dark:text-rose-300">
                        Skor {heroPair.risky.fit_score.toFixed(0)}/100
                      </span>
                    </div>
                    <div className="mt-1 text-sm font-extrabold text-slate-900 dark:text-white">
                      {heroPair.risky.zone_name} ({heroPair.risky.kabupaten_kota})
                    </div>
                    <div className="mt-1 text-[11px] text-slate-600 dark:text-slate-300">
                      {formatFloodBadge(heroPair.risky.flood_risk_level).label} ·{" "}
                      {selectedAnchors.length > 1 ? "Rata-rata " : ""}
                      {formatIdNumber(heroPair.risky.anchor_distance_km)} km ke tujuan
                    </div>
                  </div>

                  <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-3.5 dark:border-emerald-500/30 dark:bg-emerald-500/10">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold text-emerald-700 dark:text-emerald-300">
                        Rekomendasi #1 untuk Profilmu
                      </span>
                      <span className="font-mono text-xs font-extrabold text-emerald-700 dark:text-emerald-300">
                        Skor {heroPair.best.fit_score.toFixed(0)}/100
                      </span>
                    </div>
                    <div className="mt-1 text-sm font-extrabold text-slate-900 dark:text-white">
                      {heroPair.best.zone_name} ({heroPair.best.kabupaten_kota})
                    </div>
                    <div className="mt-1 text-[11px] text-slate-600 dark:text-slate-300">
                      {heroPair.best.archetype_label} ·{" "}
                      {selectedAnchors.length > 1 ? "Rata-rata " : ""}
                      {formatIdNumber(heroPair.best.anchor_distance_km)} km (~
                      {heroPair.best.est_commute_min.toFixed(0)} mnt) · Biaya{" "}
                      {heroPair.best.cost_tier}
                    </div>
                    <button
                      type="button"
                      onClick={() =>
                        onOpenWorkspace({
                          profile: heroProfile,
                          anchors: selectedAnchors,
                          h3Id: heroPair.best?.h3_id,
                        })
                      }
                      className="mt-3 flex min-h-[44px] md:min-h-[38px] w-full items-center justify-center gap-1.5 rounded-xl bg-emerald-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-emerald-500"
                    >
                      <MapPin className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Lihat Zona Ini di Peta</span>
                    </button>
                  </div>
                </div>
              ) : (
                <div className="py-10 text-center text-xs text-slate-500">
                  Belum ada data pembanding untuk ditampilkan.
                </div>
              )}
            </div>
          </div>
        </section>

        {/* Section 2: Editorial Contrast */}
        <section
          id="cara-kerja"
          className="border-y border-slate-200 bg-white py-14 dark:border-slate-800 dark:bg-slate-900/60"
        >
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <h2 className="text-2xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              Survei Tebak-Tebakan vs Kenali Lingkungan Dulu
            </h2>
            <p className="mt-2 max-w-2xl text-sm text-slate-600 dark:text-slate-400">
              Portal properti biasa langsung menanyakan nama kecamatan, padahal pendatang baru belum memiliki gambaran wilayah kota.
            </p>

            <div className="mt-8 grid gap-6 md:grid-cols-2">
              <div className="rounded-2xl border border-slate-200 bg-[#FAFAF8] p-6 dark:border-slate-800 dark:bg-slate-950">
                <div className="text-xs font-extrabold uppercase tracking-wider text-rose-600 dark:text-rose-400">
                  Cara Lama (Melelahkan di Awal)
                </div>
                <ul className="mt-4 space-y-3 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                  <li>
                    1. Pencarian hanya tertuju ke &quot;Kota Surakarta&quot;, sehingga area penyangga yang lebih lega di Solo Baru, Colomadu, atau Kartasura sering terlewat.
                  </li>
                  <li>
                    2. Klaim brosur &quot;bebas banjir&quot; mudah mengecoh karena pendatang belum mengenal pola luapan Bengawan Solo, Kali Pepe, maupun Kali Anyar.
                  </li>
                  <li>
                    3. Gang sempit atau jalur pagi yang tertahan perlintasan kereta api baru ketahuan setelah lelah datang survei.
                  </li>
                </ul>
              </div>

              <div className="rounded-2xl border border-teal-200 bg-teal-50/50 p-6 dark:border-teal-500/30 dark:bg-teal-950/20">
                <div className="text-xs font-extrabold uppercase tracking-wider text-teal-700 dark:text-teal-300">
                  Alur TerasSolo (Mulai dari Titik Tujuan)
                </div>
                <ul className="mt-4 space-y-3 text-xs leading-relaxed text-slate-700 dark:text-slate-200">
                  <li className="flex items-start gap-2">
                    <Check className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" aria-hidden="true" />
                    <span>
                      Masukkan lokasi kerja atau kampus tujuan beserta profil tinggalmu, lalu peta menyusun lima zona paling sesuai.
                    </span>
                  </li>
                  <li className="flex items-start gap-2">
                    <Check className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" aria-hidden="true" />
                    <span>
                      Setiap zona merangkum ketenangan lingkungan, akses jalan mobil, fasilitas dalam jarak 1 km, serta kewaspadaan banjir.
                    </span>
                  </li>
                  <li className="flex items-start gap-2">
                    <Check className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" aria-hidden="true" />
                    <span>
                      Simpan hingga tiga kandidat untuk dibandingkan berdampingan, lalu salin ringkasan beserta daftar cek survei ke WhatsApp.
                    </span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </section>

        {/* Section 3: Live Solo Raya Showcase */}
        <section id="contoh-soloraya" className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <h2 className="text-2xl font-extrabold tracking-tight text-slate-900 dark:text-white">
                Contoh Nyata Zona Solo Raya per Profil
              </h2>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
                Pilihan teratas dari peta Solo Raya yang ikut memperhitungkan kawasan penyangga.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 dark:border-slate-800 dark:bg-slate-900">
              {(["keluarga_muda", "pekerja_muda", "perantau_awal"] as ProfileType[]).map((p) => (
                <button
                  key={p}
                  type="button"
                  onClick={() => setShowcaseProfile(p)}
                  className={`min-h-[38px] rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                    showcaseProfile === p
                      ? "bg-teal-600 text-white"
                      : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                  }`}
                >
                  {PROFILE_UI[p].label}
                </button>
              ))}
            </div>
          </div>

          {loadingShowcase && showcaseTop.length === 0 ? (
            <div className="mt-8 flex items-center justify-center gap-2 py-10 text-xs text-slate-500">
              <Loader2 className="h-4 w-4 animate-spin text-teal-600" aria-hidden="true" />
              <span>Memuat contoh zona per profil...</span>
            </div>
          ) : showcaseError ? (
            <div className="mt-6 rounded-2xl border border-rose-200 bg-rose-50/70 p-6 text-center text-xs text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
              <p>{showcaseError}</p>
              <button
                type="button"
                onClick={() => loadShowcase()}
                className="mt-3 min-h-[38px] rounded-xl bg-rose-600 px-3 py-1.5 font-bold text-white hover:bg-rose-500"
              >
                Coba Lagi
              </button>
            </div>
          ) : (
            <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {showcaseTop.slice(0, 3).map((rec, idx) => (
                <div
                  key={rec.h3_id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-xs dark:border-slate-800 dark:bg-slate-900"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="rounded-full bg-teal-50 px-2.5 py-0.5 text-[11px] font-bold text-teal-700 dark:bg-teal-500/15 dark:text-teal-300">
                        #{idx + 1} · {rec.kabupaten_kota}
                      </span>
                      <span className="font-mono text-sm font-extrabold text-emerald-600 dark:text-emerald-400">
                        {rec.fit_score.toFixed(0)}/100
                      </span>
                    </div>
                    <h3 className="mt-3 text-base font-extrabold text-slate-900 dark:text-white">
                      {rec.zone_name}
                    </h3>
                    <p className="mt-0.5 text-xs font-semibold text-slate-500 dark:text-slate-400">
                      {rec.archetype_label}
                    </p>
                    <div className="mt-3 space-y-1 text-xs text-slate-600 dark:text-slate-300">
                      <div>
                        Jarak tujuan: {formatIdNumber(rec.anchor_distance_km)} km (~
                        {rec.est_commute_min.toFixed(0)} mnt)
                      </div>
                      <div>Banjir: {formatFloodBadge(rec.flood_risk_level).label}</div>
                      <div>Biaya kawasan: {rec.cost_tier}</div>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() =>
                      onOpenWorkspace({
                        profile: showcaseProfile,
                        anchors: selectedAnchors,
                        h3Id: rec.h3_id,
                      })
                    }
                    className="mt-4 flex min-h-[44px] md:min-h-[38px] w-full items-center justify-center rounded-xl border border-teal-200 bg-teal-50 text-xs font-bold text-teal-700 hover:bg-teal-100 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
                  >
                    Inspeksi Zona Ini
                  </button>
                </div>
              ))}
            </div>
          )}

          {showcasePair.risky && (
            <p className="mt-4 text-xs text-slate-500 dark:text-slate-400">
              Catatan pembanding: area seperti {showcasePair.risky.zone_name} ({showcasePair.risky.kabupaten_kota}) mendapat skor lebih rendah ({showcasePair.risky.fit_score.toFixed(0)}/100) karena statusnya {formatFloodBadge(showcasePair.risky.flood_risk_level).label.toLowerCase()}.
            </p>
          )}
        </section>

        {/* Section 4: FAQ */}
        <section
          id="pertanyaan"
          className="border-t border-slate-200 bg-white py-14 dark:border-slate-800 dark:bg-slate-900/60"
        >
          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <h2 className="text-2xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              Pertanyaan Umum Pendatang Solo Raya
            </h2>
            <div className="mt-6 space-y-2.5">
              {FAQ_ITEMS.map((item, idx) => {
                const isOpen = openFaq === idx;
                return (
                  <div
                    key={item.q}
                    className="rounded-2xl border border-slate-200 bg-[#FAFAF8] dark:border-slate-800 dark:bg-slate-950"
                  >
                    <button
                      type="button"
                      onClick={() => setOpenFaq(isOpen ? null : idx)}
                      aria-expanded={isOpen}
                      className="flex min-h-[48px] w-full items-center justify-between gap-3 px-4 py-3.5 text-left text-xs font-bold text-slate-900 sm:text-sm dark:text-white"
                    >
                      <span>{item.q}</span>
                      {isOpen ? (
                        <ChevronUp className="h-4 w-4 shrink-0 text-slate-500" aria-hidden="true" />
                      ) : (
                        <ChevronDown className="h-4 w-4 shrink-0 text-slate-500" aria-hidden="true" />
                      )}
                    </button>
                    {isOpen && (
                      <div className="border-t border-slate-200/80 px-4 py-3 text-xs leading-relaxed text-slate-600 dark:border-slate-800 dark:text-slate-300">
                        {item.a}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-[#FAFAF8] py-6 dark:border-slate-800 dark:bg-[#0B1120]">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 text-xs text-slate-500 sm:px-6 dark:text-slate-400">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-teal-600 dark:text-teal-400" aria-hidden="true" />
            <span>
              <strong className="text-slate-800 dark:text-slate-200">{BRAND.name}</strong> · Cakupan{" "}
              {BRAND.cityFormal}
            </span>
          </div>
          <button
            type="button"
            onClick={onOpenMethodology}
            className="flex min-h-[38px] items-center gap-1.5 font-semibold text-teal-700 hover:underline dark:text-teal-300"
          >
            <Info className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Sumber Data &amp; Cara Kerja</span>
          </button>
        </div>
      </footer>
    </div>
  );
}
