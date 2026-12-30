# BAB III.6: Rencana Pengujian, Verifikasi, dan Evaluasi Sistem

Dokumen ini merumuskan strategi pengujian menyeluruh untuk memverifikasi seluruh kebutuhan fungsional (`FR-01` hingga `FR-22`) dan non-fungsional (`NFR-01` hingga `NFR-10`) sistem **TerasSolo**. Seluruh pengenal kasus uji (`TC-01` hingga `TC-16`) dan kesenjangan teknis (`GAP-01` hingga `GAP-10`) selaras dengan Tabel 3.3 Proposal Tugas Akhir serta `knowledge-graph.json`.

---

## 3.6.1 Matriks Cakupan Kasus Uji (`TC-01` hingga `TC-16`)

| ID | Kategori | Nama Pengujian | Kebutuhan Terkait | Target KPI | Instrumen | Status Saat Ini |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Black-Box | Uji Fungsional Pencari Hunian (Anchor-First, Peta H3, Filter, Area Insight) | `FR-01..03`, `FR-08`, `FR-10`, `FR-11` | 100% skenario utama lulus tanpa *critical error* | Lembar uji black-box `guest`/`user` | Implemented |
| **TC-02** | Black-Box | Uji Fungsional Natural Language Query & Constraint Relaxation | `FR-05`, `FR-07` | 100% skenario prompt tunggal, multi-syarat, & relaksasi lulus | Lembar uji black-box NL Search | Implemented |
| **TC-03** | Black-Box | Uji Fungsional Komparasi 3 Zona, Checklist Survei, & Lead Click | `FR-12`, `FR-13`, `FR-14` | 100% skenario komparasi & pelacakan klik agen lulus | Lembar uji black-box (`GAP-03`) | Partial |
| **TC-04** | Black-Box | Uji Fungsional Manajemen Listing Peran Agen Properti | `FR-17`, `FR-18` | 100% skenario CRUD *listing* & ubah status lulus | Lembar uji black-box `agent` (`GAP-09`) | Implemented |
| **TC-05** | Black-Box | Uji Fungsional Moderasi Listing & Kurasi Anchor Peran Admin | `FR-19`, `FR-20` | 100% skenario moderasi & CRUD *anchor* lulus | Lembar uji black-box `admin` (`GAP-09`) | Implemented |
| **TC-06** | Grey-Box & Auto | Uji Isolasi JWT Multi-Role & Kepemilikan Data | `FR-15`, `FR-16`, `NFR-04` | 0 celah akses lintas peran (HTTP 401/403 tepat) | `pytest` (`tests/test_multirole_and_nl.py`) | Implemented |
| **TC-07** | Grey-Box & Auto | Uji Konsistensi Rumus Skor Aditif 5 Pilar (Persamaan 3.1) | `FR-04`, `NFR-08` | Selisih `base_score + sum(contrib)` vs `fit_score <= 0,2` | `pytest` (`tests/test_api.py`) | Implemented |
| **TC-08** | Grey-Box & Auto | Uji Validasi Skema Pydantic & Fallback Parser Deterministik | `FR-06`, `NFR-06` | 0% *listing* fiktif; fallback aktif otomatis saat LLM offline | `pytest` (`tests/test_multirole_and_nl.py`) | Implemented |
| **TC-09** | Grey-Box & Auto | Uji Invarian Pipeline Spasial H3 & 7 Simpul Bottleneck | `FR-09`, `FR-22` | 2.262 sel H3, 25.333 POI, & 7 *bottleneck* utuh | `pytest` (`tests/test_pipeline_invariants.py`) | Implemented |
| **TC-10** | Performance | Benchmark Latensi Peta Heksagonal & Area Insight | `NFR-01` | Latensi lokal `< 100 ms` (`GAP-10`: hexgrid 109,96 ms) | Skrip benchmark API lokal | Implemented |
| **TC-11** | Performance | Benchmark Latensi End-to-End Natural Language Query | `NFR-02` | Latensi end-to-end `< 3.000 ms` (fallback avg 70,06 ms) | `pipelines/eval_nl_search.py` | Partial |
| **TC-12** | LLM Evaluation | Evaluasi Intent & Slot Accuracy serta Anti-Halusinasi (35-50 Prompt) | `FR-05`, `FR-07`, `NFR-03` | Akurasi slot `>= 85%` & `0%` *hallucinated listing* | `pipelines/eval_nl_search.py` (`GAP-01`) | Partial |
| **TC-13** | Clustering Eval | Evaluasi Kualitas Pemisahan 5 Klaster K-Means | `FR-21` | Tercatatnya Silhouette, Davies-Bouldin, & Calinski-Harabasz | `pipelines/build_terassolo_db.py` | Implemented |
| **TC-14** | Field Validation | Verifikasi Lapangan 15-20 Titik Anchor & Sampel Profil Kawasan | `NFR-10` | Audit langsung koordinat, jalan, banjir, & hambatan rute | Lembar verifikasi lapangan (`GAP-07`) | Planned |
| **TC-15** | Usability Testing | UAT Lintas Peran & Kuesioner SUS (Persamaan 3.2) | `NFR-07` | Skor rata-rata SUS `>= 68` dari 10-20 responden | Skenario UAT + 10 butir SUS (`GAP-07`) | Planned |
| **TC-16** | CI & Frontend | Automated UI Component Tests (Vitest) & GitHub Actions CI | `NFR-09` | Seluruh uji Vitest, `pytest` PG 16, & build CI hijau | Vitest & `.github/workflows/ci.yml` (`GAP-02`, `GAP-08`) | Planned |

