import type {
  AlternativeResponse,
  AnchorPoint,
  InspectResponse,
  ProfileType,
} from "../types/terassolo";

export const MAX_ANCHORS = 4;

export const ANCHOR_COLORS: [number, number, number][] = [
  [180, 76, 46],  // Terracotta Bata
  [27, 67, 50],   // Deep Pandan Forest
  [180, 83, 9],   // Warm Ochre
  [190, 18, 60],  // Brick Rose
];

export const ANCHOR_BADGE_BG = [
  "bg-[#B44C2E]",
  "bg-[#1B4332]",
  "bg-[#B45309]",
  "bg-[#BE123C]",
] as const;

export const BRAND = {
  name: "TerasSolo",
  nameNote: "Solo Raya",
  city: "Solo Raya",
  cityFormal: "Kota Surakarta & Sekitarnya",
  tagline: "Panduan Lokasi Hunian",
  heroHeadline: "Baru pindah ke Solo? Kenali lingkungannya sebelum pilih rumah.",
  heroSubtitle:
    "Mulai dari lokasi kerja atau kampus tujuanmu, lalu cek ketenangan, keamanan banjir, serta akses jalan di Solo Raya tanpa perlu hafal nama kecamatan.",
} as const;

export const PROFILE_UI: Record<
  ProfileType,
  { label: string; shortDesc: string; badge: string }
> = {
  keluarga_muda: {
    label: "Keluarga Muda",
    shortDesc: "Lingkungan tenang dan aman banjir dengan jalan lega untuk mobil menuju sekolah atau faskes.",
    badge: "Rumah Tapak / Kontrakan",
  },
  pekerja_muda: {
    label: "Profesional / Remote",
    shortDesc: "Waktu tempuh singkat ke lokasi kerja dengan pilihan warung, minimarket, dan transportasi dekat.",
    badge: "Rumah Mungil / Paviliun",
  },
  perantau_awal: {
    label: "Perantau Awal",
    shortDesc: "Biaya kawasan terjangkau dekat kampus dan klaster kos, dengan akses halte BST yang mudah.",
    badge: "Kontrakan / Kos Adaptasi",
  },
};

export function formatIdNumber(val: number, digits = 1): string {
  return val.toFixed(digits).replace(".", ",");
}

export function formatFloodBadge(level: "rendah" | "sedang" | "tinggi"): {
  label: string;
  tone: "emerald" | "amber" | "rose";
} {
  if (level === "tinggi") return { label: "Rawan Banjir Tinggi", tone: "rose" };
  if (level === "sedang") return { label: "Waspada Genangan", tone: "amber" };
  return { label: "Relatif Aman Banjir", tone: "emerald" };
}

export function formatCostHint(tier: string): {
  hint: string;
  tone: "emerald" | "teal" | "amber" | "rose";
} {
  if (tier === "Tinggi") return { hint: "Pusat kota atau koridor utama (cenderung tinggi)", tone: "rose" };
  if (tier === "Menengah Atas") return { hint: "Area strategis matang (menengah atas)", tone: "amber" };
  if (tier === "Menengah") return { hint: "Kawasan hunian seimbang (menengah)", tone: "teal" };
  return { hint: "Area pinggiran sekitar kota (lebih terjangkau)", tone: "emerald" };
}

export function formatRoadSource(source?: string): string {
  if (source === "pemkot_surakarta") return "Pemkot Surakarta";
  if (source === "osm_soloraya") return "OpenStreetMap Solo Raya";
  return source || "Data Jaringan Jalan";
}

export function formatRoadTier(tier?: string): string {
  if (tier === "arteri") return "Jalan Utama / Arteri";
  if (tier === "kolektor") return "Jalan Penghubung / Kolektor";
  return "Jalan Lingkungan / Lokal";
}

export function formatPoiSource(source: string): string {
  if (source === "overture") return "Overture Maps";
  if (source === "foursquare_os") return "Foursquare OS";
  if (source === "osm_overpass") return "OpenStreetMap";
  if (source === "pemkot_wfs") return "Pemkot Surakarta";
  return source || "Data Terbuka";
}

export function formatAmenityGroup(grp: string): string {
  if (grp === "health") return "Kesehatan";
  if (grp === "education") return "Pendidikan";
  if (grp === "food") return "Kuliner";
  if (grp === "retail") return "Belanja Harian";
  if (grp === "transit") return "Transportasi";
  if (grp === "worship") return "Ibadah";
  if (grp === "kos") return "Kos / Hunian";
  return "Lainnya";
}

export function buildGoogleMapsUrl(lat: number, lon: number, label = ""): string {
  if (label.trim()) {
    return `https://www.google.com/maps/search/${encodeURIComponent(`${label} Solo`)}/@${lat.toFixed(6)},${lon.toFixed(6)},17z`;
  }
  return `https://www.google.com/maps/search/?api=1&query=${lat.toFixed(6)},${lon.toFixed(6)}`;
}

export function buildPropertyLookupUrls(insp: InspectResponse): {
  rentHouseUrl: string;
  buyHouseUrl: string;
  kosUrl: string;
} {
  const area = insp.kelurahan_name
    ? `${insp.kelurahan_name} ${insp.kabupaten_kota}`.trim()
    : `${insp.zone_name} ${insp.kabupaten_kota}`.trim();
  return {
    rentHouseUrl: `https://www.google.com/search?q=${encodeURIComponent(`rumah dikontrakkan ${area}`)}`,
    buyHouseUrl: `https://www.google.com/search?q=${encodeURIComponent(`rumah dijual ${area}`)}`,
    kosUrl: `https://www.google.com/search?q=${encodeURIComponent(`info kost bulanan ${area}`)}`,
  };
}

