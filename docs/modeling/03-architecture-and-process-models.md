# BAB III.1 - III.3: Arsitektur Sistem, Pemodelan Proses, Struktur, dan Interaksi

Dokumen ini menyajikan perancangan arsitektur, pemodelan proses bisnis, pemodelan struktur kelas, serta interaksi layanan untuk sistem **TerasSolo** (*Sistem Rekomendasi Hunian dan Intelijen Kawasan Berbasis Natural Language Query, Data Geospasial, dan Arsitektur Multi-Role di Wilayah Solo Raya*). Seluruh pengenal entitas, aktor, proses bisnis, kebutuhan fungsional, kebutuhan non-fungsional, *use case*, antarmuka pemrograman aplikasi (API), dan kesenjangan teknis mengacu langsung pada sumber kebenaran tunggal pada `knowledge-graph.json`.

---

## 3.1 Arsitektur Sistem dan Tumpukan Teknologi

TerasSolo dirancang menggunakan arsitektur empat lapis (*4-Layer Architecture*) yang memisahkan beban kerja analitik geospasial baca-saja (*read-only*) dari beban kerja transaksional *multi-role*. Pemisahan ini memastikan perhitungan skor kecocokan aditif lima pilar pada 2.262 sel Uber H3 Resolusi 9 berjalan cepat tanpa mengganggu konsistensi data akun pengguna, kurasi titik *anchor*, maupun siklus hidup moderasi *listing* properti.

### 3.1.1 Diagram Arsitektur Empat Lapis

```mermaid
flowchart TB
    subgraph L1["Layer 1: Client & Presentation (React 18 + TypeScript + Vite)"]
        direction LR
        UI1["UI-01 Landing Anchor-First"]
        UI2["UI-02 Map Workspace (MapLibre GL + Deck.gl)"]
        UI3["UI-03 Compare & Survey Export"]
        UI4["UI-04 Agent Portal"]
        UI5["UI-05 Admin Console"]
        UI6["UI-06 Auth & Methodology Modals"]
    end

    subgraph L2["Layer 2: Application & API Gateway (FastAPI + Pydantic v2)"]
        direction TB
        AUTH["AuthService & RBAC Middleware (Argon2id + JWT HS256)"]
        SPATIAL["SpatialService (Skor Aditif 5 Pilar, Bottleneck, Alternatif 1,5 km)"]
        NL["NLSearchService (LLM Structured JSON + Pydantic + Deterministic Fallback + Constraint Relaxation)"]
        ROUTERS["REST Routers API-01..API-27 (main, auth, listings, nl_search, admin)"]
        EXT_LLM["ACT-05 Layanan Eksternal LLM API (OpenAI-Compatible / Gemini API)"]
    end

    subgraph L3["Layer 3: Dual-Store Persistence"]
        direction LR
        DUCK["D1: DuckDB Spatial Read-Only (terassolo.duckdb: ENT-DUCK-01..07)"]
        PG["D2: PostgreSQL 16 Transactional + Alembic (ENT-PG-01..04 + Proposed ENT-PG-05..06)"]
    end

    subgraph L4["Layer 4: Offline Geospatial ETL Pipeline (Python)"]
        direction LR
        SRC["ACT-06 Sumber Geodata (Overture, Foursquare, OSM, Geoportal WFS & BPBD, WorldPop, VIIRS, Perwali NSR)"]
        ETL["Pipeline ETL & Deduplikasi (25.333 POI -> 2.262 Sel H3 Res-9)"]
        KM["Klasterisasi K-Means (k=5) & Validasi Invarian"]
    end

    UI1 --> ROUTERS
    UI2 --> ROUTERS
    UI3 --> ROUTERS
    UI4 --> ROUTERS
    UI5 --> ROUTERS
    UI6 --> ROUTERS

    ROUTERS --> AUTH
    ROUTERS --> SPATIAL
    ROUTERS --> NL

    NL -.->|"Structured JSON Request"| EXT_LLM
    EXT_LLM -.->|"ParsedSpatialQuery JSON"| NL

    AUTH --> PG
    ROUTERS --> PG
    NL --> PG
    NL --> SPATIAL
    SPATIAL --> DUCK

    SRC --> ETL
    ETL --> KM
    KM -->|"Build Read-Only Snapshot"| DUCK
```

### 3.1.2 Justifikasi Pemilihan Tumpukan Teknologi

| Lapisan | Teknologi Utama | Alasan Teknis & Kesesuaian Domain TerasSolo | Keterkaitan Kebutuhan |
| :--- | :--- | :--- | :--- |
| **Client & WebGIS** | React 18, TypeScript, Tailwind CSS, MapLibre GL JS, Deck.gl | Mendukung *rendering* WebGL untuk 2.262 poligon H3 Res-9, koridor jalan resmi (1.776 segmen), dan pin *listing* interaktif pada 60 FPS tanpa ketergantungan lisensi peta berbayar. | FR-01, FR-02, NFR-07 |
| **API & Validasi** | FastAPI (Python 3.11), Pydantic v2, Uvicorn | Kinerja tinggi untuk komputasi numerik dan validasi kontrak skema ketat pada setiap permintaan API maupun keluaran JSON dari LLM (*zero malformed payload*). | FR-05, FR-06, NFR-01, NFR-09 |
| **Keamanan & RBAC** | Argon2id (`argon2-cffi`), PyJWT (HS256), HttpOnly Cookie | Perlindungan kata sandi tahan serangan GPU/ASIC serta pemisahan hak akses *user*, *agent*, dan *admin* dengan pemeriksaan kepemilikan *listing* dan `token_version`. | FR-15, FR-16, NFR-04, NFR-05 |
| **Mesin Pencarian NL** | OpenAI-Compatible / Gemini API + Parser Deterministik | LLM dibatasi hanya sebagai penerjemah niat ke JSON terstruktur (`ParsedSpatialQuery`), bukan generator rekomendasi bebas. Fallback deterministik menjamin ketersediaan saat API eksternal terganggu. | FR-05, FR-06, FR-07, NFR-02, NFR-03, NFR-06 |
| **Analitik Spasial** | DuckDB (mode `read_only=True`), Uber H3 Res-9 | Basis data analitik kolom tersemat (*in-process*) yang mampu memuat 2.262 sel H3 dan 25.333 POI ke memori kerja dengan latensi inspeksi lokal 29,52 ms (target < 100 ms). | FR-04, FR-08, FR-22, NFR-01, NFR-09 |
| **Transaksional** | PostgreSQL 16 (lokal SQLite dev), SQLAlchemy 2.0, Alembic | Menjamin integritas ACID, *foreign key*, *check constraint* status moderasi/ketersediaan, dan evolusi skema terversi untuk akun, *anchor*, *listing*, dan *lead click*. | FR-14, FR-17..FR-20, NFR-09 |
| **ETL & Klasterisasi** | Python (`geopandas`, `h3`, `scikit-learn`, `duckdb`) | Mengintegrasikan 7 sumber geodata terbuka/resmi, deduplikasi POI lintas sumber, agregasi spasial H3 Res-9, dan klasterisasi *K-Means* (k=5) terukur secara offline. | FR-21, FR-22, NFR-10 |

---

## 3.2 Pemodelan Proses dan Alur Kerja

### 3.2.1 Diagram Use Case Sistem

Diagram *Use Case* berikut memetakan interaksi enam aktor (`ACT-01` hingga `ACT-06`) terhadap seluruh 19 *use case* (`UC-01` hingga `UC-19`) yang terbagi dalam delapan area proses bisnis (`BP-01` hingga `BP-08`).

