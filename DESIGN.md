# Design System: TerasSolo (Tentative)

**Status:** Design Direction Source of Truth (Tentative brand name: `TerasSolo`, centralized in `frontend/src/config/brand.ts`)  
**Product Scope:** Panduan orientasi dan pemilihan lokasi hunian di Solo Raya bagi pendatang baru dengan 0-knowledge (Landing Page Anchor-First + Interactive Map Workspace + Pencarian Titik Tujuan + Inspeksi Warga Lokal + Perbandingan 2 sampai 3 Zona + Ringkasan WhatsApp & Checklist Survei)

---

## 1. Brand Identity, Atmosphere & Anti-Slop Dials

### Positioning
TerasSolo adalah **beranda pertama pendatang sebelum memilih rumah atau kontrakan di Solo Raya**. Desainnya harus terasa seperti **pemandu lokal yang jujur, hangat, dan menenangkan** untuk keputusan besar pindah kota, bukan kokpit riset GIS gelap penuh jargon statistik.

### Wordmark & Emblem Policy
- **MVP Placeholder Mark:** Ikon rumah/pin hunian geometris di dalam kotak berujung membulat lembut (`Deep Solo Teal #0F766E`) dipadukan dengan wordmark **TerasSolo** (`Plus Jakarta Sans` ExtraBold).
- **Fleksibilitas Nama:** Seluruh nama brand, cakupan wilayah Solo Raya, dan kamus bahasa hunian disimpan terpusat di `frontend/src/config/brand.ts`.

### Liveliness & Craft Dials
- **ENERGY = 2 (Balanced):** Hangat, meyakinkan, dan rapi untuk keputusan tempat tinggal keluarga maupun perantau awal.
- **RHYTHM = 3 (Varied):** Tiap bagian landing page memiliki komposisi visual berbeda (split hero dengan widget orientasi -> kontras dua kolom -> showcase kasus nyata Solo Raya per profil -> FAQ akordeon -> penutup terfokus).
- **MOTION = 2 (Purposeful):** Transisi halus pada buka-tutup drawer, perpindahan tab, hover tombol, dan animasi `flyTo` peta. Menghormati `prefers-reduced-motion: reduce`.

---

## 2. Visual Theme & Modes (Light-First + First-Class Dark Mode)

- **Light Mode (Default):** Kanvas kertas gading hangat (`Warm Stone #FAFAF8`) dengan permukaan kerja putih bersih (`Pure Paper #FFFFFF`) dan basemap peta terang **Carto Voyager**.
- **Dark Mode (tersimpan di `localStorage` key `terassolo-theme`):** Kanvas slate malam tenang (`Deep Obsidian #0B1120`) dengan panel elevasi arang (`Elevated Charcoal #0F172A`) dan basemap **Carto Dark Matter**.

---

## 3. Color Palette & Semantic Roles

Dibatasi maksimal **2 warna inti + 1 aksen hangat** di luar warna netral dan warna status peta:

| Peran | Nama | Light Mode Hex | Dark Mode Hex | Fungsi |
| :--- | :--- | :---: | :---: | :--- |
| **Core Primary** | Deep Solo Teal | `#0F766E` (hover `#115E59`) | `#14B8A6` | CTA utama, profil aktif, sel terpilih, pin Anchor Point. |
| **Warm Accent** | Warm Terracotta Amber | `#D97706` | `#F59E0B` | Peringatan kehati-hatian (banjir sedang / bottleneck / cocok moderat). |
| **Status: Sangat Cocok** | Fresh Emerald | `#059669` | `#10B981` | Menandai zona skor kecocokan tinggi (≥70) dan rekomendasi alternatif. |
| **Status: Cukup Cocok** | Honey Amber | `#D97706` | `#F59E0B` | Menandai zona kecocokan menengah (48 sampai <70) atau banjir sedang. |
| **Status: Perlu Cek Ekstra** | Crisp Coral Rose | `#E11D48` | `#FB7185` | Menandai skor rendah (<48) atau zona rawan banjir tinggi. |
| **Canvas** | Warm Stone / Deep Obsidian | `#FAFAF8` | `#0B1120` | Latar utama halaman. |
| **Surface** | Pure Paper / Elevated Charcoal | `#FFFFFF` | `#0F172A` | Latar kartu, navbar, dan panel inspeksi. |

**Larangan Warna Keras:**
- Dilarang memakai gradien ungu-biru atau cyan-ungu ala AI generik.
- Dilarang memberi efek *neon glow* pada kartu, badge, atau tombol.
- Dilarang memakai garis vertikal berwarna di sisi kiri kartu (*colored left stripe*) sebagai hiasan.

---

## 4. Typography & Copywriting Discipline

- **Font Utama:** `Plus Jakarta Sans` (400, 500, 600, 700, 800) dengan `font-variant-numeric: tabular-nums` pada angka skor, jarak, dan tabel perbandingan.
- **Tanpa tanda hubung panjang (em dash):** Dilarang menulis karakter em dash di teks antarmuka pengguna; gunakan koma, titik, titik dua, atau tanda kurung.
- **Tanpa buzzword AI:** Dilarang menulis *"AI-Powered"*, *"Revolusioner"*, *"Next-Gen"*, *"Seamless"*.
- **Berbasis Data Nyata Saja:** Seluruh angka cakupan sel, populasi, bangunan, fasilitas, dan metrik clustering harus diambil langsung dari `terassolo.duckdb` via API.
- **Kamus Bahasa Pendatang:**
  - `fit_score` -> **Skor Cocok (`0` sampai `100`)**
  - `anchor_distance_km` & `est_commute_min` -> **Jarak & Estimasi Komuter ke Titik Tujuan**
  - `flood_risk_level` -> **Kewaspadaan Banjir (`Aman`, `Perlu Cek`, `Rawan Tinggi`)**
  - `cost_tier` -> **Indikasi Biaya Kawasan (`Terjangkau`, `Menengah`, `Menengah Atas`, `Tinggi`)**
  - `archetype_label` -> **Karakter Kawasan**
  - `factor_contributions` -> **Kenapa Skor Zona Ini Segini?**
  - `find_alternatives` -> **Carikan Alternatif Lebih Nyaman (< 1,5 km)**
