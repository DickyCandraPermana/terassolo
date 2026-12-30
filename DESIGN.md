# Brand & Design System: TerasSolo (v2.0)

**Status:** Brand & Design System Source of Truth (v2.0, *Editorial Local Authority × Precision Cartography*)  
**Brand Name:** `TerasSolo` (terpusat di `frontend/src/config/brand.ts`, domain produksi `terassolo.thearinazs.my.id`)  
**Product Scope:** Panduan orientasi hunian, intelijen kawasan H3, pencarian *natural language* deterministik, dan manajemen *listing* *multi-role* di wilayah aglomerasi Solo Raya.

---

## 1. Brand Strategy, Positioning & Competitive White Space

### Positioning Statement
**TerasSolo** adalah **arsitek dan pemandu lokal yang jujur sebelum seseorang menetap di Solo Raya**. Di antara portal iklan properti yang bising dan kokpit GIS akademik yang dingin, TerasSolo memadukan **otoritas editorial lokal** (*StreetEasy × Monocle*) dengan **presisi kartografi modern** (*Felt × Local Logic × Domain.com.au*).

### Competitive White Space di Indonesia
Setiap pemain besar properti di Indonesia sudah mengunci spektrum warna dan karakter tertentu:

| Platform | Warna Dominan | Karakter / Persepsi | Celah yang Ditinggalkan |
| :--- | :--- | :--- | :--- |
| **Rumah123** | Merah korporat | Iklan baris masif, padat, agresif | Tanpa konteks lingkungan & terlalu bising bagi pendatang baru |
| **99.co** | Teal / Biru-hijau | Analitik katalog properti umum | Estetika SaaS/portal generik; minim karakter lokal |
| **Pinhome** | Oranye / Coral | Super-app KPR & jasa rumah tangga | Fokus transaksi/finansial, bukan kecocokan spasial kawasan |
| **Mamikos** | Hijau terang | Booking kos cepat anak muda | Spesifik kamar kos, tidak memetakan risiko banjir/rute komuter |
| **TerasSolo (v2.0)** | **Terracotta Bata + Deep Sogan + Warm Alabaster** | **Editorial Local Authority × Precision Cartography** | **Satu-satunya identitas *architectural craft* Solo + peta keputusan berbasis bukti** |

### Brand Personality & Craft Dials
- **Archetype:** *The Honest Local Architect* (tenang, lugas, hangat, berbasis fakta lapangan, tidak manipulatif).
- **ENERGY = 2 (Composed & Warm):** Menenangkan untuk keputusan besar pindah kota, tanpa gimmick visual.
- **RHYTHM = 3 (Editorial Variety):** Kontras tajam antara judul editorial berkarakter dan blok data presisi dengan ruang napas lega (*whitespace*).
- **MOTION = 2 (Purposeful):** Transisi halus `160ms–240ms` pada *drawer*, tab, *pill hover*, dan `flyTo` peta; menghormati `prefers-reduced-motion: reduce`.

---

## 2. Logo System: Hexagonal Teras Emblem & Wordmark

### Konsep Visual (Anti-Klise)
TerasSolo **tidak** memakai ikon klise "rumah + pin tetesan". Emblem resmi menggabungkan dua elemen identitas inti:
1. **Geometri Heksagon Uber H3** (simbol grid analisis spasial Solo Raya).
2. **Siluet Atap Teras / Pendopo Minimalis** di bagian dalam dengan **satu titik koordinat (*anchor dot*)** di tengah.

### Master SVG Emblem (`viewBox="0 0 36 36"`)
```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36" fill="none">
  <!-- Outer H3 Hexagon -->
  <path d="M18 2.5L31.4 10.25V25.75L18 33.5L4.6 25.75V10.25L18 2.5Z"
        stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>
  <!-- Architectural Teras / Pendopo Roofline -->
  <path d="M9.5 19.5L18 12.5L26.5 19.5"
        stroke="#B44C2E" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M12.5 24.5H23.5"
        stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
  <!-- Anchor Point Dot -->
  <circle cx="18" cy="19.5" r="2.2" fill="#B44C2E"/>
</svg>
```