```mermaid
flowchart LR
    ACT01(["ACT-01 Pencari Hunian Publik (Guest)"])
    ACT02(["ACT-02 Pencari Hunian Terdaftar (User)"])
    ACT03(["ACT-03 Agen Properti (Agent)"])
    ACT04(["ACT-04 Administrator (Admin)"])
    ACT05(["ACT-05 Layanan Eksternal LLM API"])
    ACT06(["ACT-06 Sumber Data Geospasial & Regulasi"])

    subgraph SYS["Batas Sistem TerasSolo"]
        subgraph G_BP1["BP-01 Eksplorasi Anchor-First"]
            UC01(("UC-01 Pilih Profil & 1-4 Anchor"))
            UC02(("UC-02 Jelajahi Peta H3 & Filter"))
            UC03(("UC-03 Cari Anchor/POI Autocomplete"))
        end
        subgraph G_BP2["BP-02 Natural Language Query"]
            UC04(("UC-04 Pencarian NL Query"))
            UC05(("UC-05 Relaksasi Kendala Transparan"))
        end
        subgraph G_BP3["BP-03 Inspeksi Area Insight"]
            UC06(("UC-06 Inspeksi 5 Pilar & Bottleneck"))
            UC07(("UC-07 Alternatif Kawasan <1,5 km"))
            UC08(("UC-08 Ringkasan Pasar & Listing"))
        end
        subgraph G_BP4["BP-04 Komparasi & Lead"]
            UC09(("UC-09 Komparasi 2-3 Zona"))
            UC10(("UC-10 Checklist & Ekspor Survei"))
            UC11(("UC-11 Kontak Agen & Lead Click"))
        end
        subgraph G_BP5["BP-05 Auth & RBAC"]
            UC12(("UC-12 Register, Login, Logout"))
            UC13(("UC-13 Validasi JWT & RBAC"))
        end
        subgraph G_BP6["BP-06 Manajemen Listing Agen"]
            UC14(("UC-14 CRUD Listing Agen"))
            UC15(("UC-15 Status Ketersediaan & Lead"))
        end
        subgraph G_BP7["BP-07 Tata Kelola Admin"]
            UC16(("UC-16 Moderasi Listing"))
            UC17(("UC-17 Kurasi Verified Anchor"))
        end
        subgraph G_BP8["BP-08 Metodologi & ETL Spasial"]
            UC18(("UC-18 Tinjau Metodologi & K-Means"))
            UC19(("UC-19 Pipeline ETL Spasial & DuckDB"))
        end
    end

    ACT01 --> UC01
    ACT01 --> UC02
    ACT01 --> UC03
    ACT01 --> UC04
    ACT01 --> UC05
    ACT01 --> UC06
    ACT01 --> UC07
    ACT01 --> UC08
    ACT01 --> UC09
    ACT01 --> UC10
    ACT01 --> UC11
    ACT01 --> UC12
    ACT01 --> UC18

    ACT02 --> UC01
    ACT02 --> UC04
    ACT02 --> UC06
    ACT02 --> UC09
    ACT02 --> UC11
    ACT02 --> UC12
    ACT02 --> UC13

    ACT03 --> UC12
    ACT03 --> UC13
    ACT03 --> UC14
    ACT03 --> UC15

    ACT04 --> UC12
    ACT04 --> UC13
    ACT04 --> UC14
    ACT04 --> UC16
    ACT04 --> UC17
    ACT04 --> UC19

    UC04 -.->|"Invoke JSON Parse"| ACT05
    ACT06 -.->|"Ingest 7 Sumber Geodata"| UC19
```

### 3.2.2 Spesifikasi Use Case (UC-01 hingga UC-19)

