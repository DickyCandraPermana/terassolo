# BAB III.5 PERANCANGAN ANTARMUKA PENGGUNA (UI/UX SPECIFICATION)

Dokumen ini merupakan spesifikasi formal **Perancangan Antarmuka Pengguna** untuk sistem **TerasSolo: Sistem Rekomendasi Hunian dan Intelijen Kawasan Berbasis Natural Language Query, Data Geospasial, dan Arsitektur Multi-Role di Wilayah Solo Raya** (Proposal Tugas Akhir V3424022, Program Studi D3 Teknik Informatika, Sekolah Vokasi Universitas Sebelas Maret).

Seluruh spesifikasi mengacu pada sumber kebenaran sistem desain [DESIGN.md](../../DESIGN.md) dan direalisasikan ke dalam prototipe interaktif mandiri pada direktori [ui-prototype/](./ui-prototype/index.html).

---

## 3.5.1 Arsitektur Informasi (Information Architecture)

Arsitektur informasi TerasSolo disusun berdasarkan pendekatan **anchor-first** dan pemisahan hak akses **multi-role** (*User*, *Agent*, *Admin*):

1. **Lapisan Orientasi Publik (`UI-01`)**: Menyambut pendatang baru tanpa mengharuskan hafalan nama kecamatan/kelurahan. Fokus pada pemilihan profil pendatang (`Keluarga Muda`, `Profesional / Remote`, `Perantau Awal`), penentuan 1 sampai 4 titik tujuan (*anchor point*), serta input *Natural Language Query*.
2. **Lapisan Eksplorasi Spasial & Inspeksi Lokal (`UI-02` dan `UI-03`)**: Menggabungkan peta grid heksagonal Uber H3 Resolusi 9 (2.262 sel Solo Raya) dengan panel Top 5 Rekomendasi Zona dan *Area Insight Inspector Drawer* yang menampilkan kontribusi skor aditif 5 pilar, peringatan perlintasan sebidang KA, rekomendasi geser `< 1,5 km`, serta kartu listing berpelacak klik WhatsApp.
3. **Lapisan Pengambilan Keputusan Lapangan (`UI-04`)**: Memfasilitasi perbandingan berdampingan 2 sampai 3 zona kandidat, *checklist* survei lapangan interaktif, serta ekspor ringkasan WhatsApp siap salin.
4. **Lapisan Pasokan & Tata Kelola Multi-Role (`UI-05` dan `UI-06`)**: Memisahkan ruang kerja Agen Properti (CRUD listing, perubahan status ketersediaan, pratinjau *Auto Area-Insight* berbasis koordinat) dan Administrator (moderasi listing dengan alasan penolakan, kurasi titik anchor terverifikasi lapangan, manajemen peran RBAC, serta pemantauan kesehatan NL Query & *fallback parser*).

---

## 3.5.2 Peta Situs & Alur Navigasi (Sitemap & Navigation Flow)

```mermaid
flowchart LR
    UI01["UI-01: Landing Page Anchor-First (Publik)"]
    UI02["UI-02: Peta Workspace Grid H3 Solo Raya"]
    UI03["UI-03: Area Insight Inspector Drawer"]
    UI04["UI-04: Perbandingan 3 Zona & Ekspor WA"]
    UI05["UI-05: Portal Agen Properti (Role: Agent)"]
    UI06["UI-06: Konsol Moderasi & Kurasi (Role: Admin)"]

    UI01 -->|"Pilih Profil / NL Query / Anchor"| UI02
    UI02 -->|"Klik Sel H3 atau Top 5 Zona"| UI03
    UI03 -->|"Geser Alternatif < 1,5 km"| UI02
    UI03 -->|"Pilih 2-3 Kandidat"| UI04
    UI03 -->|"Klik Kontak WhatsApp (Lead Click)"| UI05
    UI01 -->|"Masuk sebagai Agen"| UI05
    UI05 -->|"Ajukan Listing (Status Pending)"| UI06
    UI06 -->|"Setujui Listing (Published) & Verifikasi Anchor"| UI02
```

