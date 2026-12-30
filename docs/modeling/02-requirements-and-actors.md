# BAB II ANALISIS KEBUTUHAN SISTEM

Bab ini menguraikan hasil analisis kebutuhan sistem **TerasSolo** sebagai landasan perancangan arsitektur, basis data, diagram UML, antarmuka pengguna, dan rencana pengujian. Seluruh kode entitas (`BP`, `ACT`, `FR`, `NFR`, `UC`) mengacu langsung pada *Canonical System Knowledge Graph* ([knowledge-graph.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/knowledge-graph.json)).

---

## 2.1 Analisis Sistem Berjalan dan Identifikasi Masalah

### 2.1.1 Gambaran Kondisi Berjalan (*As-Is*)

Pendatang baru yang pindah bekerja atau berkuliah di wilayah aglomerasi Solo Raya (Kota Surakarta, Kabupaten Sukoharjo, Kabupaten Karanganyar, dan Kabupaten Boyolali) umumnya belum memiliki peta mental wilayah (*awareness space*). Dalam kondisi berjalan saat ini, pencarian rumah tapak, kontrakan, tanah kavling, maupun kos dilakukan secara terfragmentasi melalui tiga saluran:

1. **Portal iklan properti konvensional** (seperti Rumah123 dan Lamudi) yang bertumpu pada filter nama kecamatan atau kelurahan administratif. Pendekatan ini menyulitkan pendatang karena tidak menggambarkan waktu tempuh riil menuju titik tujuan harian (*anchor point*) dan sering melewatkan kawasan sekitar perbatasan Kota Surakarta (seperti Colomadu, Solo Baru, Kartasura, dan Ngemplak) yang justru lebih dekat serta tenang.
2. **Aplikasi peta umum** (seperti Google Maps) yang unggul untuk navigasi rute dan pencarian *point of interest* (POI), tetapi tidak menyediakan skor kelayakan hunian multi-kriteria, peringatan risiko banjir historis, rasio jalan sempit untuk akses mobil, maupun daftar iklan properti terkurasi.
3. **Media sosial dan forum lokal** yang memuat pengalaman warga secara tercecer, subjektif, sulit dibandingkan secara konsisten, serta sering menampilkan iklan properti yang status ketersediaannya sudah kedaluwarsa (terjual atau tersewa).

Berdasarkan identifikasi masalah tersebut, sistem usulan (**To-Be**) **TerasSolo** dirancang untuk menyatukan pendekatan *anchor-first*, analitik geospasial grid heksagonal Uber H3 Resolusi 9 (2.262 sel), skor kecocokan aditif lima pilar (Persamaan 3.1), klasterisasi karakter kawasan *K-Means*, *natural language query* berbasis *Large Language Model* (LLM) deterministik dengan *constraint relaxation*, serta sistem manajemen *listing* properti *multi-role* (`user`, `agent`, `admin`).

### 2.1.2 Perbandingan Proses Bisnis *As-Is* vs. *To-Be*

Tabel 2.1 merangkum transformasi delapan proses bisnis utama (`BP-01` hingga `BP-08`) dari kondisi berjalan (*As-Is*) menuju rancangan sistem **TerasSolo** (*To-Be*).

**Tabel 2.1 Perbandingan Proses Bisnis Berjalan (*As-Is*) dan Usulan (*To-Be*) TerasSolo**