| ID | Nama Use Case & Aktor | Prakondisi | Alur Utama (Main Flow) | Alur Alternatif / Pengecualian | Pascakondisi | Relasi FR / API / UI |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UC-01** | Memilih Profil Pendatang & 1-4 Titik Anchor (`ACT-01`, `ACT-02`) | Aplikasi terbuka pada `UI-01` atau `UI-02`; data profil dan *anchor* tersedia. | 1. Pengguna memilih profil (`keluarga_muda`, `pekerja_muda`, atau `perantau_awal`). 2. Sistem memuat bobot 5 pilar (`API-02`) dan daftar *anchor* terverifikasi (`API-03`). 3. Pengguna memilih 1 hingga 4 titik *anchor* dari preset atau klik peta. | Jika pengguna mencoba menambah lebih dari 4 *anchor*, antarmuka menahan penambahan dan API mengembalikan HTTP 422. | Profil aktif dan daftar 1-4 *anchor* tersimpan di *state* klien untuk memicu perhitungan peta. | `FR-01` / `API-02`, `API-03` / `UI-01`, `UI-02` |
| **UC-02** | Menjelajahi Peta Heksagonal Skor Kecocokan & Filter Kawasan (`ACT-01`) | Profil dan minimal 1 *anchor* telah ditetapkan. | 1. Sistem meminta batas wilayah (`API-05`), koridor jalan (`API-06`), dan grid H3 (`API-08`). 2. `SpatialService` menghitung skor aditif 5 pilar (Persamaan 3.1) untuk 2.262 sel H3. 3. Peta menampilkan pewarnaan skor dan Top-5 rekomendasi. 4. Pengguna mengubah filter wilayah atau filter banjir. | Jika filter menghasilkan 0 sel, peta menampilkan pesan kosong dengan tombol reset filter. | Seluruh sel H3 yang memenuhi filter ter-render sinkron bersama Top-5 rekomendasi kawasan. | `FR-02`, `FR-04` / `API-05`, `API-06`, `API-08` / `UI-02` |
| **UC-03** | Mencari Titik Anchor atau Lokasi via Autocomplete (`ACT-01`) | Pengguna berada pada kotak pencarian `UI-01` atau `UI-02`. | 1. Pengguna mengetik kata kunci atau alias (misal `SMA 1`, `UNS`, `Moewardi`). 2. Sistem memanggil `API-07` dengan prioritas tabel `anchor_landmarks` lalu fallback ke zona dan POI DuckDB. 3. Pengguna memilih hasil untuk dijadikan *anchor*. | Jika kata kunci tidak cocok dengan entri mana pun, sistem menampilkan pesan saran penggunaan nama kelurahan atau *landmark* utama. | Titik lokasi terpilih langsung ditambahkan sebagai *anchor* dengan koordinat dan `h3_id` valid. | `FR-03` / `API-07` / `UI-01`, `UI-02` |
| **UC-04** | Melakukan Pencarian Hunian Menggunakan Natural Language Query (`ACT-01`, `ACT-02`, `ACT-05`) | Pengguna membuka `NaturalSearchBar` pada `UI-01` atau `UI-02`. | 1. Pengguna menuliskan kalimat bebas berbahasa Indonesia. 2. Sistem mengirim `POST /api/v1/search/nl` (`API-11`). 3. `NLSearchService` meminta JSON terstruktur dari `ACT-05` dan memvalidasi lewat Pydantic (`ParsedSpatialQuery`). 4. Sistem mengeksekusi filter deterministik ke PostgreSQL (`ENT-PG-03`) dan DuckDB (`ENT-DUCK-01`). | Jika API LLM *timeout*, error, atau kunci API tidak disetel, sistem otomatis beralih ke `parse_query_deterministic` (`parser_mode=deterministic_fallback`) tanpa error HTTP 500. | Peta menyorot zona dan daftar *listing* `approved` terverifikasi dengan 0% halusinasi. | `FR-05`, `FR-06` / `API-11` / `UI-01`, `UI-02` |
| **UC-05** | Menerima Hasil Pencarian dengan Relaksasi Kendala Transparan (`ACT-01`) | Eksekusi exact match pada `UC-04` menghasilkan `exact_match_count = 0`. | 1. Modul *constraint relaxation* melonggarkan kendala bertahap (radius *anchor*, batas harga, luas tanah, atau tipe properti). 2. Sistem menjalankan ulang query deterministik. 3. Respons mengembalikan `relaxed=true`, `relaxation_steps`, dan `relaxation_reason`. | Jika setelah seluruh tahapan relaksasi tetap tidak ditemukan *listing*, sistem mengembalikan rekomendasi kawasan H3 terdekat dan saran penyesuaian kriteria. | Pengguna melihat banner transparan berisi syarat yang dilonggarkan beserta hasil alternatif nyata. | `FR-07` / `API-11` / `UI-02` |
| **UC-06** | Menginspeksi Area Insight, Waterfall 5 Pilar, & Peringatan Bottleneck (`ACT-01`, `ACT-02`) | Pengguna mengklik salah satu sel H3 pada `UI-02`. | 1. Sistem memanggil `GET /api/v1/inspect/{h3_id}` (`API-09`). 2. Sistem menghitung dekomposisi kontribusi 5 pilar, demografi WorldPop, VIIRS NTL, RDTR, NSR Perwali, dan POI terdekat. 3. Sistem mengecek jarak segmen rute ke 7 simpul `bottleneck_points`. 4. `InspectorDrawer` merender hasil lengkap. | Jika `h3_id` tidak ditemukan di DuckDB, API mengembalikan HTTP 404. Untuk sel di luar Kota Surakarta, label data proksi ditampilkan transparan (`GAP-06`). | Panel Area Insight menampilkan skor aditif, waterfall 5 pilar, peringatan simpul macet/KA, dan fasilitas sekitar. | `FR-08`, `FR-09` / `API-09` / `UI-02` |
| **UC-07** | Melihat Rekomendasi Alternatif Kawasan Lebih Nyaman Radius 1,5 km (`ACT-01`) | Panel Area Insight (`UC-06`) sedang aktif untuk sebuah sel H3. | 1. Sistem memanggil `POST /api/v1/alternatives` (`API-10`) dengan `max_shift_meters` default 1.500 m. 2. `SpatialService` memindai sel tetangga dalam radius tersebut dan memilih kandidat dengan kenaikan `fit_score` tertinggi. 3. `AlternativeCard` menampilkan selisih skor, jarak geser, dan delta per pilar. | Jika sel terpilih sudah menjadi yang paling optimal dalam radius 1,5 km, sistem menginformasikan bahwa tidak ada pergeseran yang lebih tinggi. | Pengguna dapat mengklik tombol pindah fokus ke sel alternatif yang direkomendasikan. | `FR-10` / `API-10` / `UI-02` |
| **UC-08** | Melihat Ringkasan Pasar & Listing Properti di Sekitar Kawasan (`ACT-01`) | Panel Area Insight (`UC-06`) aktif atau pengguna memfilter daftar *listing*. | 1. Sistem memanggil `API-13` (`area-summary/{h3_id}`) dan/atau `API-12` (`GET /api/v1/listings`). 2. Backend menyaring *listing* berstatus `approved` dan `tersedia` dalam radius tertentu. 3. Sistem menghitung median harga jual, sewa tahunan/bulanan, dan harga per m2. | Jika belum ada *listing* aktif di radius kawasan tersebut, sistem menampilkan status kosong tanpa data fiktif. | Pengguna melihat ringkasan harga pasar lokal dan daftar kartu *listing* aktif di sekitar zona. | `FR-11` / `API-12`, `API-13` / `UI-02` |
| **UC-09** | Membandingkan Hingga 3 Kandidat Kawasan Secara Berdampingan (`ACT-01`, `ACT-02`) | Pengguna menambahkan 2 hingga 3 sel H3 ke daftar komparasi. | 1. Pengguna membuka `CompareModal` (`UI-03`). 2. Sistem mengambil atau membaca hasil `API-09` untuk setiap sel kandidat. 3. Tabel komparasi menampilkan perbandingan 5 pilar, risiko banjir, lebar jalan, jarak tempuh, biaya, dan arketipe dengan penyorotan nilai terbaik. | Jika pengguna mencoba menambah kandidat ke-4, antarmuka meminta penggantian salah satu kandidat yang ada. | Pengguna memperoleh evaluasi objektif side-by-side sebelum melakukan survei fisik. | `FR-12` / `API-09` / `UI-03` |
| **UC-10** | Menggunakan Checklist Survei Lapangan & Mengekspor Ringkasan (`ACT-01`) | Pengguna membuka `InspectorDrawer` atau `CompareModal`. | 1. Sistem menampilkan `survey_checklist` kontekstual dari `API-09` (prioritas `wajib` / `disarankan` sesuai risiko banjir, jalan sempit, atau rel KA). 2. Pengguna menandai item periksa dan menekan tombol ekspor ringkasan WhatsApp atau KML (`kml.ts`). | Fitur ekspor teks WhatsApp sekali klik di `CompareModal` saat ini bersifat parsial (`GAP-03`) dan dilengkapi pada prototipe target. | Ringkasan hasil perbandingan dan daftar periksa survei siap dibawa saat kunjungan lapangan. | `FR-13` / `API-09` / `UI-03` |
| **UC-11** | Menghubungi Agen Properti & Mencatat Lead Click (`ACT-01`, `ACT-02`) | Kartu *listing* `approved` tampil pada `UI-02`. | 1. Pengguna menekan tombol hubungi agen. 2. Sistem memanggil `POST /api/v1/listings/{id}/lead-click` (`API-14`) dengan token JWT opsional. 3. Backend menyimpan baris baru ke `lead_clicks` (`ENT-PG-04`) dan mengembalikan `contact_url` serta `total_clicks`. 4. Klien membuka tautan WhatsApp/kontak agen. | Jika *listing* tidak ada atau belum `approved`, API mengembalikan HTTP 404. | Klik kontak tercatat terstruktur untuk analitik agen tanpa memproses transaksi pembayaran. | `FR-14` / `API-14` / `UI-02` |
| **UC-12** | Registrasi Akun, Login, & Logout Multi-Role (`ACT-01..ACT-04`) | Pengguna membuka `AuthModal` (`UI-06`). | 1. Registrasi (`API-15`): pengguna mengisi email, nama, sandi, dan memilih peran `user` atau `agent`; sandi di-hash Argon2id. 2. Login (`API-16`): verifikasi Argon2id, terbitkan JWT access token (60 menit) dan HttpOnly refresh cookie (14 hari). 3. Logout (`API-17`): hapus refresh cookie dan bersihkan sesi klien. | Email duplikat ditolak HTTP 409; percobaan self-register peran `admin` ditolak HTTP 422; sandi salah ditolak HTTP 401. | Sesi pengguna aktif sesuai peran pada antarmuka atau terhapus bersih saat logout. | `FR-15` / `API-15`, `API-16`, `API-17` / `UI-06` |
| **UC-13** | Memvalidasi Token JWT & Otorisasi RBAC Antarperan (`ACT-02..ACT-04`) | Klien mengirim permintaan ke endpoint terproteksi dengan header `Authorization: Bearer <token>`. | 1. Middleware `get_current_user` mendekode JWT HS256 dan memeriksa `is_active` serta `token_version` di `users` (`ENT-PG-01`). 2. `require_roles(...)` memverifikasi kecocokan peran. 3. Endpoint `API-18` (`/auth/me`) mengembalikan profil terverifikasi. | Token tidak ada/kedaluwarsa ditolak HTTP 401; peran tidak sesuai atau agen mengakses *listing* agen lain ditolak HTTP 403. | Permintaan terotorisasi diteruskan ke handler; akses tidak sah diblokir sepenuhnya. | `FR-16` / `API-18` / `UI-06` |
| **UC-14** | Mengelola Listing Properti (Tambah, Ubah, Hapus) oleh Agen (`ACT-03`, `ACT-04`) | Pengguna terautentikasi sebagai `agent` atau `admin` dan membuka `UI-04`. | 1. Agen melihat daftar miliknya (`API-19`). 2. Tambah *listing* (`API-20`): sistem memvalidasi koordinat Solo Raya, melakukan auto-snap ke `h3_id` terdekat di DuckDB, dan menetapkan `moderation_status=pending` (untuk agen). 3. Ubah (`API-21`) atau hapus (`API-22`) *listing* milik sendiri. | Akses ke *listing* milik agen lain ditolak HTTP 403. Koordinat di luar Solo Raya ditolak HTTP 422. Catatan: bug parsing HTTP 204 pada klien dicatat di `GAP-09`. | Perubahan data tersimpan di `property_listings` (`ENT-PG-03`) dengan tautan sel H3 yang valid. | `FR-17` / `API-19..API-22` / `UI-04` |
| **UC-15** | Memperbarui Status Ketersediaan Listing & Memantau Lead (`ACT-03`) | Agen memiliki minimal 1 *listing* pada `UI-04`. | 1. Agen membaca metrik `lead_clicks_count` dan catatan moderasi dari `API-19`. 2. Agen mengubah `availability_status` menjadi `tersedia`, `terjual`, atau `tersewa` melalui `API-21`. | Perubahan status oleh non-pemilik ditolak HTTP 403. | *Listing* berstatus `terjual` atau `tersewa` otomatis tersaring keluar dari pencarian publik default (`only_available=true`). | `FR-18` / `API-19`, `API-21` / `UI-04` |
| **UC-16** | Memoderasi Listing Properti (Setujui / Tolak dengan Catatan) (`ACT-04`) | Admin terautentikasi dan membuka `AdminDashboardModal` (`UI-05`). | 1. Sistem memuat seluruh *listing* via `API-23` dengan prioritas antrean `pending` di urutan atas. 2. Admin meninjau detail *listing* dan menetapkan `approved` atau `rejected` beserta `moderation_note` via `API-24`. | Peran selain `admin` ditolak HTTP 403; ID *listing* tidak ditemukan ditolak HTTP 404. | *Listing* berstatus `approved` langsung muncul pada peta publik dan hasil NL Query; *listing* `rejected` menampilkan catatan ke agen. | `FR-19` / `API-23`, `API-24` / `UI-05` |
| **UC-17** | Mengelola & Memverifikasi Daftar Titik Anchor (`ACT-04`) | Admin terautentikasi dan membuka tab kurasi *anchor* di `UI-05`. | 1. Admin melihat daftar `anchor_landmarks` (`API-25`). 2. Tambah *anchor* (`API-26`): admin mengisi nama, alias, kategori, dan koordinat; sistem melakukan auto-snap ke `h3_id` DuckDB dan menyimpan `is_verified=true`. 3. Hapus *anchor* (`API-27`). | `slug` duplikat ditolak HTTP 409; peran non-admin ditolak HTTP 403. | *Anchor* baru langsung tersedia pada preset publik (`API-03`), autocomplete (`API-07`), dan parser NL (`API-11`). | `FR-20` / `API-25..API-27` / `UI-05` |
| **UC-18** | Meninjau Metodologi Penilaian Aditif & Klasterisasi K-Means (`ACT-01`) | Pengguna membuka `MethodologyModal` (`UI-06`). | 1. Sistem memanggil `API-04` (`/methodology`) dan `API-01` (`/health`). 2. Antarmuka menampilkan bobot 5 pilar per profil, rumus Persamaan 3.1, deskripsi 5 arketipe kawasan, serta indeks Silhouette, Davies-Bouldin, dan Calinski-Harabasz. | Jika koneksi API lambat, modal menampilkan indikator muat sebelum merender metrik dari DuckDB. | Pengguna memahami dasar objektif perhitungan skor dan segmentasi kawasan secara transparan. | `FR-21` / `API-01`, `API-04` / `UI-06` |
| **UC-19** | Menjalankan Pipeline ETL Spasial, Deduplikasi POI, & K-Means (`ACT-04`, `ACT-06`) | Berkas sumber mentah dari 7 sumber geodata (`ACT-06`) tersedia secara lokal. | 1. Admin menjalankan `pipelines/build_terassolo_db.py`. 2. Pipeline mengekstrak data, melakukan deduplikasi menjadi 25.333 POI, mengagregasi ke 2.262 sel H3 Res-9, dan menghitung klaster *K-Means* (k=5). 3. Sistem menulis 7 tabel DuckDB dan memvalidasi lewat `test_pipeline_invariants.py`. | Jika sumber WFS geoportal sedang tidak dapat diakses, pipeline memakai salinan cache lokal (`NFR-06`). | Berkas `terassolo.duckdb` baca-saja mutakhir siap disajikan oleh `SpatialService`. | `FR-22` / Offline Pipeline / `ENT-DUCK-01..07` |