export function isSameAnchor(a: AnchorPoint, b: AnchorPoint): boolean {
  const dLat = Math.abs(a.lat - b.lat);
  const dLon = Math.abs(a.lon - b.lon);
  return a.label.trim().toLowerCase() === b.label.trim().toLowerCase() || (dLat < 0.0005 && dLon < 0.0005);
}

export function buildSingleWhatsappSummary(
  insp: InspectResponse,
  anchors: AnchorPoint[] = [],
  alt?: AlternativeResponse | null
): string {
  const profLabel = PROFILE_UI[insp.profile].label;
  const floodLabel = formatFloodBadge(insp.flood_risk_level).label;
  const areaLine = insp.kelurahan_name
    ? `${insp.kelurahan_name}, ${insp.kecamatan_name} (${insp.kabupaten_kota})`
    : `${insp.zone_name} (${insp.kabupaten_kota})`;

  const targetLine =
    anchors.length > 1
      ? `Titik Tujuan (${anchors.length}): *${anchors.map((a) => a.label).join("* + *")}*`
      : anchors.length === 1
      ? `Titik Tujuan: *${anchors[0].label}*`
      : `Patokan: Pusat Kota Solo`;

  const anchorDists = insp.anchor_distances ?? [];
  const commuteLines =
    anchorDists.length > 1
      ? [
          `- Rata-rata ke ${anchorDists.length} Tujuan: *${formatIdNumber(insp.anchor_distance_km)} km* (~${insp.est_commute_min.toFixed(0)} mnt)`,
          ...anchorDists.map(
            (ad, idx) =>
              `  ${idx + 1}. ${ad.label}: ${formatIdNumber(ad.distance_km)} km (~${ad.est_commute_min.toFixed(0)} mnt)`
          ),
        ]
      : [
          `- Komuter ke Tujuan: *${formatIdNumber(insp.anchor_distance_km)} km* (~${insp.est_commute_min.toFixed(0)} mnt)`,
        ];

  const lines = [
    `*Ringkasan Zona Hunian ${BRAND.name} (${BRAND.city})*`,
    `Profil: *${profLabel}*`,
    targetLine,
    `Zona: *${areaLine}* (#${insp.h3_id.slice(-6)})`,
    `Karakter: *${insp.archetype_label}*`,
    `Kesimpulan: *${insp.verdict_label}*`,
    "",
    `- Skor Hunian: *${insp.fit_score.toFixed(0)}/100*`,
    ...commuteLines,
    `- Banjir: *${floodLabel}* (~${Math.round(insp.dist_river_m)} m ke sungai)`,
    `- Indikasi Biaya Kawasan: *${insp.cost_tier}*`,
    `- Lingkungan: ${insp.res_buildings} rumah, ${insp.health_1km} faskes, ${insp.edu_1km} sekolah (1 km), ${insp.bst_stops_500m} halte BST`,
    `Google Maps: https://maps.google.com/?q=${insp.lat.toFixed(5)},${insp.lon.toFixed(5)}`,
  ];

  if (insp.bottleneck_warnings.length > 0) {
    lines.push(
      "",
      `*Catatan Rute Komuter:*`,
      ...insp.bottleneck_warnings.slice(0, 2).map((b) => `- Melewati dekat ${b.name}`)
    );
  }

  if (insp.survey_checklist.length > 0) {
    lines.push(
      "",
      `*Checklist Wajib Saat Survei:*`,
      ...insp.survey_checklist.map((c) => `- [ ] ${c.title}`)
    );
  }

  if (alt && !alt.is_already_optimal) {
    lines.push(
      "",
      `*Alternatif Lebih Nyaman (< 1,5 km):*`,
      `Geser *${alt.shift_distance_m.toFixed(0)} m* ke *${alt.recommended_shift.zone_name}* (${alt.recommended_shift.kabupaten_kota})`,
      `- Skor Hunian naik ke *${alt.recommended_shift.fit_score.toFixed(0)}/100*`,
      `Maps saran: https://maps.google.com/?q=${alt.recommended_shift.lat.toFixed(5)},${alt.recommended_shift.lon.toFixed(5)}`
    );
  }

  return lines.join("\n");
}

export function buildCompareWhatsappSummary(
  items: InspectResponse[],
  anchors: AnchorPoint[] = []
): string {
  const targetLine =
    anchors.length > 1
      ? `Titik Tujuan (${anchors.length}): *${anchors.map((a) => a.label).join("* + *")}*`
      : anchors.length === 1
      ? `Titik Tujuan: *${anchors[0].label}*`
      : "";

  const lines = [
    `*Perbandingan ${items.length} Zona Tinggal (${BRAND.name} ${BRAND.city})*`,
    targetLine,
    "",
  ].filter((x, i) => i !== 1 || x !== "");

  items.forEach((item, idx) => {
    const floodLabel = formatFloodBadge(item.flood_risk_level).label;
    const distLabel = anchors.length > 1 ? "Rata-rata jarak" : "Jarak";
    lines.push(
      `${idx + 1}. *${item.zone_name}* (${item.kabupaten_kota})`,
      `   Skor Hunian: *${item.fit_score.toFixed(0)}/100* | ${distLabel}: ${formatIdNumber(item.anchor_distance_km)} km (~${item.est_commute_min.toFixed(0)} mnt) | ${floodLabel} | Biaya: ${item.cost_tier}`,
      `   Maps: https://maps.google.com/?q=${item.lat.toFixed(5)},${item.lon.toFixed(5)}`
    );
  });
  return lines.join("\n");
}