| ID Proses | Nama Proses Bisnis | Kondisi Berjalan (*As-Is*) | Rancangan Sistem Usulan (*To-Be*) | Aktor Terlibat |
| :--- | :--- | :--- | :--- | :--- |
| `BP-01` | Eksplorasi Kawasan Berbasis Titik Tujuan (*Anchor-First*) | Pengguna memilih nama kecamatan secara manual pada portal properti tanpa mengetahui jarak tempuh nyata ke kampus/kantor dan cenderung melewatkan kawasan sekitar perbatasan Kota Surakarta. | Pengguna memilih 1 dari 3 profil pendatang (`keluarga_muda`, `pekerja_muda`, `perantau_awal`) dan 1-4 titik *anchor* terverifikasi; sistem menghitung skor kecocokan aditif 5 pilar pada 2.262 sel H3 Res-9 secara *real-time* beserta Top-5 rekomendasi. | `ACT-01`, `ACT-02` |
| `BP-02` | Pencarian Bahasa Alami & Relaksasi Kendala (*NL Query*) | Pencari hunian harus menerjemahkan kriteria sehari-hari ke banyak filter kaku; jika kombinasi syarat tidak cocok, sistem menampilkan halaman kosong tanpa arahan alternatif. | Pengguna mengetik kebutuhan dalam kalimat bebas Bahasa Indonesia; LLM (atau *fallback parser* deterministik) menerjemahkannya ke JSON tervalidasi Pydantic, mengeksekusi *query* deterministik bebas halusinasi, dan melonggarkan kendala bertahap dengan alasan transparan bila *exact match* kosong. | `ACT-01`, `ACT-02`, `ACT-05` |
| `BP-03` | Inspeksi Profil Kawasan & Hambatan Rute (*Area Insight*) | Iklan properti hanya menampilkan foto interior tanpa indikator objektif risiko banjir, lebar jalan masuk mobil, maupun antrean harian di perlintasan sebidang kereta api. | Klik sel H3 membuka panel *Area Insight* berisi *waterfall* 5 pilar (Persamaan 3.1), peringatan 7 simpul macet/perlintasan sebidang KA (seperti Perlintasan KA Pasar Nongko, Simpang Tugu Kartasura, Flyover Palur), rekomendasi alternatif lebih nyaman radius 1,5 km, POI terdekat, dan ringkasan harga pasar lokal. | `ACT-01`, `ACT-02` |
| `BP-04` | Komparasi Multi-Zona, Checklist Survei, & Kontak Agen | Calon penghuni menyalin tautan iklan dan catatan lingkungan secara manual ke aplikasi pesan atau catatan pribadi sehingga sulit membandingkan kandidat secara adil sebelum survei fisik. | Pengguna membandingkan hingga 3 kandidat kawasan berdampingan, meninjau *checklist* survei lapangan kontekstual, mengekspor ringkasan survei, serta menghubungi agen langsung dengan pencatatan *lead click* terstruktur. | `ACT-01`, `ACT-02` |
| `BP-05` | Registrasi, Autentikasi JWT, & Otorisasi *Multi-Role* | Pengelolaan iklan tanpa pemisahan peran membuka peluang duplikasi, manipulasi data lintas agen, serta lemahnya perlindungan akun pengguna. | Registrasi publik terbatas untuk peran `user` dan `agent`, autentikasi menggunakan *hash* Argon2id dan JWT HS256 (*access token* + *HttpOnly refresh cookie*), serta isolasi RBAC ketat antarperan. | `ACT-01`, `ACT-02`, `ACT-03`, `ACT-04` |
| `BP-06` | Siklus Hidup *Listing* Properti Agen | Agen memublikasikan iklan secara manual di berbagai grup/portal tanpa profil lingkungan otomatis dan kerap lupa memperbarui status ketika unit sudah terjual atau tersewa. | Agen mengelola CRUD *listing* miliknya sendiri dengan pemetaan koordinat otomatis (*auto-snap*) ke sel H3 Res-9, memperbarui status `tersedia`/`terjual`/`tersewa`, serta memantau metrik *lead click* dan status moderasi. | `ACT-03`, `ACT-04` |
| `BP-07` | Moderasi *Listing* & Kurasi Titik *Anchor* | Iklan tidak melalui pemeriksaan kelayakan dasar, sementara pencarian lokasi memakai *geocoding* mentah yang sering meleset dari posisi sekolah, kampus, atau rumah sakit sebenarnya. | Admin memoderasi antrean *listing* berstatus `pending` menjadi `approved` atau `rejected` disertai catatan moderasi, serta mengelola tabel `anchor_landmarks` terverifikasi untuk menghilangkan *geocoding noise*. | `ACT-04` |
| `BP-08` | Pipeline ETL Spasial & Klasterisasi *K-Means* | Dataset geospasial dari sumber terbuka dan geoportal memiliki skema berbeda, POI ganda, dan unit batas administratif tidak seragam. | Pipeline *offline* menggabungkan 7 sumber data terbuka/resmi, mendeduplikasi 25.333 POI, mengagregasi ke 2.262 sel H3 Res-9, menjalankan *K-Means* (k=5) dengan evaluasi Silhouette dan Davies-Bouldin, lalu membangun DuckDB *read-only*. | `ACT-04`, `ACT-06` |