---

### 3.2.3 Diagram Aktivitas (Activity Diagrams) untuk BP-01 hingga BP-08

#### 1. BP-01: Eksplorasi Kawasan Berbasis Titik Tujuan (Anchor-First Exploration)

```mermaid
flowchart TD
    subgraph ACT["ACT-01 / ACT-02 Pengguna"]
        S1(("Mulai"))
        A1["Buka Landing / Workspace (UI-01 / UI-02)"]
        A2["Pilih Profil Pendatang (keluarga_muda / pekerja_muda / perantau_awal)"]
        A3["Pilih 1-4 Titik Anchor (Preset / Autocomplete / Klik Peta)"]
        A4["Terapkan Filter Wilayah & Risiko Banjir"]
        A5["Lihat Peta H3 & Daftar Top-5 Rekomendasi"]
        E1(("Selesai"))
    end

    subgraph API["FastAPI & SpatialService"]
        B1["GET /api/v1/profiles & /api/v1/anchors (API-02, API-03)"]
        B2{"Jumlah Anchor 1..4?"}
        B3["Tolak Permintaan (HTTP 422)"]
        B4["GET /api/v1/hexgrid (API-08) + Boundary/Roads (API-05, API-06)"]
        B5["Hitung Jarak Multi-Anchor & Skor Aditif 5 Pilar (Persamaan 3.1)"]
        B6["Urutkan Top-5 & Kembalikan HexgridResponse"]
    end

    subgraph DB["DuckDB & PostgreSQL"]
        D1[("Baca ENT-PG-02 anchor_landmarks / ENT-DUCK-03")]
        D2[("Baca ENT-DUCK-01 h3_cells (2.262 sel)")]
    end

    S1 --> A1 --> B1 --> D1 --> A2 --> A3 --> B2
    B2 -->|"Tidak"| B3 --> A3
    B2 -->|"Ya"| A4 --> B4 --> D2 --> B5 --> B6 --> A5 --> E1
```

#### 2. BP-02: Pencarian Bahasa Alami & Relaksasi Kendala (NL Query & Constraint Relaxation)

```mermaid
flowchart TD
    subgraph USR["ACT-01 / ACT-02 Pengguna"]
        S2(("Mulai"))
        U1["Ketik Prompt Bahasa Indonesia pada NaturalSearchBar"]
        U2["Lihat Hasil Listing, Zona H3, & Banner Relaksasi (jika ada)"]
        E2(("Selesai"))
    end

    subgraph SVC["FastAPI & NLSearchService (API-11)"]
        P1["Muat Daftar Verified Anchor dari PostgreSQL"]
        P2{"Kredensial LLM API Aktif?"}
        P3["Kirim Prompt ke ACT-05 LLM API (Structured JSON)"]
        P4{"Respons LLM Valid & Tidak Timeout?"}
        P5["Jalankan parse_query_deterministic (Fallback)"]
        P6["Validasi Kontrak Skema Pydantic (ParsedSpatialQuery)"]
        P7["Eksekusi Filter Deterministik ke PostgreSQL & DuckDB"]
        P8{"exact_match_count > 0?"}
        P9["Jalankan Constraint Relaxation Bertahap (Radius/Harga/Luas/Tipe)"]
        P10["Susun NLSearchResponse (parser_mode, relaxed, relaxation_reason)"]
    end

    subgraph DATA["Dual-Store (PG & DuckDB)"]
        DB1[("ENT-PG-02 anchor_landmarks & ENT-PG-03 property_listings (approved)")]
        DB2[("ENT-DUCK-01 h3_cells")]
    end

    S2 --> U1 --> P1 --> DB1 --> P2
    P2 -->|"Ya"| P3 --> P4
    P2 -->|"Tidak"| P5
    P4 -->|"Ya"| P6
    P4 -->|"Tidak"| P5 --> P6
    P6 --> P7
    P7 --> DB1
    P7 --> DB2
    P7 --> P8
    P8 -->|"Ya"| P10
    P8 -->|"Tidak"| P9 --> DB1
    P9 --> P10 --> U2 --> E2
```

