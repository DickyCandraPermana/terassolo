# Laporan Audit Kesenjangan (*Gap Analysis*): Proposal TA vs. Sistem TerasSolo Saat Ini

**Tanggal Audit:** 29 Desember 2026  
**Repositori Diaudit:** `d:\semester 6\ta-ideas-plans\geopulse-alt`  
**Dokumen Acuan:**
- Proposal Disetujui: `Draft_Proposal_TerasSolo_V3424022.pdf` (35 halaman)
- Dokumen Handover: [CONTEXT_HANDOVER_MIGRASI_TERASSOLO.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/CONTEXT_HANDOVER_MIGRASI_TERASSOLO.md)
- Inventaris Terstruktur: [00-codebase-inventory.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/00-codebase-inventory.json)

---

## 1. Ringkasan Eksekutif & Tingkat Kesiapan (*Readiness*)

Audit menyeluruh telah dilakukan terhadap seluruh berkas `backend/`, `alembic/`, `pipelines/`, `frontend/src/`, `tests/`, konfigurasi kontainer/CI (`Dockerfile`, `docker-compose.yml`, `.github/workflows/ci-cd.yml`), serta inspeksi langsung basis data analitik (`data/processed/terassolo.duckdb`) dan transaksional (`data/terassolo_app.db`).

Secara keseluruhan, fondasi fungsional TerasSolo sudah mencapai **~75% kesiapan menyeluruh** (sekitar **84% pada level prototipe kode lokal**, namun baru **~66% pada kesiapan produksi, pengujian menyeluruh, dan pemenuhan seluruh indikator keberhasilan proposal**). Seluruh **14/14 tes `pytest -v` lulus** dalam 9,01 detik, tetapi terdapat **5 celah kritis (`P0`)** yang wajib ditangani sebelum *deployment* produksi atau seminar hasil/ujian TA.

### Tabel Kesiapan per Subsistem

| No | Subsistem | Kesiapan | Status Dominan | Ringkasan Kondisi Aktual |
| :-: | :--- | :-: | :--- | :--- |
| 1 | **Data Geospasial & DuckDB Spatial** | **92%** | `IMPLEMENTED` | 7 tabel lengkap (`2.262` sel H3 Res-9, `25.333` POI, `1.776` segmen jalan, `7` titik macet/KA, `5` klaster K-Means). Kurang verifikasi lapangan 15–20 *anchor*. |
| 2 | **Scoring Aditif & Area Intelligence** | **90%** | `IMPLEMENTED` | Persamaan (3.1) terverifikasi aditif (`50 + Σkontribusi == fit_score`), 3 profil, *multi-anchor* 1–4 titik, alternatif `< 1,5 km`, *checklist* survei. Latensi hangat `/hexgrid` `109,96 ms` (sedikit di atas target `< 100 ms`). |
| 3 | **Natural Language Query (LLM + Fallback + Relaxation)** | **65%** | `PARTIAL / PROTOTYPE` | Validasi Pydantic, *fallback* deterministik (`109/109` slot pada 35 prompt), *constraint relaxation*, & 0% halusinasi berjalan baik. **Belum** ada hasil uji API LLM sungguhan, prompt LLM memotong daftar *anchor* (`[:24]` dari 32), dan `unresolved_anchors` selalu `[]`. |
| 4 | **Arsitektur Multi-Role, Auth & CRUD Listing** | **75%** | `PARTIAL / PROTOTYPE` | 4 tabel SQLAlchemy + Alembic `0001`, Argon2id + JWT RBAC, isolasi lintas agen, moderasi admin, dan *lead click* teruji. Belum ada `/auth/refresh`, *logout* tidak mencabut JWT aktif, `is_dummy=True` di-*hardcode*, dan *edit* listing terverifikasi tidak kembali ke `pending`. |
| 5 | **Frontend UI & Peta Interaktif** | **82%** | `PARTIAL / PROTOTYPE` | MapLibre + Deck.gl 3D H3, 2 tampilan SPA (`/` & `/cek-lokasi`), 12 komponen lengkap. Ada **bug P0** saat `DELETE` (`204 No Content` di-*parse* `.json()`), kredensial demo ter-*bundle* di `AuthModal.tsx`, dan belum ada form *edit* lengkap di dasbor agen/admin. |
| 6 | **Pengujian, CI/CD & Deployment (PostgreSQL/Docker)** | **45%** | `DRIFT / MISSING` | `pytest` 14/14 lulus, namun `Dockerfile` & `requirements-prod.txt` **rusak** untuk fitur *multi-role*/NL, belum ada `postgres:16` di `docker-compose.yml`/CI, **Vitest belum terpasang**, dan pengujian UAT/SUS/Black-Box/Lapangan belum dieksekusi. |
| - | **Total Kesiapan Terbobot** | **75%** | `PARTIAL / PROTOTYPE` | Siap untuk demo lokal; butuh remediasi P0-P1 untuk produksi VPS & pemenuhan target Bab 1.7 / Bab 3.5 Proposal. |