---

## 2.2 Identifikasi Aktor dan Matriks Hak Akses (*Multi-Role RBAC*)

### 2.2.1 Daftar Aktor dan Sistem Eksternal

Sistem TerasSolo berinteraksi dengan empat kelompok pengguna manusia dan dua sistem eksternal sebagaimana dirinci pada Tabel 2.2.

**Tabel 2.2 Identifikasi Aktor Pengguna dan Sistem Eksternal TerasSolo**

| ID Aktor | Nama Aktor / Sistem | Kategori | Peran Sistem (`role`) | Deskripsi Tanggung Jawab dan Karakteristik |
| :--- | :--- | :--- | :--- | :--- |
| `ACT-01` | Pencari Hunian Publik (*Guest*) | Pengguna Manusia | `guest` (tanpa login) | Pendatang baru atau masyarakat umum yang langsung mengeksplorasi peta heksagonal H3, memilih 1-4 titik *anchor*, menjalankan *natural language query*, menginspeksi *Area Insight*, membandingkan 3 kawasan, dan mengklik kontak agen tanpa kewajiban registrasi. |
| `ACT-02` | Pencari Hunian Terdaftar (*User*) | Pengguna Manusia | `user` | Pengguna terautentikasi JWT yang memiliki seluruh hak akses `ACT-01`, dengan aktivitas klik kontak agen tercatat tertaut pada `user_id` serta siap mendukung penyimpanan sesi komparasi kawasan. |
| `ACT-03` | Agen Properti (*Agent*) | Pengguna Manusia | `agent` | Pemilik atau pengelola properti terautentikasi JWT yang mendaftarkan, mengubah, memperbarui status ketersediaan (`tersedia`/`terjual`/`tersewa`), dan menghapus *listing* miliknya sendiri serta memantau performa *lead click*. |
| `ACT-04` | Administrator (*Admin*) | Pengguna Manusia | `admin` | Pengelola sistem dengan hak akses tertinggi untuk memoderasi seluruh antrean *listing* (`approved`/`rejected`), mengkurasi titik *anchor* terverifikasi (`anchor_landmarks`), dan memperbarui basis data spasial DuckDB. |
| `ACT-05` | Layanan Eksternal LLM API | Sistem Eksternal | `external_llm` | API *Large Language Model* (OpenAI-compatible atau Gemini) yang dipanggil backend untuk menerjemahkan teks kebutuhan pengguna ke JSON terstruktur `ParsedSpatialQuery`; dilengkapi mekanisme *fallback* lokal bila terjadi gangguan. |
| `ACT-06` | Sumber Data Geospasial & Regulasi | Sistem Eksternal | `external_geodata` | Penyedia data *open source* dan resmi pemerintah (Overture Maps, Foursquare OS, OSM Overpass, Geoportal WFS Surakarta & BPBD, WorldPop 2025, VIIRS NTL 2025, Perwali Surakarta No. 24 Tahun 2024) bagi pipeline ETL *offline*. |

### 2.2.2 Matriks Hak Akses Berbasis Peran (*RBAC Permission Matrix*)