### Aturan Lockup
- **Wordmark:** `Teras` (Weight 700, `Plus Jakarta Sans`, warna `--text-primary`) + `Solo` (Weight 500 italic/editorial `Newsreader` atau kontras warna `--primary` Terracotta Bata).
- **Clearspace minimum:** `0.5 × tinggi emblem` di seluruh sisi.
- **Ukuran minimum:** `24px` (ikon saja), `28px` tinggi emblem untuk *horizontal lockup*.

---

## 3. Color Architecture (Light-First Linen & Deep Sogan + First-Class Dark Mode)

Prinsip ketat: **1 warna *voltage* utama (Terracotta Bata)** + **1 aksen otoritas struktural (Deep Pandan)** di atas kanvas hangat bertekstur kertas linen, ditambah spektrum status peta yang diredam (*muted cartographic*, tidak pernah neon).

| Peran Semantik | Nama Token | Light Mode (Default) | Dark Mode (`terassolo-theme`) | Fungsi Utama |
| :--- | :--- | :---: | :---: | :--- |
| **Canvas** | Warm Alabaster / Deep Sogan Night | `#F7F5F0` | `#11100E` | Latar halaman utama |
| **Surface** | Pure Linen / Elevated Sogan | `#FFFFFF` | `#1A1816` | Kartu, navbar, panel melayang, *drawer* |
| **Subtle Surface** | Warm Sand / Sogan Slate | `#EFECE4` | `#24211E` | Chip netral, header tabel, area sekunder |
| **Border Hairline** | Warm Limestone / Dark Clay | `#E5DFD3` | `#302C28` | Garis pemisah 1px yang rapi |
| **Ink Primary** | Deep Sogan Espresso / Warm Ivory | `#1C1917` | `#F5F2EB` | Teks utama & judul editorial |
| **Ink Secondary** | Muted Umber / Stone Ash | `#57534E` | `#A8A29E` | Teks pendukung, label, metadata |
| **Primary Signature** | **Terracotta Bata** | `#B44C2E` (hover `#963B22`) | `#E06D4B` (hover `#EA8567`) | CTA utama, *pill* aktif, *anchor dot*, tab terpilih |
| **Secondary Authority** | **Deep Pandan Forest** | `#1B4332` | `#40916C` | Badge terverifikasi, indikator *official source*, status aman |
| **Map Status: Sangat Cocok (`>=70`)** | Sage Forest | `#2D6A4F` | `#52B788` | Poligon H3 skor tinggi & saran alternatif |
| **Map Status: Cukup Cocok (`48–69`)** | Warm Ochre | `#B45309` | `#F59E0B` | Skor moderat, peringatan banjir sedang, bottleneck |
| **Map Status: Perlu Cek (`<48`)** | Brick Rose | `#BE123C` | `#FB7185` | Skor rendah atau zona rawan banjir tinggi |

### Larangan Visual Keras
- Dilarang memakai palet *Teal Tailwind* generik (`#0F766E` / `#14B8A6`) agar tidak bertabrakan dengan 99.co.
- Dilarang memakai gradien ungu-biru/cyan, *neon glow*, *drop-shadow* berat pada setiap kartu, atau garis warna dekoratif di sisi kiri kartu (*colored left stripe*).
- Semua kombinasi teks/latar wajib memenuhi minimal **WCAG 2.2 AA (`>= 4.5:1` teks normal, `>= 3:1` teks besar/ikon)**.

---

## 4. Editorial + Precision Typography System

TerasSolo menggunakan **3 lapis tipografi** dengan peran tegas (terinspirasi *StreetEasy × Monocle × Felt*):

| Lapis | Font Family | Bobot | Tracking / Fitur | Peran |
| :--- | :--- | :---: | :--- | :--- |
| **Display / Editorial** | `Newsreader` (Optical Size Serif) | 500, 600 | `-0.02em`, `line-height: 1.12` | Hero headline, judul seksi landing, judul nama kawasan di Inspector |
| **UI & Body** | `Plus Jakarta Sans` | 400, 500, 600, 700 | `0` sampai `-0.01em`, `line-height: 1.55` | Navigasi, tombol, deskripsi, form, FAQ, tabel |
| **Data & Cartography** | `JetBrains Mono` | 500, 600 | `font-variant-numeric: tabular-nums` | Skor `0–100`, jarak `km`, estimasi menit, harga properti, kode `h3_id`, koordinat |