---

## 2. Baseline Verifikasi Aktual

### 2.1 Status Git & Kebersihan Repositori
- **Perubahan belum di-*commit* (`git status -s`):** **11 berkas dimodifikasi** (`backend/main.py`, `backend/schemas.py`, `docker-compose.yml`, `requirements.txt`, dan 7 berkas `frontend/src/`) serta **18 berkas/direktori baru (*untracked*)** untuk fitur *multi-role*, Alembic, *seeder*, evaluasi NL, dan modal UI.

### 2.2 Baseline Pengujian Otomatis (`pytest -v`)
- **Hasil:** `14 passed in 9.01s` (Python 3.13.2, pytest 9.0.1).
  - [test_api.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/tests/test_api.py): 5/5 lulus (health, profiles, methodology, anchors, hexgrid dynamic anchor, additive invariant, roads, multi-anchor 1–4 + validasi 422).
  - [test_multirole_and_nl.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/tests/test_multirole_and_nl.py): 7/7 lulus (reject admin register, RBAC user & cross-agent isolation, lifecycle moderasi + lead click + availability, NL search SMA 1 relaxation + zero hallucination, multi-constraint NL, admin anchor CRUD, area summary + smoke latency).
  - [test_pipeline_invariants.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/tests/test_pipeline_invariants.py): 2/2 lulus (cakupan Solo Raya & west strip, K-Means archetypes + orphan check + koridor jalan).
- **Vitest (Frontend):** **0 tes**, karena paket `vitest` tidak ada di [frontend/package.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/frontend/package.json).

### 2.3 Inspeksi Basis Data Aktual
- **DuckDB (`data/processed/terassolo.duckdb`, 7 tabel):**
  - `h3_cells`: **2.262** baris (52 kolom) dengan sebaran Kota Surakarta `469`, Kab. Sukoharjo `1.059`, Kab. Karanganyar `506`, Kab. Boyolali `228`.
  - `poi_entities`: **25.333** baris (15 kolom) lintas 8 grup (`other`: 9.321, `food`: 6.369, `retail`: 4.265, `education`: 2.076, `health`: 1.360, `worship`: 1.163, `transit`: 502, `kos`: 277).
  - `official_roads`: **1.776** baris; `bottleneck_points`: **7** baris; `cluster_metrics`: **5** klaster (`Silhouette = 0,1810`, `Davies-Bouldin = 1,6762`, `Calinski-Harabasz = 709,13`); `anchor_presets`: **9** baris; `admin_boundary`: **1** baris.
- **SQLite Transaksional (`data/terassolo_app.db`, Alembic rev `0001_initial_multirole_listings`):**
  - `users`: **4** baris (`1` admin, `2` agent, `1` user).
  - `anchor_landmarks`: **32** baris terverifikasi.
  - `property_listings`: **120** baris (`116` approved, `4` pending; semua `tersedia`; distribusi: Surakarta `50`, Sukoharjo `29`, Karanganyar `27`, Boyolali `14`; tipe: rumah jual `41`, tanah jual `27`, kos sewa `21`, kontrakan sewa `20`, rumah sewa `11`).
  - `lead_clicks`: **0** baris.

### 2.4 Pengukuran Latensi Lokal Hangat (*Warm Local Benchmark*)
- `GET /api/v1/hexgrid` (2.262 sel): **`109,96 ms`** *(melebihi target proposal `< 100 ms`)*.
- `GET /api/v1/inspect/{h3_id}`: **`29,52 ms`** *(memenuhi target `< 100 ms`)*.
- `POST /api/v1/search/nl` (mode `deterministic_fallback`, rata-rata 35 prompt pada [nl_eval_report.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/data/processed/nl_eval_report.json)): **`70,06 ms`** *(memenuhi target `< 3.000 ms`, tetapi belum diuji bersama latensi jaringan API LLM sungguhan)*.