Pemisahan kewenangan antarperan ditegakkan pada lapisan middleware autentikasi FastAPI (`backend/auth.py`) untuk mencegah kebocoran akses maupun modifikasi data lintas kepemilikan.

**Tabel 2.3 Matriks Izin Operasi *Multi-Role* TerasSolo**

| Kapabilitas / Sumber Daya | `ACT-01` (Guest) | `ACT-02` (User) | `ACT-03` (Agent) | `ACT-04` (Admin) | Mekanisme Pengamanan |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Eksplorasi peta H3, *Area Insight*, alternatif 1,5 km, komparasi | Ya | Ya | Ya | Ya | Endpoint publik *read-only* |
| Pencarian *Natural Language Query* & *constraint relaxation* | Ya | Ya | Ya | Ya | Validasi Pydantic + *query* deterministik |
| Melihat daftar *listing* publik (`approved` & `tersedia`) | Ya | Ya | Ya | Ya | Filter wajib di *query* SQL |
| Klik kontak agen (*lead click tracking*) | Ya (anonim) | Ya (`user_id`) | Ya (`user_id`) | Ya (`user_id`) | `get_optional_user`, cek `approved` |
| Registrasi akun (`user` atau `agent`) & login | Ya | Ya | Ya | Ya | Tolak self-register `admin` (HTTP 422) |
| Lihat profil sesi aktif (`GET /api/v1/auth/me`) | Tidak | Ya | Ya | Ya | Wajib JWT *access token* (HTTP 401) |
| Tambah *listing* baru (`POST /api/v1/agent/listings`) | Tidak | Tidak | Ya (`pending`) | Ya (`approved`) | `require_roles("agent", "admin")` |
| Lihat / ubah / hapus *listing* milik sendiri | Tidak | Tidak | Ya (milik sendiri) | Ya (semua) | Cek `listing.agent_id == user.id` (HTTP 403) |
| Ubah status `tersedia` / `terjual` / `tersewa` | Tidak | Tidak | Ya (milik sendiri) | Ya (semua) | Isolasi kepemilikan agen |
| Moderasi *listing* (`approved` / `rejected` + catatan) | Tidak | Tidak | Tidak | Ya | `require_roles("admin")` (HTTP 403) |
| Kelola titik *anchor* terverifikasi (`anchor_landmarks`) | Tidak | Tidak | Tidak | Ya | `require_roles("admin")` (HTTP 403) |

---

## 2.3 Spesifikasi Kebutuhan Sistem

### 2.3.1 Kebutuhan Fungsional (`FR-01` s.d. `FR-22`)

Kebutuhan fungsional disusun menggunakan skala prioritas MoSCoW (*Must*, *Should*) serta kriteria penerimaan (*Acceptance Criteria*) yang dapat diuji secara objektif. Perhitungan skor pada `FR-04` mengacu langsung pada lima pilar evaluasi (*akses ke titik tujuan*, *ketenangan lingkungan dan lebar jalan*, *kelengkapan fasilitas harian*, *keamanan banjir*, dan *keterjangkauan biaya kawasan*) melalui Persamaan (3.1):

$$S = 50 + \sum_{k=1}^{5} w_k (s_k - 50)$$

**Tabel 2.4 Daftar Kebutuhan Fungsional Sistem TerasSolo**