---

## 3.6.2 Skenario Pengujian Black-Box Lintas Tiga Peran (`TC-01` hingga `TC-05`)

| ID Skenario | Kasus Uji | Peran | Langkah Eksekusi | Keluaran yang Diharapkan |
| :--- | :--- | :--- | :--- | :--- |
| **BB-01** | `TC-01` | `guest`/`user` | Pilih profil `keluarga_muda`, tambahkan 2 titik *anchor* (UNS & RSUD Dr. Moewardi), lalu aktifkan filter banjir `aman`. | Peta H3 menampilkan sel terfilter, Top-5 rekomendasi terurut berdasarkan skor aditif, dan batas maksimal 4 *anchor* ditegakkan (ke-5 ditolak). |
| **BB-02** | `TC-01` | `guest`/`user` | Klik salah satu sel H3 di sekitar Jebres, tinjau Area Insight, lalu tekan kartu Alternatif Kawasan (<1,5 km). | Panel `InspectorDrawer` memuat waterfall 5 pilar, peringatan 7 simpul macet/KA jika rute melintas, POI terdekat, ringkasan pasar, dan rekomendasi sel alternatif dengan `fit_gain > 0`. |
| **BB-03** | `TC-02` | `guest`/`user` | Masukkan prompt: *"Cari rumah dijual dekat UNS maksimal 800 juta aman banjir luas minimal 100 m2"*. | Sistem menampilkan *listing* nyata berstatus `approved` dan `tersedia`, menyorot zona H3, dan menampilkan `parser_mode` aktif tanpa hasil fiktif. |
| **BB-04** | `TC-02` | `guest`/`user` | Masukkan prompt sangat ketat: *"Cari rumah dekat RS Moewardi luas 500 m2 harga maksimal 200 juta"*. | Karena exact match = 0, banner *constraint relaxation* muncul dengan penjelasan parameter yang dilonggarkan serta rekomendasi alternatif nyata. |
| **BB-05** | `TC-03` | `guest`/`user` | Tambahkan 3 sel H3 ke `CompareModal`, centang checklist survei, lalu klik tombol Hubungi Agen pada salah satu *listing*. | Tabel komparasi menampilkan 3 zona berdampingan; klik Hubungi Agen mencatat baris baru di `lead_clicks`, menaikkan `total_clicks`, dan membuka tautan kontak agen. |
| **BB-06** | `TC-04` | `agent` | Login sebagai `agent`, buka `AgentDashboardModal`, tambah *listing* baru dengan koordinat Solo Raya, lalu ubah status ke `terjual`. | Sistem melakukan auto-snap ke `h3_id` terdekat, menyimpan `moderation_status=pending`, dan *listing* berstatus `terjual` tidak tampil pada pencarian publik default. |
| **BB-07** | `TC-04` | `agent` | Hapus *listing* milik sendiri dari `AgentDashboardModal` dan coba ubah *listing* milik agen lain via API. | Penghapusan milik sendiri mengembalikan HTTP 204 tanpa galat parsing klien (setelah perbaikan `GAP-09`); modifikasi milik agen lain ditolak HTTP 403. |
| **BB-08** | `TC-05` | `admin` | Login sebagai `admin`, buka `AdminDashboardModal`, setujui *listing* `pending` dengan catatan, dan tolak *listing* uji lain. | *Listing* `approved` langsung muncul di peta publik dan hasil NL Query; *listing* `rejected` menampilkan catatan moderasi di dashboard agen. |
| **BB-09** | `TC-05` | `admin` | Tambahkan *anchor* baru pada tab Kurasi Anchor dengan alias pencarian, lalu cari alias tersebut di kotak pencarian publik. | *Anchor* tersimpan dengan auto-snap `h3_id` dan `is_verified=true`; duplikat `slug` ditolak HTTP 409; alias baru langsung ditemukan pada `API-07` dan `API-11`. |