---

## 3.5.3 Spesifikasi Layar & Interaksi (`UI-01` sampai `UI-06`)

### `UI-01`: Landing Page Anchor-First
- **Berkas Prototipe**: [01-landing-anchor-first.html](./ui-prototype/01-landing-anchor-first.html)
- **Aktor**: Publik / Pendatang Baru (`user`)
- **Komposisi Utama**:
  1. *Sticky Topbar* dengan logo rumah/pin Deep Solo Teal, navigasi lintas modul, dan tombol *toggle* Mode Terang/Gelap (`localStorage: terassolo-theme`).
  2. *Split Hero*: Kolom kiri menyajikan proposisi nilai bebas jargon statistik; kolom kanan menyajikan *Widget Orientasi* (pemilih 3 profil pendatang, input *Natural Language Query* dengan pratinjau parameter JSON deterministik, serta *chip* Multi-Anchor hingga 4 titik tujuan).
  3. *Coverage Proof Strip*: Menampilkan angka cakupan riil Solo Raya (`2.262` sel H3 Res-9, `25.333` titik POI, `406.764` bangunan, `675` halte BST & `8.938` poligon RDTR).
  4. Kontras 2 kolom (*Portal Properti Umum* vs *Cara Kerja TerasSolo*), studi kasus nyata Solo Raya (asimetris), dan akordeon FAQ spesifik produk.
- **Aturan Interaksi**: Mengganti profil otomatis memperbarui deskripsi profil, contoh kalimat NL Query, dan pratinjau parameter terstruktur.

### `UI-02`: Peta Workspace Grid H3 Solo Raya
- **Berkas Prototipe**: [02-map-workspace-area-insight.html](./ui-prototype/02-map-workspace-area-insight.html)
- **Aktor**: Pencari Hunian (`user`)
- **Komposisi Utama**:
  1. *Top Control Bar*: Kolom input *Natural Language Query*, pemilih profil pendatang, *chip* Multi-Anchor aktif (contoh: `SMA Negeri 1 Surakarta` + `RS Dr. Moewardi`), serta tombol simulasi *Constraint Relaxation*.
  2. *Transparent Constraint Relaxation Notice Banner*: Muncul ketika kombinasi filter ketat menghasilkan 0 *exact match*, menjelaskan secara jujur parameter apa yang dilonggarkan (misalnya radius diperluas dari `1,0 km` ke `3,5 km`).
  3. Panel kiri *Top 5 Zona Rekomendasi* dengan skor kecocokan (`tabular-nums`), jarak komuter, status banjir, dan indikasi biaya kawasan.
  4. Kanvas peta heksagonal H3 interaktif yang menampilkan jalur Sungai Bengawan Solo, koridor jalan utama, 3+ penanda simpul kemacetan/perlintasan KA (`KA Pasar Nongko`, `Tugu Kartasura`, `Flyover Palur`), pin Anchor, serta sel H3 berwarna sesuai status skor (`>= 70` Emerald, `48-69` Amber, `< 48` Rose).
- **Aturan Interaksi**: Setiap sel H3 dapat diklik dengan tetikus maupun dipilih via papan ketik (`Tab`, `Enter`/`Space`) untuk memperbarui panel inspeksi secara sinkron.