| ID | Nama Kebutuhan | Proses Bisnis | Prioritas | Deskripsi Fungsional | Kriteria Penerimaan (*Acceptance Criteria*) |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `FR-01` | Pemilihan Profil Pendatang & Multi-Anchor (1-4 Titik) | `BP-01` | Must | Pengguna memilih satu dari tiga profil (`keluarga_muda`, `pekerja_muda`, `perantau_awal`) dan menetapkan 1 hingga 4 titik *anchor*. | `GET /api/v1/profiles` mengembalikan 3 profil (total bobot = 1,0); `GET /api/v1/hexgrid` menerima 1-4 *anchor* dan menolak >4 *anchor* dengan HTTP 422. |
| `FR-02` | Visualisasi Peta H3 & Filter Kawasan/Banjir | `BP-01` | Must | Menampilkan 2.262 sel H3 Res-9 Solo Raya beserta koridor jalan utama, batas wilayah, filter area (`all`/`kota`/`penyangga`), dan filter banjir (`all`/`aman`/`waspada`). | Seluruh sel terender dengan kode warna skor kecocokan serta Top-5 rekomendasi; pergantian filter selesai < 100 ms pada *local environment*. |
| `FR-03` | Pencarian *Autocomplete* Titik *Anchor*, Zona, & POI | `BP-01` | Must | Pencarian cepat berbasis nama dan alias titik *anchor* terverifikasi sebelum *fallback* ke zona dan POI DuckDB. | `GET /api/v1/search` memprioritaskan `anchor_landmarks` terverifikasi dan mengembalikan daftar hasil terdeduplikasi beserta koordinat dan `h3_id`. |
| `FR-04` | Perhitungan Skor Kecocokan Aditif Lima Pilar | `BP-01` | Must | Menghitung skor kecocokan hunian (0-100) secara aditif berbasis lima pilar evaluasi sesuai Persamaan (3.1). | Nilai `base_score` (50) ditambah jumlah 5 `factor_contributions` sama dengan `fit_score` dalam toleransi pembulatan <= 0,2 poin. |
| `FR-05` | Penerjemahan *Natural Language Query* via LLM | `BP-02` | Must | Mengirim kalimat bebas pengguna ke LLM API berformat *structured JSON* untuk mengekstrak parameter `ParsedSpatialQuery`. | LLM hanya menghasilkan parameter filter JSON tanpa menghasilkan daftar properti/koordinat bebas; `parser_mode` tercatat sebagai `llm_structured` saat API aktif. |
| `FR-06` | Validasi Pydantic & *Fallback Parser* Deterministik | `BP-02` | Must | Memvalidasi setiap keluaran parser dengan Pydantic v2 dan beralih otomatis ke parser deterministik saat API LLM gagal atau *timeout*. | `POST /api/v1/search/nl` selalu mengembalikan respons valid tanpa HTTP 500 meskipun kredensial LLM tidak tersedia atau *timeout*. |
| `FR-07` | Eksekusi Deterministik & *Constraint Relaxation* | `BP-02` | Must | Mengeksekusi filter secara deterministik ke PostgreSQL dan DuckDB; bila *exact match* = 0, melonggarkan kendala bertahap dengan alasan transparan. | 0% *hallucinated listing* (seluruh hasil berasal dari tabel `property_listings` berstatus `approved`); bila relaksasi berjalan, `relaxed=true` disertai `relaxation_steps` dan `relaxation_reason`. |
| `FR-08` | Inspeksi *Area Insight* Lengkap | `BP-03` | Must | Menampilkan *waterfall* 5 pilar, jarak ke tiap *anchor*, profil banjir, jarak sungai, rasio RDTR, kelas NSR Perwali, demografi WorldPop, VIIRS NTL, dan POI terdekat. | `GET /api/v1/inspect/{h3_id}` mengembalikan objek `InspectResponse` lengkap berisi 5 kontribusi pilar dan daftar `nearby_amenities` terurut jarak. |
| `FR-09` | Deteksi 7 Simpul Macet & Perlintasan Sebidang KA | `BP-03` | Must | Mendeteksi irisan rute harian dari sel ke titik *anchor* terhadap 7 simpul kemacetan/perlintasan KA Solo Raya (termasuk Pasar Nongko, Tugu Kartasura, Flyover Palur). | `bottleneck_warnings` menampilkan daftar simpul yang berdekatan dengan segmen rute beserta jarak (meter) dan catatan peringatan harian. |
| `FR-10` | Rekomendasi Alternatif Kawasan Radius 1,5 km | `BP-03` | Must | Menyarankan sel alternatif dengan skor lebih tinggi atau risiko banjir lebih rendah dalam radius geser yang dipilih (default 1.500 m). | `POST /api/v1/alternatives` mengembalikan `origin`, `recommended_shift`, `shift_distance_m <= max_shift_meters`, `fit_gain`, dan `top_deltas`. |
| `FR-11` | Ringkasan Pasar Lokal & *Listing* Aktif per Kawasan | `BP-03` | Must | Menampilkan daftar *listing* `approved` & `tersedia` di sekitar sel H3 beserta median harga jual, sewa tahunan/bulanan, dan median harga per m2. | `GET /api/v1/listings/area-summary/{h3_id}` hanya menghitung *listing* `approved` & `tersedia` dalam `radius_km` dan menyajikan nilai median akurat. |
| `FR-12` | Komparasi Multi-Zona Berdampingan (Maks. 3 Zona) | `BP-04` | Should | Membandingkan hingga 3 kandidat kawasan secara berdampingan pada seluruh 5 pilar, risiko banjir, lebar jalan, biaya, dan arketipe kawasan. | `CompareModal` menampilkan matriks perbandingan 2-3 sel secara simultan dengan penandaan skor terbaik tiap indikator. |
| `FR-13` | *Checklist* Survei Lapangan & Ekspor Ringkasan | `BP-04` | Should | Menyajikan daftar periksa survei lapangan kontekstual (`wajib`/`disarankan`) sesuai profil risiko sel serta fitur ekspor ringkasan survei. | `survey_checklist` selalu terisi berdasarkan kondisi sel; teks ringkasan siap salin/kirim ke WhatsApp untuk persiapan survei fisik. |
| `FR-14` | Pelacakan Klik Kontak Agen (*Lead Click Tracking*) | `BP-04` | Must | Mencatat setiap klik tombol kontak agen pada tabel `lead_clicks` dan meneruskan tautan kontak agen langsung tanpa fitur transaksi pembayaran. | `POST /api/v1/listings/{id}/lead-click` menambah baris pada `lead_clicks`, mengembalikan `total_clicks` terbaru, dan menolak *listing* non-`approved` (HTTP 404). |
| `FR-15` | Registrasi Publik (`user`/`agent`), Login, & Sesi JWT | `BP-05` | Must | Pendaftaran akun publik untuk peran `user`/`agent`, login Argon2id + JWT HS256 + *HttpOnly refresh cookie*, ambil profil `/auth/me`, dan logout. | Email duplikat ditolak HTTP 409, self-register `admin` ditolak HTTP 422, kredensial salah ditolak HTTP 401, logout menghapus cookie sesi. |
| `FR-16` | Otorisasi RBAC *Multi-Role* & Isolasi Kepemilikan | `BP-05` | Must | Menegakkan batas akses endpoint lintas peran dan memastikan agen hanya dapat mengelola *listing* miliknya sendiri. | Tanpa token menghasilkan HTTP 401; peran `user` pada endpoint agen/admin atau agen mengakses *listing* agen lain ditolak HTTP 403. |
| `FR-17` | Manajemen CRUD *Listing* Agen + *Auto-Snap* H3 Res-9 | `BP-06` | Must | Agen dapat menambah, melihat, mengubah, dan menghapus *listing* (rumah, kontrakan, tanah, kos) dengan pemetaan koordinat otomatis ke sel H3 Res-9 terdekat. | Endpoint `/api/v1/agent/listings` memvalidasi koordinat Solo Raya, mengisi `h3_id` otomatis, dan menetapkan `moderation_status='pending'` bagi agen. |
| `FR-18` | Pembaruan Status Ketersediaan & Pantauan *Lead* | `BP-06` | Must | Agen mengubah status `tersedia`/`terjual`/`tersewa` dan memantau jumlah *lead click* serta catatan moderasi pada dashboard agen. | *Listing* berstatus `terjual`/`tersewa` otomatis tersembunyi dari pencarian publik default; `lead_clicks_count` sinkron dengan tabel `lead_clicks`. |
| `FR-19` | Moderasi Antrean *Listing* oleh Admin | `BP-07` | Must | Admin meninjau daftar *listing* dengan prioritas status `pending`, lalu menyetujui (`approved`) atau menolak (`rejected`) beserta catatan. | `GET /api/v1/admin/listings` menempatkan `pending` di urutan teratas; `PATCH /api/v1/admin/listings/{id}/moderate` langsung memperbarui visibilitas publik. |
| `FR-20` | Kurasi Titik *Anchor* Terverifikasi oleh Admin | `BP-07` | Must | Admin mengelola daftar titik *anchor* Solo Raya (`GET`/`POST`/`DELETE /api/v1/admin/anchors`) beserta alias dan *auto-snap* H3 Res-9. | Slug duplikat ditolak HTTP 409; *anchor* terverifikasi baru langsung tersedia pada `/api/v1/anchors`, `/api/v1/search`, dan `/api/v1/search/nl`. |
| `FR-21` | Transparansi Metodologi & Klasterisasi *K-Means* | `BP-08` | Should | Menampilkan penjelasan 5 pilar, bobot profil, 5 arketipe kawasan hasil *K-Means* (k=5), serta metrik Silhouette, Davies-Bouldin, dan Calinski-Harabasz. | `GET /api/v1/methodology` dan `MethodologyModal` menyajikan metrik klaster aktual dari tabel `cluster_metrics` DuckDB. |
| `FR-22` | Pipeline ETL Spasial *Offline* & Build DuckDB | `BP-08` | Must | Menggabungkan 7 sumber data geospasial, mendeduplikasi 25.333 POI, mengagregasi 2.262 sel H3 Res-9, menjalankan *K-Means*, dan membangun `terassolo.duckdb`. | Eksekusi `pipelines/build_terassolo_db.py` menghasilkan 7 tabel DuckDB utuh dan lulus seluruh pengujian invarian pada `tests/test_pipeline_invariants.py`. |