#### 3. BP-03: Inspeksi Profil Kawasan, Skor 5 Pilar, Bottleneck, & Alternatif <1,5 km

```mermaid
flowchart TD
    subgraph USR["ACT-01 / ACT-02 Pengguna"]
        S3(("Mulai"))
        U1["Klik Sel H3 pada Peta (UI-02)"]
        U2["Tinjau Waterfall 5 Pilar, Peringatan 7 Bottleneck, & Listing Lokal"]
        U3{"Ingin Cek Alternatif Lebih Nyaman?"}
        U4["Tinjau Kartu Pergeseran <1,5 km & Delta Pilar"]
        E3(("Selesai"))
    end

    subgraph SVC["SpatialService & Listings Router"]
        P1["GET /api/v1/inspect/{h3_id} (API-09)"]
        P2["Hitung Dekomposisi Aditif: S = 50 + sum(w_k * (s_k - 50))"]
        P3["Hitung Jarak Segmen Rute ke 7 Simpul bottleneck_points"]
        P4["Bangkitkan Survey Checklist Kontekstual & Ambil POI Terdekat"]
        P5["GET /api/v1/listings/area-summary/{h3_id} (API-13)"]
        P6["POST /api/v1/alternatives max_shift=1500m (API-10)"]
        P7["Cari Sel Tetangga dengan fit_gain Tertinggi"]
    end

    subgraph DATA["Dual-Store"]
        D1[("ENT-DUCK-01, ENT-DUCK-02, ENT-DUCK-04, ENT-DUCK-05")]
        D2[("ENT-PG-03 property_listings (approved & tersedia)")]
    end

    S3 --> U1 --> P1 --> D1 --> P2 --> P3 --> P4 --> P5 --> D2 --> U2 --> U3
    U3 -->|"Ya"| P6 --> D1 --> P7 --> U4 --> E3
    U3 -->|"Tidak"| E3
```

#### 4. BP-04: Komparasi Multi-Zona, Checklist Survei, Ekspor, & Kontak Agen

```mermaid
flowchart TD
    subgraph USR["ACT-01 / ACT-02 Pengguna"]
        S4(("Mulai"))
        U1["Tambahkan 2-3 Sel H3 Kandidat ke Daftar Komparasi"]
        U2["Buka CompareModal (UI-03) & Bandingkan 5 Pilar Side-by-Side"]
        U3["Centang Checklist Survei Lapangan Kontekstual"]
        U4{"Pilih Aksi Lanjut"}
        U5["Ekspor Ringkasan Survei (WhatsApp / KML)"]
        U6["Klik Hubungi Agen pada Kartu Listing"]
        U7["Dialihkan ke Tautan WhatsApp / Kontak Agen"]
        E4(("Selesai"))
    end

    subgraph API["Backend API (API-09, API-14)"]
        B1["Validasi Listing Berstatus approved"]
        B2["Simpan Record ke lead_clicks (listing_id, user_id opsional, source)"]
        B3["Kembalikan contact_url & total_clicks Terbarui"]
    end

    subgraph DB["PostgreSQL"]
        D1[("ENT-PG-03 property_listings & ENT-PG-04 lead_clicks")]
    end

    S4 --> U1 --> U2 --> U3 --> U4
    U4 -->|"Ekspor"| U5 --> E4
    U4 -->|"Hubungi Agen"| U6 --> B1 --> D1 --> B2 --> D1 --> B3 --> U7 --> E4
```

#### 5. BP-05: Registrasi, Autentikasi JWT, & Otorisasi Multi-Role (RBAC)

```mermaid
flowchart TD
    subgraph USR["ACT-01..ACT-04 Pengguna"]
        S5(("Mulai"))
        U1{"Sudah Punya Akun?"}
        U2["Isi Form Register (user / agent) pada AuthModal (UI-06)"]
        U3["Isi Email & Kata Sandi Login"]
        U4["Akses Fitur Sesuai Peran (User / Agent / Admin)"]
        E5(("Selesai"))
    end

    subgraph AUTH["Auth Router & AuthService (API-15..API-18)"]
        A1{"Peran Valid (Bukan Admin) & Email Unik?"}
        A2["Tolak (HTTP 422 / HTTP 409)"]
        A3["Hash Sandi Argon2id & Simpan User Baru"]
        A4["Verifikasi Email & Hash Argon2id"]
        A5{"Kredensial Valid & is_active=true?"}
        A6["Tolak (HTTP 401)"]
        A7["Terbitkan JWT Access (60m) + HttpOnly Refresh Cookie (14h)"]
        A8["Middleware require_roles & Cek token_version"]
        A9{"Peran Diizinkan?"}
        A10["Tolak Akses (HTTP 403)"]
    end

    subgraph DB["PostgreSQL"]
        D1[("ENT-PG-01 users")]
    end

    S5 --> U1
    U1 -->|"Belum"| U2 --> A1
    A1 -->|"Tidak"| A2 --> U2
    A1 -->|"Ya"| A3 --> D1 --> A7
    U1 -->|"Sudah"| U3 --> A4 --> D1 --> A5
    A5 -->|"Tidak"| A6 --> U3
    A5 -->|"Ya"| A7 --> U4 --> A8 --> A9
    A9 -->|"Tidak"| A10 --> E5
    A9 -->|"Ya"| E5
```

#### 6. BP-06: Siklus Hidup Listing Properti Agen & Pelacakan Lead

```mermaid
flowchart TD
    subgraph AGT["ACT-03 Agen Properti"]
        S6(("Mulai"))
        G1["Buka AgentDashboardModal (UI-04)"]
        G2["Pantau Daftar Listing, Catatan Moderasi, & lead_clicks_count"]
        G3{"Pilih Aksi Listing"}
        G4["Isi Form Listing Baru (Tipe, Harga, Luas, Koordinat)"]
        G5["Perbarui Status (tersedia / terjual / tersewa) atau Detail"]
        G6["Hapus Listing Milik Sendiri"]
        E6(("Selesai"))
    end

    subgraph API["Listings Router (API-19..API-22)"]
        B1["Validasi JWT Role agent/admin"]
        B2["Validasi Bounding Box Solo Raya & Auto-Snap h3_id ke DuckDB"]
        B3["Simpan Listing dengan moderation_status=pending"]
        B4{"Verifikasi Kepemilikan agent_id == current_user.id?"}
        B5["Tolak (HTTP 403)"]
        B6["Perbarui / Hapus Record di PostgreSQL"]
    end

    subgraph DB["Dual-Store"]
        D1[("ENT-DUCK-01 h3_cells")]
        D2[("ENT-PG-03 property_listings & ENT-PG-04 lead_clicks")]
    end

    S6 --> G1 --> B1 --> D2 --> G2 --> G3
    G3 -->|"Tambah"| G4 --> B2 --> D1 --> B3 --> D2 --> E6
    G3 -->|"Ubah Status/Detail"| G5 --> B4
    G3 -->|"Hapus"| G6 --> B4
    B4 -->|"Tidak"| B5 --> E6
    B4 -->|"Ya"| B6 --> D2 --> E6
```