### `UI-03`: Area Insight Inspector Drawer
- **Berkas Prototipe**: Terintegrasi pada sisi kanan [02-map-workspace-area-insight.html](./ui-prototype/02-map-workspace-area-insight.html)
- **Aktor**: Pencari Hunian (`user`)
- **Komposisi Utama**:
  1. Identitas sel (`H3 ID`, kelurahan/kecamatan/kabupaten, karakter klaster K-Means, status kewaspadaan banjir, dan skor akhir `0-100`).
  2. Ringkasan 3 metrik ringkas (Komuter Rata-rata, Biaya Kawasan, Lebar/Kelas Jalan Akses).
  3. *5-Pillar Additive Score Waterfall*: Visualisasi batang kontribusi positif/negatif dari nilai dasar `50` sesuai Persamaan (3.1) `S = 50 + sum w_k(s_k - 50)`.
  4. Kartu Peringatan Rute & Perlintasan KA (warna semantik Amber).
  5. Kartu Rekomendasi Alternatif Lebih Nyaman (`< 1,5 km`) dengan tombol aksi satu klik untuk menggeser fokus peta ke sel tetangga yang lebih optimal.
  6. Kartu Listing Properti di sekitar zona beserta tombol **Hubungi WA** yang mencatat *lead click* secara *real-time*.

### `UI-04`: Perbandingan 3 Zona & Ekspor Survei WhatsApp
- **Berkas Prototipe**: [03-compare-and-survey-export.html](./ui-prototype/03-compare-and-survey-export.html)
- **Aktor**: Pencari Hunian (`user`)
- **Komposisi Utama**:
  1. Tabel perbandingan berdampingan untuk 3 kandidat kawasan (`Baturan`, `Kerten / Jajar`, `Madegondo`) mencakup skor total, klaster K-Means, banjir, komuter, lebar jalan, biaya kawasan, rincian 5 pilar, serta catatan simpul KA. Sel terbaik pada tiap baris diberi sorotan latar *Primary Soft*.
  2. *Interactive Field Survey Checklist*: Daftar periksa survei fisik dilengkapi bilah progres dan formulir penambahan catatan pribadi.
  3. *One-Click WhatsApp Summary Preview*: Pratinjau teks berformat WhatsApp yang otomatis menyinkronkan status centang *checklist*, dilengkapi tombol salin ke *clipboard*.

### `UI-05`: Portal Agen Properti
- **Berkas Prototipe**: [04-agent-dashboard.html](./ui-prototype/04-agent-dashboard.html)
- **Aktor**: Agen Properti (`agent`)
- **Komposisi Utama**:
  1. Baris 4 KPI utama: Listing Tayang (`Published`), Menunggu Moderasi (`Pending`), Total Klik Kontak WhatsApp, dan Rata-rata Skor Cocok Kawasan.
  2. Tabel manajemen listing dengan filter status (`Semua`, `Published`, `Pending`, `Draft`, `Rented`, `Sold`), kolom pencarian judul/wilayah, dan kontrol perubahan status ketersediaan langsung di baris tabel.
  3. *Slide-over Drawer* **Tambah / Edit Listing**: Input judul, tipe properti, harga, luas tanah, serta koordinat latitude/longitude yang langsung memicu kotak **Pratinjau Auto Area-Insight** (menampilkan ID sel H3, skor cocok, karakter K-Means, dan status banjir sebelum listing disimpan). Mendukung penutupan via tombol `Escape` dan pengembalian fokus ke tombol pemicu.

### `UI-06`: Konsol Tata Kelola & Moderasi Admin
- **Berkas Prototipe**: [05-admin-moderation-portal.html](./ui-prototype/05-admin-moderation-portal.html)
- **Aktor**: Administrator (`admin`)
- **Komposisi Utama (3 Tab ARIA)**:
  1. **Tab 1: Antrean Moderasi Listing**: Menampilkan kartu unit berstatus `Pending` beserta skor H3 dan koordinat. Admin dapat menekan **Setujui Tayang** atau **Tolak** (wajib mengisi alasan penolakan sebagai umpan balik ke agen).
  2. **Tab 2: Kurasi Anchor Terverifikasi**: Formulir tambah landmark acuan (nama resmi, alias, kategori, wilayah, koordinat lapangan) dan tabel audit titik anchor dengan lencana `Terverifikasi Lapangan` / `Perlu Audit Lapangan`.
  3. **Tab 3: Manajemen Role & Monitor Kesehatan NL Query**: Ringkasan status LLM JSON Parser (Pydantic strict), kesiagaan *Fallback Parser* deterministik (`< 25 ms`), latensi grid DuckDB (`< 100 ms`), serta tabel manajemen peran akun (`user`, `agent`, `admin`).