---

## 3.6.3 Matriks Pengujian Grey-Box dan Otomasi (`TC-06` hingga `TC-09`, `TC-13`, `TC-16`)

### 1. Suite Pengujian Backend `pytest` Eksisting (14/14 Lulus)

| Berkas Uji | Jumlah Uji | Cakupan Verifikasi | Kasus Uji | Status |
| :--- | :---: | :--- | :--- | :--- |
| `tests/test_api.py` | 5 | Kesehatan API, profil & *anchor*, respons `/hexgrid`, konsistensi matematis Persamaan (3.1) pada `/inspect`, dan validasi `/alternatives`. | `TC-07`, `TC-10` | PASSED (5/5) |
| `tests/test_multirole_and_nl.py` | 7 | Registrasi & penolakan self-register admin, login JWT, isolasi RBAC (`user`/`agent`/`admin`), kepemilikan *listing*, moderasi, lead click, serta NL search & *constraint relaxation*. | `TC-06`, `TC-08` | PASSED (7/7) |
| `tests/test_pipeline_invariants.py` | 2 | Integritas 7 tabel DuckDB (2.262 sel H3 Res-9, 25.333 POI ter-deduplikasi, 7 simpul *bottleneck*, 5 klaster *K-Means* lengkap dengan metrik Silhouette/DBI). | `TC-09`, `TC-13` | PASSED (2/2) |

### 2. Rencana Perluasan Uji Otomasi (`Vitest` & PostgreSQL 16 CI)

Untuk menutup `GAP-02`, `GAP-08`, dan `GAP-09`, pipeline CI (`.github/workflows/ci.yml`) akan diperluas mencakup:

1. **Frontend Component & API Client Tests (`Vitest` + Testing Library, `TC-16`)**:
   - Uji `frontend/src/lib/api.ts`: memastikan penanganan respons HTTP `204 No Content` pada `deleteAgentListing` dan `deleteAdminAnchor` tidak melempar `SyntaxError` (`GAP-09`).
   - Uji `NaturalSearchBar.tsx`: memverifikasi render banner *constraint relaxation* saat `relaxed=true` dan tampilan mode parser.
   - Uji `FactorWaterfallChart.tsx` & `CompareModal.tsx`: memverifikasi tampilan dekomposisi 5 pilar dan batasan maksimal 3 kandidat komparasi.
   - Uji `AuthModal.tsx`: memverifikasi validasi formulir login/register dan transisi status peran tanpa kredensial *hardcoded* di produksi.
2. **Alembic & PostgreSQL 16 Integration Test (`TC-16`, `GAP-08`)**:
   - Menjalankan kontainer layanan `postgres:16-alpine` di GitHub Actions, mengeksekusi `alembic upgrade head` (termasuk migrasi `0001` dan usulan `0002`), menjalankan `pipelines/seed_app_db.py`, lalu mengeksekusi seluruh `pytest -v` langsung terhadap `DATABASE_URL=postgresql+psycopg://...`.

---

## 3.6.4 Protokol Benchmark Performa (`TC-10` dan `TC-11`)

| Endpoint / Alur | Target Proposal (`NFR-01`, `NFR-02`) | Pengukuran Lokal Saat Ini | Status | Rencana Optimasi |
| :--- | :--- | :--- | :--- | :--- |
| `GET /api/v1/hexgrid` (2.262 sel H3) | `< 100 ms` | `109,96 ms` (*warm local*) | Belum memenuhi (`GAP-10`) | Ganti instansiasi 2.262 objek Pydantic per permintaan dengan serialisasi langsung berbasis `ORJSONResponse` dan cache skor per kombinasi `(profile, anchors, filters)`. |
| `GET /api/v1/inspect/{h3_id}` | `< 100 ms` | `29,52 ms` (*warm local*) | Memenuhi | Pertahankan cache *in-memory* `SpatialService._cells_by_id` dan `_bottlenecks_cache`. |
| `POST /api/v1/search/nl` (Fallback) | `< 3.000 ms` | `70,06 ms` (rata-rata 35 prompt) | Memenuhi | Hilangkan pemanggilan ganda `get_hexgrid()` di `nl_search.py` agar latensi makin rendah. |
| `POST /api/v1/search/nl` (LLM API Riil) | `< 3.000 ms` | Belum diukur (`GAP-01`) | Terjadwal | Ukur latensi p50 dan p95 pada 35-50 prompt memakai Gemini/OpenAI API dengan batas *timeout* 2,5 detik sebelum *fallback*. |