#### 7. BP-07: Moderasi Listing & Kurasi Verified Anchor oleh Administrator

```mermaid
flowchart TD
    subgraph ADM["ACT-04 Administrator"]
        S7(("Mulai"))
        M1["Buka AdminDashboardModal (UI-05)"]
        M2{"Pilih Modul Tata Kelola"}
        M3["Tinjau Antrean Listing (Prioritas pending)"]
        M4["Tetapkan Keputusan (approved / rejected) + moderation_note"]
        M5["Tinjau Daftar Verified Anchor"]
        M6["Tambah Anchor Baru (Nama, Alias, Koordinat) atau Hapus"]
        E7(("Selesai"))
    end

    subgraph API["Admin Router (API-23..API-27)"]
        B1["Validasi JWT Role admin (RBAC)"]
        B2["PATCH /api/v1/admin/listings/{id}/moderate (API-24)"]
        B3["Cek Keunikan slug & Auto-Snap h3_id ke DuckDB (API-26)"]
        B4{"slug Unik?"}
        B5["Tolak Duplikat (HTTP 409)"]
        B6["Simpan / Hapus di anchor_landmarks"]
    end

    subgraph DB["Dual-Store"]
        D1[("ENT-PG-03 property_listings")]
        D2[("ENT-PG-02 anchor_landmarks")]
        D3[("ENT-DUCK-01 h3_cells")]
    end

    S7 --> M1 --> B1 --> M2
    M2 -->|"Moderasi Listing"| M3 --> D1 --> M4 --> B2 --> D1 --> E7
    M2 -->|"Kurasi Anchor"| M5 --> D2 --> M6 --> B3 --> D3 --> B4
    B4 -->|"Tidak"| B5 --> M6
    B4 -->|"Ya"| B6 --> D2 --> E7
```

#### 8. BP-08: Pipeline ETL Spasial Multi-Sumber, Deduplikasi POI, & Klasterisasi K-Means

```mermaid
flowchart TD
    subgraph SRC["ACT-06 Sumber Geodata Eksternal"]
        X1["Overture Maps, Foursquare OS, OSM Overpass"]
        X2["Geoportal WFS Surakarta & BPBD (Banjir, RDTR, Jalan, BST)"]
        X3["WorldPop 2025, VIIRS NTL 2025, Perwali NSR No. 24/2024"]
    end

    subgraph ETL["ACT-04 Admin & Offline ETL (pipelines/build_terassolo_db.py)"]
        S8(("Mulai"))
        P1["Ekstraksi Sumber Geodata (Fallback Cache Lokal Jika WFS Offline)"]
        P2["Deduplikasi POI Lintas Sumber -> 25.333 POI (8 Kategori)"]
        P3["Tessellasi & Agregasi Fitur ke 2.262 Sel Uber H3 Res-9"]
        P4["Hitung Indeks Biaya, Risiko Banjir, Akses Jalan, & Kepadatan"]
        P5["Standardisasi Fitur & Klasterisasi K-Means (k=5)"]
        P6["Hitung Silhouette, Davies-Bouldin, & Calinski-Harabasz"]
        P7["Bangun 7 Tabel pada data/processed/terassolo.duckdb"]
        P8["Jalankan Verifikasi Invarian (pytest test_pipeline_invariants.py)"]
        E8(("Selesai"))
    end

    subgraph DB["Analytical Store"]
        D1[("ENT-DUCK-01..ENT-DUCK-07 (terassolo.duckdb Read-Only)")]
    end

    S8 --> P1
    X1 --> P1
    X2 --> P1
    X3 --> P1
    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> D1 --> P8 --> E8
```

---

### 3.2.4 Data Flow Diagram (DFD Level 0 dan DFD Level 1)

#### DFD Level 0 (Diagram Konteks)

```mermaid
flowchart LR
    E1["ACT-01/02 Pencari Hunian (Guest & User)"]
    E2["ACT-03 Agen Properti"]
    E3["ACT-04 Administrator"]
    E4["ACT-05 Layanan Eksternal LLM API"]
    E5["ACT-06 Sumber Data Geospasial & Regulasi"]

    P0(("0.0 Sistem TerasSolo"))

    E1 -->|"Profil, 1-4 Anchor, Prompt NL, Filter, Klik Kontak"| P0
    P0 -->|"Peta H3, Skor 5 Pilar, Area Insight, Listing, Komparasi"| E1

    E2 -->|"Kredensial, Data CRUD Listing, Status Ketersediaan"| P0
    P0 -->|"Daftar Listing Milik Agen, Catatan Moderasi, Jumlah Lead"| E2

    E3 -->|"Keputusan Moderasi, Data Verified Anchor, Pemicu ETL"| P0
    P0 -->|"Antrean Listing Pending, Daftar Anchor, Status Pipeline"| E3

    P0 -->|"Prompt Bahasa Indonesia + Daftar Anchor"| E4
    E4 -->|"Structured JSON (ParsedSpatialQuery)"| P0

    E5 -->|"Dataset Overture, Foursquare, OSM, WFS, WorldPop, VIIRS, NSR"| P0
```

#### DFD Level 1 (Dekomposisi Proses Utama P1-P6)

```mermaid
flowchart LR
    E1["ACT-01/02 Pencari Hunian"]
    E2["ACT-03 Agen Properti"]
    E3["ACT-04 Administrator"]
    E4["ACT-05 LLM API"]
    E5["ACT-06 Sumber Geodata"]

    P1(("P1.0 Eksplorasi Peta, Skor 5 Pilar, & Area Insight"))
    P2(("P2.0 Natural Language Query & Constraint Relaxation"))
    P3(("P3.0 Autentikasi JWT & Otorisasi RBAC"))
    P4(("P4.0 Manajemen Listing & Lead Click Tracking"))
    P5(("P5.0 Moderasi Listing & Kurasi Verified Anchor"))
    P6(("P6.0 Pipeline ETL Spasial & Klasterisasi K-Means"))

    D1[("D1 DuckDB Read-Only (ENT-DUCK-01..07)")]
    D2[("D2 PostgreSQL 16 (ENT-PG-01..06)")]

    E1 -->|"Profil, Anchor, Filter, h3_id"| P1
    P1 -->|"Hexgrid, Waterfall 5 Pilar, Bottleneck, Alternatif"| E1
    D1 -->|"h3_cells, poi_entities, bottleneck_points, roads"| P1
    D2 -->|"anchor_landmarks, approved listings"| P1

    E1 -->|"Prompt NL"| P2
    P2 -->|"Prompt + Anchor"| E4
    E4 -->|"ParsedSpatialQuery JSON"| P2
    D1 -->|"h3_cells"| P2
    D2 -->|"anchor_landmarks, property_listings"| P2
    P2 -->|"Hasil Terverifikasi & Info Relaksasi"| E1

    E1 -->|"Register/Login"| P3
    E2 -->|"Login Agent"| P3
    E3 -->|"Login Admin"| P3
    P3 <-->|"users (Argon2id, token_version)"| D2
    P3 -->|"JWT Access + Refresh Cookie"| E1
    P3 -->|"JWT Agent"| E2
    P3 -->|"JWT Admin"| E3

    E2 -->|"CRUD Listing & Status"| P4
    E1 -->|"Klik Kontak Agen"| P4
    D1 -->|"Snap h3_id"| P4
    P4 <-->|"property_listings, lead_clicks"| D2
    P4 -->|"Daftar Listing & Lead Count"| E2
    P4 -->|"contact_url"| E1

    E3 -->|"Moderasi & CRUD Anchor"| P5
    D1 -->|"Snap h3_id Anchor"| P5
    P5 <-->|"property_listings, anchor_landmarks"| D2
    P5 -->|"Status Moderasi & Daftar Anchor"| E3

    E5 -->|"7 Dataset Geodata"| P6
    E3 -->|"Jalankan ETL"| P6
    P6 -->|"Tulis 7 Tabel DuckDB"| D1
```