### 2.3.2 Kebutuhan Non-Fungsional (`NFR-01` s.d. `NFR-10`)

Kebutuhan non-fungsional menetapkan standar kualitas terukur yang selaras dengan indikator keberhasilan pada Bab 1.7 dan Tabel 3.3 Proposal Tugas Akhir, termasuk evaluasi *usability* berbasis *System Usability Scale* (SUS) sesuai Persamaan (3.2):

$$\text{SUS} = 2{,}5 \cdot \left[ \sum_{m \in \text{ganjil}} (r_m - 1) + \sum_{m \in \text{genap}} (5 - r_m) \right]$$

**Tabel 2.5 Daftar Kebutuhan Non-Fungsional Sistem TerasSolo**

| ID | Kategori | Nama Kebutuhan | Metrik Ukur | Target Penerimaan Terukur | Prioritas |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `NFR-01` | *Performance* | Latensi Peta Heksagonal & *Inspect* | Waktu respons API lokal | `< 100 ms` untuk `GET /api/v1/hexgrid` dan `GET /api/v1/inspect/{h3_id}` pada *local environment*. | Must |
| `NFR-02` | *Performance* | Latensi *End-to-End* NL Query | Waktu respons *end-to-end* | `< 3.000 ms` (3 detik) untuk `POST /api/v1/search/nl` baik pada mode LLM API maupun *fallback*. | Must |
| `NFR-03` | *Accuracy* | Akurasi Parsing LLM & Anti-Halusinasi | *Intent & slot accuracy*, *hallucination rate* | Akurasi parsing `>= 85%` pada 30-50 prompt uji dengan `0%` *hallucinated listing*. | Must |
| `NFR-04` | *Security* | Keamanan Autentikasi & Isolasi RBAC | Kriptografi & uji isolasi akses | Hash Argon2id, JWT HS256 (*access* 60 menit, *HttpOnly refresh cookie* 14 hari), `JWT_SECRET >= 32` karakter wajib di produksi, 0 celah lintas peran. | Must |
| `NFR-05` | *Compliance* | Kepatuhan UU PDP & Etika AI | Audit regulasi & data | Patuh UU No. 27 Tahun 2022 (tanpa *scraping* PII pihak ketiga, 100-150 data *listing* simulasi) dan Peraturan Rektor UNS No. 21 Tahun 2026. | Must |
| `NFR-06` | *Availability* | Degradasi Halus (*Graceful Degradation*) | Ketersediaan saat gangguan eksternal | *Fallback parser* deterministik aktif otomatis saat API LLM *timeout*/error; cache lokal tersedia saat WFS geoportal terganggu. | Must |
| `NFR-07` | *Usability* | *Usability* SUS & Aksesibilitas UI | Skor SUS (Persamaan 3.2) & WCAG AA | Skor rata-rata `SUS >= 68` dari 10-20 responden UAT; kontras WCAG AA, responsif desktop/mobile, serta `tabular-nums` pada angka metrik. | Must |
| `NFR-08` | *Explainability* | Transparansi Skor & Relaksasi Kendala | Kelengkapan penjelasan output | 100% inspeksi menampilkan dekomposisi 5 pilar (Persamaan 3.1) dan 100% *query* terelaksasi menyertakan alasan perubahan syarat secara eksplisit. | Must |
| `NFR-09` | *Maintainability* | Pemisahan Storage & Otomasi Pengujian | Arsitektur & cakupan uji otomatis | Pemisahan DuckDB *read-only* dan PostgreSQL 16 (Alembic), validasi Pydantic v2, serta *automated test* `pytest`, `Vitest`, dan GitHub Actions CI. | Should |
| `NFR-10` | *Data Integrity* | Integritas Spasial & Validasi Lapangan | Invarian H3/POI & audit lapangan | 2.262 sel H3 Res-9 seragam, 25.333 POI ter-deduplikasi, dan verifikasi lapangan langsung pada 15-20 titik *anchor* beserta sampel profil kawasan. | Must |