**Protokol Eksekusi Benchmark**: Setiap endpoint diuji dengan 5 permintaan *warm-up* diikuti 30 permintaan terukur secara berurutan pada lingkungan lokal, mencatat nilai minimum, median (p50), persentil ke-95 (p95), dan rata-rata.

---

## 3.6.5 Protokol Evaluasi Natural Language Query dan LLM (`TC-12`)

Evaluasi modul pencarian bahasa alami dijalankan menggunakan skrip `pipelines/eval_nl_search.py` dengan korpus **35 hingga 50 prompt uji** berbahasa Indonesia yang terbagi ke dalam empat kategori:

1. **Prompt Slot Tunggal (10 prompt)**: misal pencarian jenis properti saja atau lokasi *anchor* tunggal.
2. **Prompt Multi-Syarat (15-20 prompt)**: kombinasi 1-2 *anchor*, radius (km), luas tanah minimum (m2), batas harga (juta/miliar), jenis transaksi, dan syarat aman banjir.
3. **Prompt Zero-Match & Constraint Relaxation (10-15 prompt)**: syarat sengaja dibuat sangat ketat agar memicu relaksasi kendala bertahap dan memverifikasi kejelasan `relaxation_reason`.
4. **Prompt Tidak Baku / Anchor Tidak Dikenal (5 prompt)**: bahasa sehari-hari, singkatan lokal (`UNS`, `UMS`, `SMA 1`, `Moewardi`), atau nama tempat di luar daftar terverifikasi.

**Metrik dan Perbandingan Dua Mode (`GAP-01`)**:
- **Baseline Fallback Saat Ini** (`data/processed/nl_eval_report.json`): 35 prompt, akurasi slot `109/109 (100%)`, *hallucinated listing* `0/112 (0%)`, 16 *relaxed queries*, rata-rata latensi `70,06 ms` pada `deterministic_fallback`.
- **Evaluasi Komparatif Mode LLM API Riil**: Setelah menghapus pemotongan daftar *anchor* (`landmarks[:24]` -> seluruh 32+ *anchor* terverifikasi), jalankan ulang korpus yang sama memakai `GEMINI_API_KEY` atau `OPENAI_API_KEY` aktif (`llm_structured`).
- **Kriteria Keberhasilan (`NFR-03`)**: Akurasi ekstraksi *intent* dan *slot* `>= 85%`, tingkat *hallucinated listing* wajib `0%` (100% ID *listing* terverifikasi ada pada `property_listings` berstatus `approved`), serta *fallback* otomatis aktif saat koneksi API diputus.

---

## 3.6.6 Daftar Periksa Verifikasi Lapangan Solo Raya (`TC-14`)

Untuk memenuhi `NFR-10` dan menutup `GAP-07`, dilakukan audit verifikasi lapangan langsung terhadap **15 hingga 20 titik *anchor* dan sampel sel kawasan** yang tersebar proporsional di 4 wilayah administratif:
- **Kota Surakarta (7-8 titik)**: misal UNS Kentingan, RSUD Dr. Moewardi, Stasiun Solo Balapan, SMA N 1 Surakarta, Perlintasan KA Pasar Nongko, kawasan Jebres, dan Laweyan.
- **Kabupaten Sukoharjo (4-5 titik)**: misal UMS Pabelan, Simpang Tugu Kartasura, Solo Baru (Grogol), dan Baki.
- **Kabupaten Karanganyar (3-4 titik)**: misal Flyover Palur, Colomadu, dan Jaten.
- **Kabupaten Boyolali (2-3 titik)**: misal Bandara Adi Soemarmo (Ngemplak) dan perbatasan utara Surakarta.