---

## 5. Cartographic & Map UI Standards (*Airbnb × Felt × Local Logic*)

Peta adalah panggung utama TerasSolo, bukan sekadar *embed*:
1. **Muted Basemap Styling:** Gunakan basemap ringan yang diredam (*Carto Positron / Voyager desaturated* pada Light Mode; *Carto Dark Matter warm-tinted* pada Dark Mode) sehingga label toko kecil tidak menyaingi poligon H3 dan penanda *listing*.
2. **Score & Price Pill Markers (Bukan Drop-Pin Ramai):** Penanda di peta berbentuk kapsul (*pill*) ringkas bertepi 1px (contoh: `84` untuk skor zona atau `Rp 450jt` untuk *listing*). Saat *hover*, kapsul membesar ringan; saat *active*, berubah menjadi latar **Terracotta Bata (`#B44C2E`)** dengan teks putih.
3. **Floating Non-Blocking Panels:** Panel *Top Control Bar*, *Constraint Relaxation Banner*, dan *Area Insight Drawer* menggunakan permukaan bersih dengan *hairline border* (`1px solid var(--border-subtle)`) dan elevasi selektif agar geometri peta tetap leluasa.
4. **Progressive Disclosure untuk Skor 5 Pilar:**
   - **Level 1 (Scan):** Angka skor `tabular-nums` + warna status (`Sage / Ochre / Brick Rose`).
   - **Level 2 (Hover):** Ringkasan 1 baris (nama kawasan, jarak ke titik tujuan, status banjir).
   - **Level 3 (Click / Drawer):** Grafik *waterfall* kontribusi aditif (`50 + Σkontribusi = skor`), peringatan 7 simpul macet/KA, alternatif `< 1,5 km`, dan kartu *listing* dengan tombol kontak WhatsApp.

---

## 6. Voice, Tone & Kamus Bahasa Pendatang

- **Nada Suara:** Jujur, menenangkan, langsung ke inti, seperti teman lokal Solo yang hafal jalan tikus, titik banjir, dan jam macet perlintasan kereta api.
- **Disiplin Copywriting:**
  - **Nol *em-dash* (`—`)** di teks UI; gunakan titik dua, koma, titik, atau tanda kurung.
  - **Nol buzzword AI:** Dilarang menulis *"AI-Powered"*, *"Revolusioner"*, *"Next-Gen"*, *"Seamless"*.
  - **Berbasis data nyata:** Seluruh angka cakupan (`2.262` sel H3, `25.333` POI, `406.764` bangunan, `675` halte BST) wajib berasal dari `terassolo.duckdb` via API.
- **Kamus Bahasa Pendatang:**
  - `fit_score` -> **Skor Hunian (`0` sampai `100`)**
  - `anchor_distance_km` & `est_commute_min` -> **Jarak & Estimasi Komuter ke Titik Tujuan**
  - `flood_risk_level` -> **Kewaspadaan Banjir (`Relatif Aman`, `Waspada Genangan`, `Rawan Tinggi`)**
  - `cost_tier` -> **Indikasi Biaya Kawasan (`Terjangkau`, `Menengah`, `Menengah Atas`, `Tinggi`)**
  - `archetype_label` -> **Karakter Kawasan**
  - `factor_contributions` -> **Kenapa Skor Zona Ini Segini?**
  - `find_alternatives` -> **Carikan Alternatif Lebih Nyaman (< 1,5 km)**

---

## 7. Spesimen Interaktif & Prototipe Terkait

- **Brand Identity & Art Direction Specimen (v2.0):** [docs/modeling/ui-prototype/brand-kit.html](docs/modeling/ui-prototype/brand-kit.html)
- **Design System Hub & 5 Layar Prototipe Interaktif:** [docs/modeling/ui-prototype/index.html](docs/modeling/ui-prototype/index.html)
- **Shared CSS Tokens (v2.0):** [docs/modeling/ui-prototype/tokens.css](docs/modeling/ui-prototype/tokens.css)