---

## 2.4 Validasi Ruang Lingkup dan Batasan Kebutuhan

Selaras dengan Bab 1.5 Proposal Tugas Akhir, analisis kebutuhan di atas menetapkan batasan operasional berikut agar implementasi tetap terukur:

1. **Cakupan Data Resmi vs. Proksi Wilayah:** Layer resmi RDTR, halte BST, dan acuan Nilai Sewa Reklame (NSR) berdasarkan Perwali Surakarta No. 24 Tahun 2024 hanya tersedia penuh pada 469 sel Kota Surakarta. Pada 1.793 sel kabupaten sekitar (Sukoharjo, Karanganyar, Boyolali), sistem memanfaatkan proksi data geospasial terbuka yang seragam.
2. **Data *Listing* Simulasi dan Batas Interaksi:** Seluruh mekanisme CRUD, moderasi, dan RBAC *multi-role* dibangun secara penuh, sedangkan populasi data properti pada tahap Tugas Akhir berupa 100 hingga 150 data *listing* simulasi (*dummy*) terkurasi (120 data ter-seed pada basis data aplikasi). Interaksi dibatasi hingga pencatatan klik kontak langsung menuju agen tanpa transaksi jual-beli, perjanjian sewa, maupun *payment gateway*.
3. **Ruang Lingkup di Luar Pengembangan:** Fitur monetisasi *freemium*/*pay-per-access* dan pelaporan kondisi lingkungan mikro berbasis komunitas (seperti frekuensi pemadaman listrik, kebisingan lokal, atau pembakaran sampah) ditetapkan di luar cakupan implementasi saat ini dan dicatat sebagai pengembangan lanjutan.