---

## 3. Matriks Perbandingan Fitur: Proposal vs. Sistem Aktual

| Kategori | Spesifikasi Proposal (`Draft_Proposal_TerasSolo_V3424022.pdf`) | Implementasi Aktual di `geopulse-alt` | Status | Bukti & Catatan Kesenjangan |
| :--- | :--- | :--- | :---: | :--- |
| **Cakupan Spasial** | 2.262 sel H3 Res-9 (469 Surakarta, 1.059 Sukoharjo, 506 Karanganyar, 228 Boyolali) (Bab 3.1) | Tepat 2.262 sel dengan distribusi identik di `terassolo.duckdb` | `IMPLEMENTED` | Terverifikasi lewat query DuckDB & `tests/test_pipeline_invariants.py`. |
| **Sumber Data Open Source** | Overture 2026-11-18.0, Foursquare OS 2026-11-17, OSM Overpass, Geoportal WFS & BPBD, Perwali 24/2024, WorldPop 2025, VIIRS NTL 2025 (25.333 POI) (Tabel 3.1) | Seluruh berkas mentah tersedia di `data/raw/` & teragregasi ke 25.333 POI di `poi_entities` | `IMPLEMENTED` | [build_terassolo_db.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/pipelines/build_terassolo_db.py) & `poi_entities` (25.333 baris). |
| **Skor Aditif 5 Pilar (Persamaan 3.1)** | $S = 50 + \sum_{k=1}^{5} w_k (s_k - 50)$ untuk 3 profil (`keluarga_muda`, `pekerja_muda`, `perantau_awal`) (Bab 3.4.2) | Diimplementasikan persis di [spatial.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/backend/services/spatial.py#L202-L320) & diuji invarian aditif `<= 0.25` | `IMPLEMENTED` | Teruji di `test_api.py:55-64` & mendukung 1–4 *anchor* sekaligus. |
| **Deteksi 7 Simpul Macet / KA & Alternatif `< 1,5 km`** | 7 simpul (termasuk Pasar Nongko, Tugu Kartasura, Flyover Palur) + saran geser `< 1,5 km` (Bab 3.4.2) | 7 baris di `bottleneck_points`, deteksi jarak tegak lurus rute `<= 550 m`, dan `POST /api/v1/alternatives` | `IMPLEMENTED` | [spatial.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/backend/services/spatial.py#L653-L815). |
| **Klasterisasi K-Means ($k=5$)** | 5 karakter kawasan + evaluasi Silhouette & Davies-Bouldin (Bab 3.4.2) | 5 klaster identik di `cluster_metrics` + ditampilkan di `MethodologyModal.tsx` | `IMPLEMENTED` | `Silhouette=0,1810`, `DBI=1,6762`, `CH=709,13`. |
| **Kurasi Anchor Terverifikasi** | Tabel *anchor* terverifikasi untuk menekan *geocoding noise* + CRUD admin (Bab 3.4.1 & 3.1) | 32 *anchor* di `anchor_landmarks`, `GET/POST/DELETE /api/v1/admin/anchors` | `PARTIAL / PROTOTYPE` | Belum ada `PATCH /api/v1/admin/anchors/{id}` untuk sunting *anchor* di backend maupun UI. |
| **Data Listing Simulasi** | 100–150 data simulasi lintas 4 wilayah & 4 tipe (`rumah`, `kontrakan`, `tanah`, `kos`) tanpa *scraping* (Bab 1.5 & 3.4.1) | 120 *listing* terkalibrasi biaya lokal di [seed_app_db.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/pipelines/seed_app_db.py) | `IMPLEMENTED` | 116 `approved` + 4 `pending` untuk demo moderasi. |
| **NL Query: LLM Structured JSON + Pydantic** | LLM menerjemahkan kalimat bebas ke JSON tervalidasi Pydantic, 0% halusinasi (Bab 1.5, 2.1.5, 3.4.2) | `_try_llm_parse` (OpenAI/Gemini) + `ParsedSpatialQuery` di [nl_search.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/backend/services/nl_search.py#L210-L282) | `PARTIAL / PROTOTYPE` | **Belum diuji dengan API LLM sungguhan**; prompt hanya mengirim `landmarks[:24]` (8 *anchor* terpotong); `unresolved_anchors` selalu `[]`. |
| **NL Query: Fallback Deterministik & Constraint Relaxation** | Fallback otomatis saat API LLM mati + pelonggaran syarat bertahap dengan alasan transparan (Bab 3.4.2) | `parse_query_deterministic` (109/109 slot pada 35 prompt) + 5 tahap *relaxation* di `execute_nl_search` | `IMPLEMENTED` | Teruji di `test_multirole_and_nl.py` & `eval_nl_search.py` (16/35 prompt *relaxed*, 0 halusinasi). |
| **Arsitektur Multi-Role (RBAC JWT)** | Pemisahan `user`, `agent`, `admin`, isolasi hak akses, autentikasi JWT (Bab 1.5, 3.1, 3.3) | Argon2id + HS256 JWT + `require_roles` + kepemilikan listing agen | `PARTIAL / PROTOTYPE` | Refresh cookie dibuat tapi `/auth/refresh` **tidak ada**; `logout` tidak naikkan `token_version`; kredensial demo di-*hardcode* di `AuthModal.tsx`. |
| **Manajemen Listing Agen & Moderasi Admin** | CRUD listing agen, update status terjual/tersewa, *lead click*, moderasi admin (Bab 1.5, 3.1, 3.2) | Endpoint lengkap di `listings.py` & `admin.py`, modal di `AgentDashboardModal` & `AdminDashboardModal` | `PARTIAL / PROTOTYPE` | **Bug P0**: `DELETE` gagal di UI (`res.json()` pada `204`); tidak ada form *edit* detail listing di UI agen; `is_dummy=True` di-*hardcode*; edit listing terverifikasi tidak reset ke `pending`. |
| **Basis Data Dual-Store (DuckDB + PostgreSQL 16)** | DuckDB Spatial (read-only) + PostgreSQL 16 (Alembic) (Bab 3.3 & Tabel 3.2) | DuckDB berjalan; SQLAlchemy & Alembic `0001` ada, tetapi `docker-compose.yml` & CI hanya pakai SQLite | `MISSING` | Belum ada layanan `postgres:16` di `docker-compose.yml` dan belum ada verifikasi migrasi pada PostgreSQL 16. |
| **Frontend UI & Peta Interaktif** | React 19, TypeScript, Tailwind, MapLibre GL, Deck.gl, Area Insight, Komparasi, Dashboard peran (Tabel 3.2) | Seluruh stack & 12 komponen aktif (termasuk `NaturalSearchBar`, `InspectorDrawer` 3 tab, `CompareModal`, KML & WA export) | `IMPLEMENTED` | Catatan: `api.ts` bug 204, `App.tsx` tidak verifikasi token awal via `/auth/me`, copy `brand.ts` masih mencantumkan `"Nama sementara"`. |
| **Automated Testing (pytest + Vitest + CI)** | `pytest`, `Vitest`, dan `GitHub Actions` (Tabel 3.2, Bab 3.5, Tabel 3.3) | `pytest` 14/14 lulus di lokal & CI; **Vitest tidak ada sama sekali** | `PARTIAL / PROTOTYPE` | Perlu instalasi Vitest + komponen/API unit test + step CI di `.github/workflows/ci-cd.yml`. |
| **Performa Lokal (`< 100 ms` & `< 3 dtk`)** | Loading peta & *inspect* `< 100 ms` lokal; NL query `< 3 detik` (Bab 1.7 & Tabel 3.3) | *Inspect* `29,52 ms` (lulus); *Hexgrid* `109,96 ms` (**sedikit di atas 100 ms**); NL fallback `70,06 ms` | `PARTIAL / PROTOTYPE` | `/hexgrid` perlu optimasi serialisasi/vektorisasi agar konsisten `< 100 ms` pada mesin lokal. |
| **Deployment Docker & VPS** | Docker Compose & VPS (`https://terassolo.thearinazs.my.id`) (Tabel 3.2) | `Dockerfile` & `requirements-prod.txt` **tidak sinkron** dengan perubahan *multi-role*/NL | `DRIFT / INCONSISTENT` | `requirements-prod.txt` kurang 6 paket kritis; `Dockerfile` tidak menyalin `pipelines/` & `alembic/`. |
| **Evaluasi Empiris (Black-Box, Lapangan, UAT/SUS)** | Black-box 3 peran, audit lapangan 15–20 *anchor*/kawasan, UAT + SUS 10–20 responden (`>= 68`) (Bab 1.7 & 3.5) | Belum ada artefak/hasil evaluasi empiris di repositori | `MISSING` | Dijadwalkan Feb–Mei 2027 (Tabel 3.4), namun instrumen & skrip benchmark perlu disiapkan lebih awal. |
| **Dokumentasi & Kebersihan Repo** | Narasi tunggal TA TerasSolo tanpa jejak eksperimen lama/LokaPas/SHAP (Handover Bag. 2 & 5) | `README.md` masih menyebut adaptasi `geopulse-solo` & `Silhouette=0,1810`; `requirements.txt` masih memuat `xgboost` & `shap` | `DRIFT / INCONSISTENT` | Perlu pembersihan `README.md`, `requirements.txt`, `frontend/package.json`, & `brand.ts`. |

---

## 4. Analisis Celah *Prototype-to-Production*

Selain kesesuaian fitur proposal, audit kode menemukan celah rekayasa penting yang membedakan prototipe lokal dari sistem siap produksi (dipetakan ke ID kanonik `GAP-01` s.d. `GAP-10` pada `knowledge-graph.json`):

1. **Kegagalan Build/Boot Kontainer Produksi (`P0` / `GAP-08`):**
   - [requirements-prod.txt](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/requirements-prod.txt) hanya berisi 5 paket (`fastapi`, `uvicorn`, `duckdb`, `h3`, `pydantic`). Modul baru membutuhkan `sqlalchemy`, `alembic`, `PyJWT`, `argon2-cffi`, `psycopg[binary]`, dan `httpx`.
   - [Dockerfile](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/Dockerfile#L18-L20) hanya menyalin `backend/`, padahal [backend/main.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/backend/main.py#L61) mengimpor `pipelines.seed_app_db` di dalam `lifespan`. Jika dijalankan di VPS dengan database baru, container akan langsung *crash*.
2. **Bug Runtime `204 No Content` pada Operasi Hapus (`P0` / `GAP-09`):**
   - [frontend/src/lib/api.ts](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/frontend/src/lib/api.ts#L42-L58) selalu memanggil `res.json()` pada fungsi `requestJson()`. Saat `deleteAgentListing` (`line 318`) atau `deleteAdminAnchor` (`line 352`) menerima HTTP `204 No Content`, browser melempar `SyntaxError: Unexpected end of JSON input`, sehingga modal menampilkan pesan galat palsu dan tidak me-*refresh* daftar.
3. **Kesenjangan Keamanan & Siklus Hidup Autentikasi (`P1` / `GAP-04`):**
   - `AuthModal.tsx:13-17` menyimpan kata sandi demo *plaintext* (termasuk akun `admin@terassolo.local`) langsung di *bundle* produksi. Seharusnya dibatasi pada `import.meta.env.DEV` atau variabel lingkungan non-produksi.
   - Cookie `terassolo_refresh` diterbitkan, tetapi endpoint `POST /api/v1/auth/refresh` belum dibuat; `POST /api/v1/auth/logout` tidak menaikkan `User.token_version` sehingga *access token* lama tetap sah hingga 60 menit.
   - `PATCH /api/v1/agent/listings/{id}` tidak mengembalikan `moderation_status` ke `"pending"` saat agen mengubah isi/harga listing yang sudah `"approved"`.
   - Belum ada *rate limiting* pada endpoint login/register maupun `/api/v1/search/nl` (berisiko boros kuota API LLM di VPS publik).
4. **Kesenjangan Kualitas & Performa NL Search (`P0`/`P1` / `GAP-01`, `GAP-10`):**
   - `_try_llm_parse` di [nl_search.py](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/backend/services/nl_search.py#L217) hanya mengirim 24 *anchor* pertama (`landmarks[:24]`) dari 32 *anchor* terverifikasi.
   - `execute_nl_search` memanggil `spatial_service.get_hexgrid()` hingga 2 kali per kueri, sementara satu kali panggilan `get_hexgrid()` sendiri memakan `109,96 ms` karena iterasi 2.262 sel dan instansiasi objek Pydantic di Python murni.

---

## 5. Peta Jalan Remediasi Terprioritas (*Prioritized Remediation Roadmap*)

### Tahap 1: Perbaikan Kritis / Blocker (`P0`, Target: Segera sebelum Commit & Deploy)
1. **Perbaiki Packaging Docker, PostgreSQL 16, & Uji Migrasi Alembic (`GAP-08`):** Sinkronkan `requirements-prod.txt` dengan seluruh dependensi *runtime* (`sqlalchemy`, `alembic`, `PyJWT`, `argon2-cffi`, `psycopg[binary]`, `httpx`), salin `alembic.ini`, `alembic/`, dan `pipelines/seed_app_db.py` ke `Dockerfile`, tambahkan layanan `postgres:16-alpine` pada `docker-compose.yml` (`ENV=production`, `REQUIRE_JWT_SECRET=true`), lalu tambahkan *job* uji `alembic upgrade head` + `pytest` terhadap PostgreSQL 16 di `.github/workflows/ci-cd.yml`.
2. **Perbaiki Bug `204 No Content` Frontend (`GAP-09`):** Tangani `res.status === 204` di `requestJson()` pada [frontend/src/lib/api.ts](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/frontend/src/lib/api.ts#L42-L58) agar `DELETE` mengembalikan `undefined as T` tanpa memanggil `res.json()`.
3. **Pasang Vitest & Tes Komponen Inti (`GAP-02`):** Tambahkan `vitest`, `@testing-library/react`, `jsdom` ke `frontend/package.json`, tulis minimal tes unit untuk `api.ts` (termasuk 204), `auth.ts`, `NaturalSearchBar.tsx`, dan `AuthModal.tsx`, lalu integrasikan `pnpm test` ke CI.
4. **Perbaiki Prompt LLM & Jalankan Evaluasi API LLM Riil (`GAP-01`):** Ubah `landmarks[:24]` menjadi seluruh daftar *anchor* terverifikasi (atau *top-K* relevan), isi `unresolved_anchors` untuk entitas di luar katalog, jalankan `pipelines/eval_nl_search.py` memakai API LLM sungguhan (`GEMINI_API_KEY` / `OPENAI_API_KEY`), dan simpan laporan komparasi `llm_structured` vs. `deterministic_fallback`.

### Tahap 2: Pemenuhan Target Proposal & Penguatan Keamanan (`P1`, Target: Sprint Persiapan Sempro-Semhas)
5. **Optimasi Latensi `/api/v1/hexgrid` ke `< 100 ms` (`GAP-10`):** Hindari instansiasi ganda `get_hexgrid()` di `nl_search.py` dan optimalkan komputasi skor 2.262 sel (mis. *vectorized numpy* atau *cache* subskor statis non-anchor per sel/profil) hingga latensi hangat konsisten `< 60 ms`.
6. **Lengkapi Siklus Auth & Keamanan Multi-Role (`GAP-04`):**
   - Implementasikan `POST /api/v1/auth/refresh`, naikkan `token_version` saat `logout`, dan verifikasi sesi lewat `/api/v1/auth/me` saat `App.tsx` dimuat.
   - Sembunyikan tombol akun demo di `AuthModal.tsx` di balik flag `import.meta.env.DEV` / `VITE_ENABLE_DEMO_ACCOUNTS`.
   - Set `is_dummy=False` untuk input agen riil (atau kontrol eksplisit), kembalikan `moderation_status="pending"` saat agen mengubah atribut substantif listing yang sudah disetujui, serta tambahkan *rate limiting* ringan pada `/auth/*` & `/search/nl`.
7. **Sinkronisasi Dokumentasi, Entitas Audit, & Commit Bersih (`GAP-05`, `GAP-06`):** Perbarui `README.md`, hapus `xgboost`/`shap` yang tidak terpakai dari `requirements.txt`, ubah nama paket `frontend/package.json` menjadi `terassolo-frontend`, rapikan `brand.ts`, implementasikan migrasi `0002` (`nl_query_logs`, `saved_comparisons`), serta lengkapi catatan asimetri data spasial resmi di luar Surakarta.
8. **Eksekusi Validasi Empiris TA (`GAP-07`):** Susun & jalankan skrip *benchmark* performa formal, lembar uji *black-box* 3 peran, survei verifikasi lapangan 15–20 *anchor*/kawasan Solo Raya, serta sesi UAT + kuesioner SUS (10–20 responden, target `>= 68`).

### Tahap 3: Penyempurnaan UX & Skalabilitas Produksi (`P2`, Target: Finalisasi Pra-Sidang)
9. **Kelengkapan CRUD Admin, Agen, & Ekspor WhatsApp (`GAP-03`):** Tambahkan `PATCH /api/v1/admin/anchors/{id}`, form sunting *anchor* di `AdminDashboardModal`, form sunting atribut lengkap listing di `AgentDashboardModal`, paginasi (`offset`/`limit`) pada daftar listing, serta penyempurnaan ekspor ringkasan survei WhatsApp.