| No | Aspek Audit Lapangan | Parameter yang Diverifikasi | Bukti Dokumentasi |
| :---: | :--- | :--- | :--- |
| 1 | Akurasi Koordinat *Anchor* | Deviasi titik GPS lapangan terhadap `lat`/`lon` di `anchor_landmarks` (`<= 50 m`). | Tangkap koordinat GPS & foto papan nama lokasi. |
| 2 | Akses & Lebar Jalan | Kesesuaian `road_access_score` (akses mobil simpangan vs gang sempit). | Foto lebar jalan lingkungan di sel H3 sampel. |
| 3 | Indikator Risiko Banjir | Kesesuaian `flood_risk_level` dengan kondisi drainase, elevasi, dan jarak sungai. | Catatan observasi drainase & wawancara warga singkat. |
| 4 | Simpul Macet & Perlintasan KA | Keberadaan dan dampak antrean pada 7 titik `bottleneck_points`. | Catatan waktu observasi & foto simpul lalu lintas. |

---

## 3.6.7 Instrumen UAT dan Kuesioner System Usability Scale / SUS (`TC-15`)

Pengujian penerimaan pengguna (*User Acceptance Testing*) dilaksanakan terhadap **10 hingga 20 responden** yang merepresentasikan pencari hunian/pendatang baru di Solo Raya serta simulasi peran agen properti (selaras dengan ketentuan proposal yang tidak menjanjikan wawancara agen properti riil).

### 1. Skenario Tugas UAT (Durasi 15 Menit per Responden)

1. **Tugas 1 (Orientasi Anchor-First)**: Pilih profil pendatang dan tetapkan 2 titik tujuan harian, lalu temukan Top-3 kawasan rekomendasi yang aman banjir.
2. **Tugas 2 (Natural Language Query)**: Jalankan 1 pencarian kalimat bebas berbahasa Indonesia dan jelaskan arti hasil atau banner relaksasi kendala yang tampil.
3. **Tugas 3 (Area Insight & Komparasi)**: Inspeksi 2 sel H3 berbeda, tinjau waterfall 5 pilar serta peringatan hambatan rute, lalu bandingkan keduanya di `CompareModal`.
4. **Tugas 4 (Simulasi Peran Agen)**: Login sebagai akun demo agen, unggah 1 data sampel properti di peta, lalu ubah status ketersediaannya.

### 2. Kuesioner 10 Butir SUS (Skala Likert 1 = Sangat Tidak Setuju hingga 5 = Sangat Setuju)

| No | Pernyataan Kuesioner SUS (Bahasa Indonesia) | Polaritas |
| :---: | :--- | :---: |
| 1 | Saya rasa saya akan sering menggunakan sistem TerasSolo ini untuk mencari kawasan hunian. | Positif (Ganjil) |
| 2 | Saya merasa sistem ini terlalu rumit padahal seharusnya bisa lebih sederhana. | Negatif (Genap) |
| 3 | Saya merasa sistem TerasSolo mudah digunakan. | Positif (Ganjil) |
| 4 | Saya rasa saya membutuhkan bantuan orang teknis agar dapat menggunakan sistem ini. | Negatif (Genap) |
| 5 | Saya merasa berbagai fitur dalam sistem ini terintegrasi dengan baik. | Positif (Ganjil) |
| 6 | Saya rasa terlalu banyak ketidakkonsistenan dalam sistem ini. | Negatif (Genap) |
| 7 | Saya membayangkan sebagian besar orang akan cepat belajar menggunakan sistem ini. | Positif (Ganjil) |
| 8 | Saya merasa sistem ini sangat merepotkan untuk digunakan. | Negatif (Genap) |
| 9 | Saya merasa sangat percaya diri saat menggunakan sistem ini. | Positif (Ganjil) |
| 10 | Saya perlu mempelajari banyak hal terlebih dahulu sebelum dapat menggunakan sistem ini. | Negatif (Genap) |

### 3. Perhitungan Skor SUS (Persamaan 3.2) dan Kriteria Kelulusan

Skor SUS setiap responden dihitung menggunakan rumus baku Brooke (1996) pada **Persamaan (3.2)**:

$$\text{SUS} = 2{,}5 \times \left[ \sum_{i \in \{1,3,5,7,9\}} (x_i - 1) + \sum_{j \in \{2,4,6,8,10\}} (5 - x_j) \right]$$

dengan $x_i$ adalah nilai skala Likert (1-5) untuk butir ganjil dan $x_j$ adalah nilai skala Likert untuk butir genap. Sistem dinyatakan lulus kriteria *usability* (`NFR-07`, `TC-15`) apabila **rata-rata skor SUS seluruh responden mencapai `>= 68`** (kategori *Above Average / Acceptable*).
