import { useEffect, useRef, useState } from "react";
import {
  ArrowRight,
  Briefcase,
  Check,
  ChevronDown,
  ChevronUp,
  Compass,
  GraduationCap,
  Home,
  Info,
  MapPin,
  Moon,
  Search,
  ShieldCheck,
  Sun,
} from "lucide-react";
import { BRAND, formatFloodBadge, PROFILE_UI } from "../config/brand";
import { fetchAnchors, fetchHealth, fetchHexgrid, searchLocations } from "../lib/api";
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
    anchor?: AnchorPoint | null;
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
    q: "Bagaimana jika saya belum tahu nama kecamatan atau daerah di Solo?",
    a: "Justru itu fokus TerasSolo. Kamu cukup memilih profil kebutuhanmu lalu mengetik atau memilih satu titik tujuan pasti, seperti kantor baru, kampus UNS/UMS, Stasiun Balapan, atau Bandara Adi Soemarmo. Sistem langsung memetakan zona terbaik di sekitarnya.",
  },
  {
    q: "Apakah cakupannya hanya di dalam Kota Surakarta?",
    a: "Tidak. Banyak pekerja di Solo justru tinggal di wilayah penyangga karena lebih tenang dan terjangkau. TerasSolo mencakup Kota Surakarta sekaligus kantong hunian Solo Raya seperti Solo Baru (Grogol), Colomadu, Kartasura hingga Tugu Kartasura, UMS Pabelan, Baki, Jaten/Palur, dan Ngemplak.",
  },
  {
    q: "Dari mana data banjir, fasilitas, dan karakter kawasan berasal?",
    a: "Data menggabungkan Overture Maps (rilis November 2026), Foursquare Open Source Places, OpenStreetMap Overpass (termasuk koridor sungai utama seperti Bengawan Solo, Kali Pepe, dan Kali Anyar), WorldPop 2025, VIIRS Nighttime Lights 2025, serta peta kelurahan rawan BPBD dan RDTR/BST Pemkot Surakarta.",
  },
  {
    q: "Apa arti Karakter Kawasan di tiap zona?",
    a: "Semua area Solo Raya dikelompokkan memakai clustering statistik (K-Means) berdasarkan kepadatan rumah, aktivitas malam, fasilitas, dan lebar akses jalan menjadi 5 tipe lingkungan seperti Suburban Nyaman & Lega atau Koridor Kampus & Perantau.",
  },
  {
    q: "Apakah TerasSolo menggantikan survei fisik langsung?",
    a: "Tidak, TerasSolo berfungsi sebagai saringan awal agar kamu tidak membuang waktu survei ke area yang salah. Untuk setiap zona, kami menyertakan Checklist Wajib Saat Survei (misal cek jalan 2 mobil, sumber air PDAM/sumur, dan riwayat genangan) yang bisa disalin ke WhatsApp.",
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
  const [selectedAnchor, setSelectedAnchor] = useState<AnchorPoint | null>(null);

  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SearchResultItem[]>([]);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const searchWrapRef = useRef<HTMLDivElement | null>(null);

  const [heroTop, setHeroTop] = useState<HexCellSummary[]>([]);
  const [heroAll, setHeroAll] = useState<HexCellSummary[]>([]);
  const [showcaseTop, setShowcaseTop] = useState<HexCellSummary[]>([]);
  const [showcaseAll, setShowcaseAll] = useState<HexCellSummary[]>([]);
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  useEffect(() => {
    const ctrl = new AbortController();
    fetchHealth(ctrl.signal).then(setHealth).catch(() => {});
    fetchAnchors(ctrl.signal)
      .then((list) => {
        setPresets(list);
        if (list.length > 0) {
          setSelectedAnchor({
            label: list[0].label,
            sublabel: list[0].sublabel,
            lat: list[0].lat,
            lon: list[0].lon,
            h3_id: list[0].h3_id,
          });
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

  useEffect(() => {
    const ctrl = new AbortController();
    fetchHexgrid(heroProfile, selectedAnchor, "all", "all", ctrl.signal)
      .then((res) => {
        setHeroTop(res.top_recommendations);
        setHeroAll(res.cells);
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, [heroProfile, selectedAnchor]);

  useEffect(() => {
    const ctrl = new AbortController();
    fetchHexgrid(showcaseProfile, selectedAnchor, "all", "all", ctrl.signal)
      .then((res) => {
        setShowcaseTop(res.top_recommendations);
        setShowcaseAll(res.cells);
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, [showcaseProfile, selectedAnchor]);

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
      anchor: selectedAnchor,
      h3Id: heroPair.best?.h3_id,
    });
  };

  return (
    <div className="min-h-screen bg-[#FAFAF8] text-slate-900 dark:bg-[#0B1120] dark:text-slate-100">
      {/* Navbar */}
      <nav className="sticky top-0 z-30 border-b border-slate-200/80 bg-[#FAFAF8]/95 backdrop-blur-md dark:border-slate-800/90 dark:bg-[#0B1120]/95">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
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
              aria-label="Ganti tema tampilan"
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-200"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <button
              type="button"
              onClick={() => onOpenWorkspace({ profile: heroProfile, anchor: selectedAnchor })}
              className="flex min-h-[38px] items-center gap-1.5 rounded-xl bg-teal-600 px-3.5 py-2 text-xs font-bold text-white shadow-xs hover:bg-teal-500 transition"
            >
              <span>Buka Peta Solo Raya</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Split */}
      <section className="mx-auto grid max-w-6xl items-start gap-8 px-4 pb-16 pt-10 sm:px-6 lg:grid-cols-12 lg:pt-14">
        <div className="lg:col-span-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50/80 px-3 py-1 text-[11px] font-bold text-teal-800 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300">
            <Compass className="h-3.5 w-3.5" />
            <span>Khusus pendatang 0-knowledge di Surakarta &amp; penyangga</span>
          </div>

          <h1 className="mt-4 text-3xl font-extrabold tracking-tight text-slate-900 sm:text-4xl lg:text-[46px] lg:leading-[1.12] dark:text-white">
            {BRAND.heroHeadline}
          </h1>
          <p className="mt-3 max-w-xl text-sm leading-relaxed text-slate-600 sm:text-base dark:text-slate-300">
            {BRAND.heroSubtitle}
          </p>

          {/* Anchor-First Widget */}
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
                    className={`flex flex-col items-start rounded-xl border p-2.5 text-left transition ${
                      active
                        ? "border-teal-600 bg-teal-50/70 ring-1 ring-teal-600 dark:border-teal-400 dark:bg-teal-500/15"
                        : "border-slate-200 bg-stone-50/60 hover:border-slate-300 dark:border-slate-800 dark:bg-slate-950"
                    }`}
                  >
                    <div className="flex items-center gap-1.5 text-xs font-extrabold text-slate-900 dark:text-white">
                      <Icon className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
                      <span>{PROFILE_UI[p].label}</span>
                    </div>
                    <span className="mt-1 text-[10px] leading-snug text-slate-500 dark:text-slate-400">
                      {PROFILE_UI[p].badge}
                    </span>
                  </button>
                );
              })}
            </div>

            <div className="mt-4 text-xs font-bold text-slate-900 dark:text-white">
              2. Di mana titik tujuan utamamu (kantor, kampus, atau stasiun)?
            </div>
            <div ref={searchWrapRef} className="relative mt-2">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={query}
                onFocus={() => setDropdownOpen(true)}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setDropdownOpen(true);
                }}
                placeholder={
                  selectedAnchor
                    ? `Dipilih: ${selectedAnchor.label} (ketik untuk ubah...)`
                    : "Cari UNS, UMS, Solo Balapan, Solo Baru, Kartasura..."
                }
                className="min-h-[44px] w-full rounded-xl border border-slate-200 bg-stone-50 pl-9 pr-3 text-xs text-slate-900 placeholder:text-slate-500 focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white"
              />
              {dropdownOpen && searchResults.length > 0 && (
                <div className="absolute left-0 right-0 z-30 mt-1 max-h-56 overflow-y-auto rounded-xl border border-slate-200 bg-white p-1.5 shadow-xl dark:border-slate-700 dark:bg-slate-900">
                  {searchResults.map((item) => (
                    <button
                      key={`${item.kind}-${item.h3_id}-${item.label}`}
                      type="button"
                      onClick={() => {
                        setSelectedAnchor({
                          label: item.label,
                          sublabel: item.sublabel,
                          lat: item.lat,
                          lon: item.lon,
                          h3_id: item.h3_id,
                        });
                        setQuery("");
                        setDropdownOpen(false);
                      }}
                      className="flex w-full items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-xs hover:bg-teal-50 dark:hover:bg-slate-800"
                    >
                      <div className="min-w-0">
                        <div className="truncate font-semibold text-slate-900 dark:text-white">
                          {item.label}
                        </div>
                        <div className="truncate text-[10px] text-slate-500">{item.sublabel}</div>
                      </div>
                      <span className="shrink-0 text-[10px] font-bold text-teal-700 dark:text-teal-300">
                        Pilih
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>

            {presets.length > 0 && (
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                {presets.slice(0, 6).map((p) => {
                  const active = selectedAnchor?.label === p.label;
                  return (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() =>
                        setSelectedAnchor({
                          label: p.label,
                          sublabel: p.sublabel,
                          lat: p.lat,
                          lon: p.lon,
                          h3_id: p.h3_id,
                        })
                      }
                      className={`rounded-full px-2.5 py-1 text-[11px] font-semibold transition ${
                        active
                          ? "bg-teal-600 text-white"
                          : "bg-stone-100 text-slate-700 hover:bg-stone-200 dark:bg-slate-800 dark:text-slate-300"
                      }`}
                    >
                      {p.label.split("(")[0].trim()}
                    </button>
                  );
                })}
              </div>
            )}

            <button
              type="submit"
              className="mt-4 flex min-h-[46px] w-full items-center justify-center gap-2 rounded-xl bg-teal-600 px-4 py-2.5 text-sm font-bold text-white shadow-xs transition hover:bg-teal-500"
            >
              <span>Temukan Zona Cocok di Peta</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          <p className="mt-3 text-[11px] font-medium text-slate-500 dark:text-slate-400">
            {health
              ? `Gratis tanpa akun · ${health.total_cells.toLocaleString("id-ID")} area Solo Raya (${health.kota_cells} Kota Surakarta + ${health.penyangga_cells} penyangga) · ${health.total_pois.toLocaleString("id-ID")} fasilitas`
              : "Gratis tanpa akun · Cakupan Kota Surakarta, Solo Baru, Colomadu, Kartasura, Palur, Ngemplak"}
          </p>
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
              {selectedAnchor
                ? `Patokan tujuan: ${selectedAnchor.label}`
                : "Patokan tujuan: Pusat Kota Solo"}
            </p>

            {heroPair.best && heroPair.risky ? (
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
                    {heroPair.risky.anchor_distance_km.toFixed(1)} km ke tujuan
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
                    {heroPair.best.archetype_label} · {heroPair.best.anchor_distance_km.toFixed(1)} km (~
                    {heroPair.best.est_commute_min.toFixed(0)} mnt) · Biaya {heroPair.best.cost_tier}
                  </div>
                  <button
                    type="button"
                    onClick={() =>
                      onOpenWorkspace({
                        profile: heroProfile,
                        anchor: selectedAnchor,
                        h3Id: heroPair.best?.h3_id,
                      })
                    }
                    className="mt-3 flex min-h-[38px] w-full items-center justify-center gap-1.5 rounded-xl bg-emerald-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-emerald-500"
                  >
                    <MapPin className="h-3.5 w-3.5" />
                    <span>Lihat Zona Ini di Peta</span>
                  </button>
                </div>
              </div>
            ) : (
              <div className="py-12 text-center text-xs text-slate-400">
                Memuat contoh zona Solo Raya...
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Section 2: Editorial Contrast */}
      <section id="cara-kerja" className="border-y border-slate-200 bg-white py-14 dark:border-slate-800 dark:bg-slate-900/60">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <h2 className="text-2xl font-extrabold tracking-tight text-slate-900 dark:text-white">
            Survei Tebak-Tebakan vs Kenali Lingkungan Dulu
          </h2>
          <p className="mt-2 max-w-2xl text-sm text-slate-600 dark:text-slate-400">
            Portal properti biasa bertanya nama kecamatan, padahal pendatang baru belum punya peta mental kota.
          </p>

          <div className="mt-8 grid gap-6 md:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-[#FAFAF8] p-6 dark:border-slate-800 dark:bg-slate-950">
              <div className="text-xs font-extrabold uppercase tracking-wider text-rose-600 dark:text-rose-400">
                Cara Lama (Beban Kognitif Tinggi)
              </div>
              <ul className="mt-4 space-y-3 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                <li>1. Terjebak mengetik hanya &quot;Kota Surakarta&quot;, melewatkan Solo Baru, Colomadu, atau Kartasura yang lebih lega.</li>
                <li>2. Percaya klaim brosur &quot;bebas banjir &amp; strategis&quot; tanpa tahu pola luapan Bengawan Solo, Kali Pepe, atau Kali Anyar.</li>
                <li>3. Baru sadar akses jalan sempit tidak masuk mobil atau rute pagi macet di perlintasan KA setelah capek survei.</li>
              </ul>
            </div>

            <div className="rounded-2xl border border-teal-200 bg-teal-50/50 p-6 dark:border-teal-500/30 dark:bg-teal-950/20">
              <div className="text-xs font-extrabold uppercase tracking-wider text-teal-700 dark:text-teal-300">
                Alur TerasSolo (Berbasis Titik Tujuan)
              </div>
              <ul className="mt-4 space-y-3 text-xs leading-relaxed text-slate-700 dark:text-slate-200">
                <li className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <span>Cukup masukkan lokasi kerja/kampus tujuan dan profil tinggalmu, langsung muncul Top 5 zona paling pas.</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <span>Setiap heksagon merangkum ketenangan, akses mobil, fasilitas harian 1 km, risiko banjir, dan tipologi kawasan.</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <span>Bandingkan 2 sampai 3 kandidat lalu salin ringkasan plus checklist survei lapangan langsung ke WhatsApp.</span>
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
              Data langsung dari peta Solo Raya termasuk kawasan penyangga sekitar.
            </p>
          </div>
          <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 dark:border-slate-800 dark:bg-slate-900">
            {(["keluarga_muda", "pekerja_muda", "perantau_awal"] as ProfileType[]).map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => setShowcaseProfile(p)}
                className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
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
                  <div>Jarak tujuan: {rec.anchor_distance_km.toFixed(1)} km (~{rec.est_commute_min.toFixed(0)} mnt)</div>
                  <div>Banjir: {formatFloodBadge(rec.flood_risk_level).label}</div>
                  <div>Biaya kawasan: {rec.cost_tier}</div>
                </div>
              </div>
              <button
                type="button"
                onClick={() =>
                  onOpenWorkspace({
                    profile: showcaseProfile,
                    anchor: selectedAnchor,
                    h3Id: rec.h3_id,
                  })
                }
                className="mt-4 flex min-h-[38px] w-full items-center justify-center gap-1.5 rounded-xl border border-teal-200 bg-teal-50 text-xs font-bold text-teal-700 hover:bg-teal-100 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
              >
                <span>Inspeksi Zona Ini</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>
          ))}
        </div>

        {showcasePair.risky && (
          <p className="mt-4 text-xs text-slate-500 dark:text-slate-400">
            Catatan pembanding: area seperti {showcasePair.risky.zone_name} ({showcasePair.risky.kabupaten_kota}) mendapat skor lebih rendah ({showcasePair.risky.fit_score.toFixed(0)}/100) karena {formatFloodBadge(showcasePair.risky.flood_risk_level).label.toLowerCase()}.
          </p>
        )}
      </section>

      {/* Section 4: FAQ */}
      <section id="pertanyaan" className="border-t border-slate-200 bg-white py-14 dark:border-slate-800 dark:bg-slate-900/60">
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
                    className="flex w-full items-center justify-between gap-3 px-4 py-3.5 text-left text-xs font-bold text-slate-900 sm:text-sm dark:text-white"
                  >
                    <span>{item.q}</span>
                    {isOpen ? (
                      <ChevronUp className="h-4 w-4 shrink-0 text-slate-500" />
                    ) : (
                      <ChevronDown className="h-4 w-4 shrink-0 text-slate-500" />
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

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-[#FAFAF8] py-6 dark:border-slate-800 dark:bg-[#0B1120]">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 text-xs text-slate-500 sm:px-6 dark:text-slate-400">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-teal-600 dark:text-teal-400" />
            <span>
              <strong className="text-slate-800 dark:text-slate-200">{BRAND.name}</strong> ({BRAND.nameNote}) · Cakupan {BRAND.cityFormal}
            </span>
          </div>
          <button
            type="button"
            onClick={onOpenMethodology}
            className="flex items-center gap-1.5 font-semibold text-teal-700 hover:underline dark:text-teal-300"
          >
            <Info className="h-3.5 w-3.5" />
            <span>Sumber Data &amp; Metodologi Clustering</span>
          </button>
        </div>
      </footer>
    </div>
  );
}