---

## 3.5.4 Tabel Token Desain (`tokens.css`)

| Kategori | Nama Token CSS | Nilai Light Mode | Nilai Dark Mode | Peran Semantik |
| :--- | :--- | :---: | :---: | :--- |
| Canvas | `--bg-canvas` | `#FAFAF8` | `#0B1120` | Latar belakang utama halaman |
| Surface | `--bg-surface` | `#FFFFFF` | `#0F172A` | Latar kartu, navbar, tabel, dan drawer |
| Subtle Surface | `--bg-subtle` | `#F3F1EC` | `#162033` | Header tabel, chip netral, kotak KPI mini |
| Core Primary | `--primary` | `#0F766E` | `#14B8A6` | CTA primer, profil aktif, pin Anchor |
| On Primary | `--on-primary` | `#FFFFFF` | `#042F2E` | Teks di atas warna primer (kontras WCAG AA) |
| Warm Accent | `--accent` | `#D97706` | `#F59E0B` | Peringatan kehati-hatian & bottleneck rute |
| Status Good | `--status-good` | `#059669` | `#10B981` | Zona sangat cocok (`>= 70`), aman banjir |
| Status Risk | `--status-risk` | `#E11D48` | `#FB7185` | Zona skor rendah (`< 48`), rawan banjir tinggi |
| Text Primary | `--text-primary` | `#111827` | `#F8FAFC` | Judul, angka skor, teks isi utama |
| Text Muted | `--text-muted` | `#52525B` | `#94A3B8` | Metadata, sublabel, catatan kaki |
| Tipografi | `--font-sans` | `Plus Jakarta Sans` | `Plus Jakarta Sans` | Font tunggal + `tabular-nums` pada angka |

---

## 3.5.5 Daftar Periksa Kepatuhan Aksesibilitas & Usabilitas (WCAG 2.2 AA)

| Kriteria | Implementasi pada Prototipe | Status |
| :--- | :--- | :---: |
| **Kontras Warna (WCAG 1.4.3)** | Teks utama (`#111827` pada `#FFFFFF` dan `#F8FAFC` pada `#0F172A`) melebihi rasio 14:1; teks tombol primer dark mode memakai `#042F2E` pada `#14B8A6` (> 8:1). | Lulus |
| **Aksesibilitas Papan Ketik (WCAG 2.1.1)** | Seluruh tautan, tombol, tab ARIA, sel heksagon peta (`role="button"`, `tabindex="0"`), dan drawer (`Escape` untuk menutup + pemulihan fokus) dapat dioperasikan tanpa tetikus. | Lulus |
| **Indikator Fokus Terlihat (WCAG 2.4.7)** | Aturan global `:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; }` aktif pada kedua tema. | Lulus |
| **Target Sentuh & Mobile (WCAG 2.5.8)** | Tombol dan kontrol utama memiliki tinggi minimum `44px`; kolom input mobile menggunakan `font-size: 16px` untuk mencegah *auto-zoom* pada iOS Safari. | Lulus |
| **Preferensi Gerak Terkurangi** | Media query `@media (prefers-reduced-motion: reduce)` menonaktifkan seluruh transisi dan animasi non-esensial. | Lulus |
| **Keterbacaan Numerik** | Kelas `.tnum` dan sel tabel menerapkan `font-variant-numeric: tabular-nums` agar skor, jarak, koordinat, dan harga sejajar vertikal. | Lulus |
| **Disiplin Anti-Slop (`DESIGN.md`)** | Bebas gradien ungu-biru, bebas *neon glow*, bebas garis warna dekoratif di sisi kiri kartu, bebas *buzzword* AI, dan bebas tanda *em-dash* pada teks antarmuka. | Lulus |