---

## 3.3 Pemodelan Struktur dan Interaksi

### 3.3.1 Diagram Kelas dan Komponen Backend

Diagram kelas berikut menggambarkan model domain ORM SQLAlchemy (`backend/models.py`) termasuk dua entitas usulan (`ENT-PG-05` dan `ENT-PG-06`), kelas layanan inti (`SpatialService`, `NLSearchService`, `AuthService`), serta objek transfer data (*DTO*) utama pada `backend/schemas.py`.

```mermaid
classDiagram
    class User {
        +String id
        +String email
        +String full_name
        +String password_hash
        +String role
        +String phone
        +String agency_name
        +Boolean is_active
        +Integer token_version
        +DateTime created_at
    }

    class AnchorLandmark {
        +String id
        +String slug
        +String name
        +Text aliases_json
        +String category
        +String sublabel
        +String kabupaten_kota
        +Float lat
        +Float lon
        +String h3_id
        +Boolean is_verified
        +String created_by_user_id
    }

    class PropertyListing {
        +String id
        +String agent_id
        +String title
        +String property_type
        +String transaction_type
        +BigInteger price_idr
        +String price_period
        +Float land_area_m2
        +Float building_area_m2
        +Integer bedrooms
        +Integer bathrooms
        +Float lat
        +Float lon
        +String h3_id
        +String availability_status
        +String moderation_status
        +Text moderation_note
        +Boolean is_dummy
    }

    class LeadClick {
        +String id
        +String listing_id
        +String user_id
        +String source
        +DateTime clicked_at
    }

    class NLQueryLog {
        <<Proposed ENT-PG-05>>
        +String id
        +String user_id
        +Text query_text
        +String parser_mode
        +Text parsed_json
        +Boolean relaxed
        +Integer exact_match_count
        +Float latency_ms
        +DateTime created_at
    }

    class SavedComparison {
        <<Proposed ENT-PG-06>>
        +String id
        +String user_id
        +String label
        +String profile
        +Text h3_ids_json
        +Text notes
        +DateTime created_at
    }

    class SpatialService {
        -Path db_path
        -DuckDBPyConnection _con
        -List _cells_cache
        -List _bottlenecks_cache
        +get_health() HealthResponse
        +get_hexgrid(profile, anchors, filters) HexgridResponse
        +inspect_cell(h3_id, profile, anchors) InspectResponse
        +find_alternatives(req) AlternativeResponse
        +snap_to_nearest_h3(lat, lon) String
        +search_locations(query, limit) List
    }

    class NLSearchService {
        +run_nl_search(req, db, spatial) NLSearchResponse
        +parse_query_deterministic(query, landmarks) ParsedSpatialQuery
        -_try_llm_parse(query, landmarks) ParsedSpatialQuery
        -_filter_listings(parsed, db, spatial) List
        -_relax_constraints(parsed, db, spatial) Tuple
    }

    class AuthService {
        +hash_password(password) String
        +verify_password(password, hash) Boolean
        +create_access_token(user) String
        +create_refresh_token(user) String
        +get_current_user(credentials, db) User
        +require_roles(roles) Callable
    }

    class ParsedSpatialQuery {
        <<DTO>>
        +String intent
        +String property_type
        +String transaction_type
        +Float min_land_area_m2
        +Integer max_price_idr
        +Boolean avoid_flood_high
        +List anchors
        +String profile
    }

    class InspectResponse {
        <<DTO>>
        +String h3_id
        +Float fit_score
        +Float base_score
        +List factor_contributions
        +List bottleneck_warnings
        +List survey_checklist
        +List nearby_amenities
    }

    class NLSearchResponse {
        <<DTO>>
        +String parser_mode
        +ParsedSpatialQuery parsed
        +Boolean relaxed
        +Integer exact_match_count
        +List relaxation_steps
        +String relaxation_reason
        +List listings
        +List top_cells
    }

    User "1" --> "0..*" PropertyListing : owns
    User "1" --> "0..*" AnchorLandmark : curates
    User "1" --> "0..*" LeadClick : triggers
    User "1" --> "0..*" NLQueryLog : submits
    User "1" --> "0..*" SavedComparison : saves
    PropertyListing "1" --> "0..*" LeadClick : receives

    NLSearchService ..> SpatialService : delegates scoring
    NLSearchService ..> ParsedSpatialQuery : validates
    NLSearchService ..> NLSearchResponse : returns
    SpatialService ..> InspectResponse : builds
    AuthService ..> User : authenticates
```

---

### 3.3.2 Diagram Urutan (Sequence Diagrams)

#### SEQ-01: Natural Language Query (LLM Structured JSON, Fallback, & Constraint Relaxation)

```mermaid
sequenceDiagram
    autonumber
    actor U as ACT-01/02 Pengguna
    participant UI as NaturalSearchBar (UI-02)
    participant API as NL Router (API-11)
    participant NL as NLSearchService
    participant LLM as ACT-05 LLM API
    participant PG as PostgreSQL (ENT-PG-02/03)
    participant DUCK as SpatialService / DuckDB (ENT-DUCK-01)

    U->>UI: Input prompt bahasa Indonesia
    UI->>API: POST /api/v1/search/nl
    API->>NL: run_nl_search(req, db, spatial)
    NL->>PG: SELECT verified anchor_landmarks
    PG-->>NL: 32 anchor terverifikasi

    alt Kredensial LLM API Tersedia
        NL->>LLM: Kirim system prompt + anchor + query pengguna
        alt Respons LLM Sukses & Valid JSON
            LLM-->>NL: JSON ParsedSpatialQuery
            NL->>NL: Validasi Pydantic v2 (parser_mode = llm_structured)
        else Timeout / Error / JSON Tidak Valid
            NL->>NL: Jalankan parse_query_deterministic (parser_mode = deterministic_fallback)
        end
    else Kredensial LLM Tidak Disetel
        NL->>NL: Jalankan parse_query_deterministic (parser_mode = deterministic_fallback)
    end

    NL->>DUCK: Hitung skor H3 sesuai anchor & profil hasil parse
    DUCK-->>NL: Daftar sel H3 beserta skor & tingkat risiko banjir
    NL->>PG: Query property_listings (approved & tersedia)
    PG-->>NL: Daftar listing terfilter deterministik

    opt exact_match_count == 0
        NL->>NL: Jalankan constraint relaxation bertahap (radius/harga/luas/tipe)
        NL->>PG: Re-query dengan syarat terelaksasi
        PG-->>NL: Daftar listing relaksasi + relaxation_reason
    end

    NL-->>API: NLSearchResponse (0% halusinasi)
    API-->>UI: HTTP 200 JSON
    UI-->>U: Render peta, kartu listing, & banner relaksasi (jika aktif)
```

#### SEQ-02: Multi-Anchor Area Insight, Skor Aditif 5 Pilar, Bottleneck, & Alternatif <1,5 km

```mermaid
sequenceDiagram
    autonumber
    actor U as ACT-01/02 Pengguna
    participant UI as InspectorDrawer (UI-02)
    participant API as Main & Listings Router (API-09, API-10, API-13)
    participant SP as SpatialService
    participant DUCK as DuckDB (ENT-DUCK-01/02/04/05)
    participant PG as PostgreSQL (ENT-PG-03)

    U->>UI: Klik sel H3 pada peta Solo Raya
    par Permintaan Area Insight
        UI->>API: GET /api/v1/inspect/{h3_id}?profile=...&anchors=...
        API->>SP: inspect_cell(h3_id, profile, anchors)
        SP->>DUCK: Ambil data sel h3_cells, poi_entities, bottleneck_points, cluster_metrics
        DUCK-->>SP: Atribut spasial lengkap
        SP->>SP: Hitung skor aditif S = 50 + sum(w_k * (s_k - 50))
        SP->>SP: Evaluasi jarak rute ke 7 simpul macet/KA & checklist survei
        SP-->>API: InspectResponse
        API-->>UI: HTTP 200 InspectResponse
    and Permintaan Ringkasan Pasar Lokal
        UI->>API: GET /api/v1/listings/area-summary/{h3_id}
        API->>PG: SELECT property_listings (approved, tersedia) sekitar h3_id
        PG-->>API: Daftar listing & statistik median harga
        API-->>UI: HTTP 200 AreaMarketSummary
    end

    UI-->>U: Tampilkan waterfall 5 pilar, bottleneck warning, & listing lokal

    opt Pengguna Meminta Alternatif Lebih Nyaman (<1,5 km)
        U->>UI: Klik tab/kartu Alternatif Kawasan
        UI->>API: POST /api/v1/alternatives (max_shift_meters=1500)
        API->>SP: find_alternatives(req)
        SP->>DUCK: Pindai sel H3 dalam radius 1.500 m
        DUCK-->>SP: Kandidat sel tetangga
        SP-->>API: AlternativeResponse (fit_gain & top_deltas)
        API-->>UI: HTTP 200 AlternativeResponse
        UI-->>U: Render AlternativeCard
    end
```

#### SEQ-03: Agent Create Listing -> Auto-Snap H3 -> Pending Queue -> Admin Approve -> Public Map

```mermaid
sequenceDiagram
    autonumber
    actor AGT as ACT-03 Agen Properti
    participant AUI as AgentDashboardModal (UI-04)
    participant LAPI as Listings Router (API-20)
    participant SP as SpatialService / DuckDB
    participant PG as PostgreSQL (ENT-PG-03)
    actor ADM as ACT-04 Administrator
    participant MAPI as Admin Router (API-23, API-24)

    AGT->>AUI: Isi form listing baru + titik koordinat
    AUI->>LAPI: POST /api/v1/agent/listings (Bearer JWT agent)
    LAPI->>LAPI: Verifikasi JWT & role agent
    LAPI->>SP: snap_to_nearest_h3(lat, lon)
    SP-->>LAPI: h3_id, kabupaten_kota, kecamatan, kelurahan
    LAPI->>PG: INSERT property_listings (moderation_status = pending)
    PG-->>LAPI: PropertyListing tersimpan
    LAPI-->>AUI: HTTP 201 PropertyListingOut (pending)
    AUI-->>AGT: Tampilkan status menunggu moderasi

    ADM->>MAPI: GET /api/v1/admin/listings (Bearer JWT admin)
    MAPI->>PG: SELECT property_listings ORDER BY pending FIRST
    PG-->>MAPI: Antrean listing pending
    MAPI-->>ADM: Tampilkan daftar moderasi di UI-05

    ADM->>MAPI: PATCH /api/v1/admin/listings/{id}/moderate (approved + note)
    MAPI->>PG: UPDATE moderation_status = approved, moderation_note
    PG-->>MAPI: Listing terbarui
    MAPI-->>ADM: HTTP 200 PropertyListingOut (approved)
    Note over PG: Listing kini langsung tampil pada API-11, API-12, dan API-13 publik
```

#### SEQ-04: Pelacakan Lead Click & Pengalihan Kontak Agen WhatsApp

```mermaid
sequenceDiagram
    autonumber
    actor U as ACT-01/02 Pengguna
    participant UI as InspectorDrawer / ListingCard (UI-02)
    participant API as Listings Router (API-14)
    participant AUTH as AuthService (Optional JWT)
    participant PG as PostgreSQL (ENT-PG-03, ENT-PG-04)

    U->>UI: Klik tombol Hubungi Agen (WhatsApp)
    UI->>API: POST /api/v1/listings/{listing_id}/lead-click (Optional Bearer JWT)
    API->>AUTH: get_optional_user(credentials)
    AUTH-->>API: User atau None (jika guest)
    API->>PG: SELECT property_listings WHERE id = listing_id AND moderation_status = approved

    alt Listing Tidak Ditemukan / Belum Approved
        PG-->>API: None
        API-->>UI: HTTP 404 Not Found
    else Listing Valid
        PG-->>API: PropertyListing (contact_url)
        API->>PG: INSERT lead_clicks (listing_id, user_id, source, clicked_at)
        API->>PG: SELECT COUNT(*) FROM lead_clicks WHERE listing_id = listing_id
        PG-->>API: total_clicks terbarui
        API-->>UI: HTTP 200 LeadClickResponse (contact_url, total_clicks)
        UI-->>U: Buka tautan WhatsApp / kontak agen pada tab baru
    end
```

#### SEQ-05: Kurasi Verified Anchor oleh Admin & Sinkronisasi Spasial

```mermaid
sequenceDiagram
    autonumber
    actor ADM as ACT-04 Administrator
    participant UI as AdminDashboardModal (UI-05)
    participant API as Admin Router (API-25, API-26)
    participant SP as SpatialService / DuckDB (ENT-DUCK-01)
    participant PG as PostgreSQL (ENT-PG-02)

    ADM->>UI: Buka tab Kurasi Anchor & isi nama, alias, kategori, lat/lon
    UI->>API: POST /api/v1/admin/anchors (Bearer JWT admin)
    API->>API: Validasi JWT & role admin
    API->>PG: Cek keunikan slug pada anchor_landmarks

    alt slug Sudah Terdaftar
        PG-->>API: Duplikat ditemukan
        API-->>UI: HTTP 409 Conflict
    else slug Unik
        API->>SP: snap_to_nearest_h3(lat, lon)
        SP-->>API: h3_id & kabupaten_kota aktif
        API->>PG: INSERT anchor_landmarks (is_verified=true, h3_id, created_by_user_id)
        PG-->>API: AnchorLandmark tersimpan
        API-->>UI: HTTP 201 AnchorLandmarkOut
        UI-->>ADM: Tampilkan anchor baru pada daftar terverifikasi
        Note over PG: Anchor langsung terbaca oleh API-03 (/anchors), API-07 (/search), dan API-11 (/search/nl)
    end
```

### 3.3.3 State Diagram: Siklus Hidup Listing Properti (`BP-06` & `BP-07`)

Diagram berikut mengunci aturan transisi status moderasi dan ketersediaan entitas `property_listings` (`ENT-PG-03`), termasuk aturan pengamanan `GAP-04` agar suntingan substantif pada *listing* yang sudah tayang kembali melalui antrean moderasi `pending`.

```mermaid
stateDiagram-v2
    [*] --> Pending : Agen kirim listing baru (POST /agent/listings)
    Pending --> Approved_Tersedia : Admin setujui (PATCH /admin/listings/{id}/moderate)
    Pending --> Rejected : Admin tolak + catatan moderasi
    Rejected --> Pending : Agen perbaiki & kirim ulang (PATCH /agent/listings/{id})
    Approved_Tersedia --> Pending : Agen ubah atribut substantif (harga/lokasi/luas)
    Approved_Tersedia --> Approved_Tersewa : Agen tandai tersewa
    Approved_Tersedia --> Approved_Terjual : Agen tandai terjual
    Approved_Tersewa --> Approved_Tersedia : Agen buka kembali ketersediaan
    Approved_Tersedia --> [*] : Agen hapus listing (DELETE -> HTTP 204)
    Pending --> [*] : Agen hapus listing (DELETE -> HTTP 204)
    Rejected --> [*] : Agen hapus listing (DELETE -> HTTP 204)
```
