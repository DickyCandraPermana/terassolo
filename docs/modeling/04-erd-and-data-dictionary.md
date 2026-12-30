# BAB III.4: Pemodelan Basis Data Dual-Store (ERD, Kamus Data, dan Rencana Migrasi)

Sistem **TerasSolo** menerapkan arsitektur penyimpanan ganda (*dual-store*) untuk memisahkan kebutuhan transaksional *multi-role* yang menuntut konsistensi ACID dari kebutuhan analitik geospasial baca-saja (*read-only*) yang menuntut latensi pembacaan sub-100 milidetik. Pengenal entitas pada dokumen ini (`ENT-PG-01` hingga `ENT-PG-06` dan `ENT-DUCK-01` hingga `ENT-DUCK-07`) mengacu langsung pada `knowledge-graph.json` dan `00-codebase-inventory.json`.

---

## 3.4.1 Entity Relationship Diagram (ERD) Dual-Store

### 1. ERD Basis Data Transaksional PostgreSQL 16 (`ENT-PG-01` hingga `ENT-PG-06`)

Basis data transaksional dikelola melalui SQLAlchemy 2.0 dan Alembic (revisi aktif `0001_initial_multirole_listings`). Empat tabel utama (`users`, `anchor_landmarks`, `property_listings`, `lead_clicks`) telah diimplementasikan penuh, sedangkan dua tabel tambahan (`nl_query_logs` dan `saved_comparisons`) merupakan usulan perluasan skema (`GAP-05`) untuk audit produksi NL Query dan penyimpanan komparasi pengguna terdaftar. Tautan logis lintas penyimpanan (*cross-store logical link*) menuju basis data analitik DuckDB dilakukan melalui kunci spasial `h3_id` (Uber H3 Resolusi 9).

```mermaid
erDiagram
    USERS ||--o{ PROPERTY_LISTINGS : "owns (agent_id)"
    USERS ||--o{ ANCHOR_LANDMARKS : "curates (created_by_user_id)"
    USERS ||--o{ LEAD_CLICKS : "triggers (user_id, nullable)"
    PROPERTY_LISTINGS ||--o{ LEAD_CLICKS : "receives (listing_id)"
    USERS ||--o{ NL_QUERY_LOGS : "submits (user_id, proposed)"
    USERS ||--o{ SAVED_COMPARISONS : "saves (user_id, proposed)"
    H3_CELLS_DUCKDB ||..o{ PROPERTY_LISTINGS : "logical_h3_link (h3_id)"
    H3_CELLS_DUCKDB ||..o{ ANCHOR_LANDMARKS : "logical_h3_link (h3_id)"

    USERS {
        varchar_36 id PK
        varchar_320 email UK
        varchar_200 full_name
        varchar_512 password_hash
        varchar_20 role "CHECK user|agent|admin"
        varchar_64 phone
        varchar_160 agency_name
        boolean is_active
        integer token_version
        timestamptz created_at
    }

    ANCHOR_LANDMARKS {
        varchar_36 id PK
        varchar_100 slug UK
        varchar_200 name
        text aliases_json
        varchar_64 category
        varchar_200 sublabel
        varchar_100 kabupaten_kota
        float lat
        float lon
        varchar_32 h3_id "Logical FK -> DuckDB h3_cells"
        boolean is_verified
        varchar_36 created_by_user_id FK "SET NULL"
        timestamptz created_at
        timestamptz updated_at
    }

    PROPERTY_LISTINGS {
        varchar_36 id PK
        varchar_36 agent_id FK "CASCADE"
        varchar_220 title
        varchar_24 property_type "CHECK rumah|kontrakan|tanah|kos"
        varchar_16 transaction_type "CHECK jual|sewa"
        bigint price_idr
        varchar_16 price_period "CHECK total|tahun|bulan"
        float land_area_m2
        float building_area_m2
        integer bedrooms
        integer bathrooms
        varchar_255 address_hint
        varchar_100 kabupaten_kota
        varchar_100 kecamatan_name
        varchar_100 kelurahan_name
        float lat
        float lon
        varchar_32 h3_id "Logical FK -> DuckDB h3_cells"
        text description
        varchar_500 contact_url
        varchar_24 availability_status "CHECK tersedia|terjual|tersewa"
        varchar_24 moderation_status "CHECK approved|pending|rejected"
        text moderation_note
        boolean is_dummy
        timestamptz created_at
        timestamptz updated_at
    }

    LEAD_CLICKS {
        varchar_36 id PK
        varchar_36 listing_id FK "CASCADE"
        varchar_36 user_id FK "SET NULL"
        varchar_48 source
        timestamptz clicked_at
    }

    NL_QUERY_LOGS {
        varchar_36 id PK "Proposed ENT-PG-05"
        varchar_36 user_id FK "SET NULL"
        text query_text
        varchar_32 parser_mode
        text parsed_json
        boolean relaxed
        integer exact_match_count
        float latency_ms
        timestamptz created_at
    }

    SAVED_COMPARISONS {
        varchar_36 id PK "Proposed ENT-PG-06"
        varchar_36 user_id FK "CASCADE"
        varchar_160 label
        varchar_32 profile
        text h3_ids_json
        text notes
        timestamptz created_at
    }

    H3_CELLS_DUCKDB {
        varchar_32 h3_id PK "External DuckDB Store (2.262 sel)"
        varchar zone_name
        varchar kabupaten_kota
    }
```

### 2. ERD Basis Data Analitik Spasial DuckDB (`ENT-DUCK-01` hingga `ENT-DUCK-07`)

Basis data analitik disimpan dalam berkas tunggal `data/processed/terassolo.duckdb` (5,5 MB) yang dibuka oleh `SpatialService` dalam mode `read_only=True`. Seluruh tabel dibangun secara deterministik melalui pipeline ETL offline (`pipelines/build_terassolo_db.py`) dan terhubung melalui kunci `h3_id` serta `archetype_id`.

```mermaid
erDiagram
    CLUSTER_METRICS ||--o{ H3_CELLS : "classifies (archetype_id)"
    H3_CELLS ||--o{ POI_ENTITIES : "contains (h3_id)"
    H3_CELLS ||--o{ ANCHOR_PRESETS : "snaps_to (h3_id)"

    H3_CELLS {
        varchar h3_id PK "2.262 sel H3 Res-9"
        varchar zone_name
        varchar kelurahan_name
        varchar kecamatan_name
        varchar kabupaten_kota
        varchar region_type "kota | penyangga"
        boolean is_kota_surakarta
        double lat
        double lon
        integer est_population
        double wp_pop_2025
        double viirs_ntl_2025
        integer building_count
        integer res_buildings
        integer comm_buildings
        double road_access_score
        double rdtr_res_share
        double perwali_nsr_jt
        integer bst_stops_500m
        double dist_river_m
        integer total_pois
        varchar flood_risk_level
        double flood_risk_score
        double cost_index
        varchar cost_tier
        integer archetype_id FK
        integer resolution "9"
    }

    POI_ENTITIES {
        varchar poi_id PK "25.333 POI ter-deduplikasi"
        varchar h3_id FK
        varchar name
        varchar basic_category
        varchar taxonomy_primary
        varchar amenity_group "8 kategori"
        double confidence
        double lat
        double lon
        varchar source
        varchar address
        varchar phone
        varchar website
        varchar social
        varchar updated_at
    }

    ANCHOR_PRESETS {
        varchar id PK "9 preset bawaan"
        varchar label
        varchar sublabel
        varchar category
        double lat
        double lon
        varchar h3_id FK
    }

    BOTTLENECK_POINTS {
        varchar id PK "7 simpul macet & rel KA"
        varchar name
        varchar kind
        double lat
        double lon
        varchar note
    }

    CLUSTER_METRICS {
        integer archetype_id PK "5 arketipe K-Means"
        varchar archetype_label
        varchar archetype_desc
        integer cell_count
        double avg_population
        double avg_res_buildings
        double avg_cost_index
        double avg_dist_ppk_km
        double silhouette_score
        double davies_bouldin_score
        double calinski_harabasz_score
        integer total_cells
    }

    ADMIN_BOUNDARY {
        varchar name PK "1 poligon Solo Raya"
        double area_km2
        text geojson
    }

    OFFICIAL_ROADS {
        varchar road_class "1.776 segmen jalan"
        varchar remark
        text geom_json
        varchar source
    }
```

---

## 3.4.2 Kamus Data Lengkap (Data Dictionary)

### A. Entitas Transaksional PostgreSQL 16 (`ENT-PG-01` hingga `ENT-PG-06`)

#### 1. `ENT-PG-01`: `users` (Status: Implemented, 4 baris seed awal)

| Nama Kolom | Tipe Data | Batasan / Indeks | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` (UUID v4) | Tidak | Pengenal unik akun pengguna. | `550e8400-e29b-41d4-a716-446655440000` |
| `email` | `VARCHAR(320)` | `UNIQUE`, `INDEX (ix_users_email)` | Tidak | Alamat surel unik untuk login. | `agen.solo@terassolo.id` |
| `full_name` | `VARCHAR(200)` | Default `""` | Tidak | Nama lengkap pengguna atau agen. | `Budi Santoso` |
| `password_hash` | `VARCHAR(512)` | - | Tidak | Hasil hash kata sandi menggunakan Argon2id. | `$argon2id$v=19$m=65536,t=3,p=4$...` |
| `role` | `VARCHAR(20)` | `CHECK IN ('user','agent','admin')`, `INDEX` | Tidak | Peran otorisasi RBAC pengguna. | `agent` |
| `phone` | `VARCHAR(64)` | Default `""` | Tidak | Nomor telepon atau WhatsApp kontak. | `6281234567890` |
| `agency_name` | `VARCHAR(160)` | Default `""` | Tidak | Nama kantor/agensi properti (khusus peran agen). | `Solo Raya Properti` |
| `is_active` | `BOOLEAN` | Default `true` | Tidak | Status keaktifan akun untuk validasi JWT. | `true` |
| `token_version` | `INTEGER` | Default `1` | Tidak | Nomor versi sesi untuk pencabutan token JWT. | `1` |
| `created_at` | `TIMESTAMPTZ` | Default UTC now | Tidak | Stempel waktu pendaftaran akun. | `2026-12-29T08:30:00Z` |

#### 2. `ENT-PG-02`: `anchor_landmarks` (Status: Implemented, 32 baris terverifikasi)

| Nama Kolom | Tipe Data | Batasan / Indeks | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` (UUID v4) | Tidak | Pengenal unik titik *anchor*. | `a1b2c3d4-...` |
| `slug` | `VARCHAR(100)` | `UNIQUE`, `INDEX` | Tidak | Pengenal teks ramah URL untuk pencocokan NL Query. | `uns-kentingan` |
| `name` | `VARCHAR(200)` | `INDEX` | Tidak | Nama resmi titik tujuan di Solo Raya. | `Universitas Sebelas Maret (UNS)` |
| `aliases_json` | `TEXT` | Default `"[]"` | Tidak | Array JSON alias pencarian (misal `["UNS","Kentingan"]`). | `["UNS", "Kampus Kentingan"]` |
| `category` | `VARCHAR(64)` | Default `"Kawasan"` | Tidak | Kategori fasilitas (Kampus, Sekolah, RS, Stasiun, Pusat Kota). | `Kampus` |
| `sublabel` | `VARCHAR(200)` | Default `""` | Tidak | Keterangan wilayah singkat di bawah nama. | `Jebres, Kota Surakarta` |
| `kabupaten_kota` | `VARCHAR(100)` | Default `"Kota Surakarta"` | Tidak | Wilayah administratif kabupaten/kota. | `Kota Surakarta` |
| `lat` | `DOUBLE PRECISION` | - | Tidak | Garis lintang geografis (WGS84). | `-7.5594` |
| `lon` | `DOUBLE PRECISION` | - | Tidak | Garis bujur geografis (WGS84). | `110.8565` |
| `h3_id` | `VARCHAR(32)` | `INDEX`, Logical FK DuckDB | Tidak | Indeks sel Uber H3 Res-9 hasil auto-snap. | `898d8a2a4c7ffff` |
| `is_verified` | `BOOLEAN` | Default `true` | Tidak | Penanda verifikasi kurasi admin. | `true` |
| `created_by_user_id` | `VARCHAR(36)` | `FK users.id ON DELETE SET NULL` | Ya | Referensi admin yang menambahkan *anchor*. | `550e8400-...` |
| `created_at` | `TIMESTAMPTZ` | Default UTC now | Tidak | Waktu pembuatan rekaman. | `2026-12-29T08:30:00Z` |
| `updated_at` | `TIMESTAMPTZ` | Auto-update UTC | Tidak | Waktu pembaruan terakhir. | `2026-12-29T09:00:00Z` |

#### 3. `ENT-PG-03`: `property_listings` (Status: Implemented, 120 baris sampel properti)

| Nama Kolom | Tipe Data | Batasan / Indeks | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` (UUID v4) | Tidak | Pengenal unik *listing* properti. | `7c9e6679-...` |
| `agent_id` | `VARCHAR(36)` | `FK users.id ON DELETE CASCADE`, `INDEX` | Tidak | Pemilik *listing* (agen/admin). | `550e8400-...` |
| `title` | `VARCHAR(220)` | - | Tidak | Judul ringkas properti. | `Rumah Minimalis 2 Lantai Dekat UNS` |
| `property_type` | `VARCHAR(24)` | `CHECK IN ('rumah','kontrakan','tanah','kos')`, `INDEX` | Tidak | Jenis properti hunian. | `rumah` |
| `transaction_type` | `VARCHAR(16)` | `CHECK IN ('jual','sewa')`, `INDEX` | Tidak | Jenis transaksi penawaran. | `jual` |
| `price_idr` | `BIGINT` | `INDEX` | Tidak | Harga penawaran dalam Rupiah. | `750000000` |
| `price_period` | `VARCHAR(16)` | `CHECK IN ('total','tahun','bulan')` | Tidak | Periode harga (total jual, per tahun, atau per bulan). | `total` |
| `land_area_m2` | `DOUBLE PRECISION` | `INDEX` | Tidak | Luas tanah dalam meter persegi. | `120.0` |
| `building_area_m2` | `DOUBLE PRECISION` | Default `0` | Tidak | Luas bangunan dalam meter persegi. | `90.0` |
| `bedrooms` | `INTEGER` | Default `0` | Tidak | Jumlah kamar tidur. | `3` |
| `bathrooms` | `INTEGER` | Default `0` | Tidak | Jumlah kamar mandi. | `2` |
| `address_hint` | `VARCHAR(255)` | Default `""` | Tidak | Petunjuk alamat umum (tanpa membocorkan PII). | `Jl. Ki Hajar Dewantara, Jebres` |
| `kabupaten_kota` | `VARCHAR(100)` | `INDEX` | Tidak | Kabupaten atau kota lokasi properti. | `Kota Surakarta` |
| `kecamatan_name` | `VARCHAR(100)` | Default `""` | Tidak | Nama kecamatan hasil auto-snap H3. | `Jebres` |
| `kelurahan_name` | `VARCHAR(100)` | Default `""` | Tidak | Nama kelurahan/desa hasil auto-snap H3. | `Jebres` |
| `lat` | `DOUBLE PRECISION` | - | Tidak | Koordinat lintang properti. | `-7.5562` |
| `lon` | `DOUBLE PRECISION` | - | Tidak | Koordinat bujur properti. | `110.8541` |
| `h3_id` | `VARCHAR(32)` | `INDEX`, Logical FK DuckDB | Tidak | Sel H3 Res-9 untuk integrasi Area Insight. | `898d8a2a4c7ffff` |
| `description` | `TEXT` | Default `""` | Tidak | Deskripsi spesifikasi dan keunggulan properti. | `Akses mobil simpangan, bebas banjir...` |
| `contact_url` | `VARCHAR(500)` | Default `""` | Tidak | Tautan kontak agen (misal `https://wa.me/...`). | `https://wa.me/6281234567890` |
| `availability_status` | `VARCHAR(24)` | `CHECK IN ('tersedia','terjual','tersewa')`, `INDEX` | Tidak | Status ketersediaan aktual unit. | `tersedia` |
| `moderation_status` | `VARCHAR(24)` | `CHECK IN ('approved','pending','rejected')`, `INDEX` | Tidak | Status moderasi admin sebelum tayang publik. | `approved` |
| `moderation_note` | `TEXT` | Default `""` | Tidak | Catatan persetujuan atau alasan penolakan admin. | `Data koordinat dan harga valid.` |
| `is_dummy` | `BOOLEAN` | Default `true` | Tidak | Penanda data sampel simulasi untuk kepatuhan UU PDP. | `true` |
| `created_at` | `TIMESTAMPTZ` | Default UTC now | Tidak | Stempel waktu unggah *listing*. | `2026-12-29T08:35:00Z` |
| `updated_at` | `TIMESTAMPTZ` | Auto-update UTC | Tidak | Stempel waktu pembaruan terakhir. | `2026-12-29T09:10:00Z` |

#### 4. `ENT-PG-04`: `lead_clicks` (Status: Implemented)

| Nama Kolom | Tipe Data | Batasan / Indeks | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` (UUID v4) | Tidak | Pengenal unik log klik kontak agen. | `9b1deb4d-...` |
| `listing_id` | `VARCHAR(36)` | `FK property_listings.id CASCADE`, `INDEX` | Tidak | Referensi *listing* yang diklik. | `7c9e6679-...` |
| `user_id` | `VARCHAR(36)` | `FK users.id SET NULL`, `INDEX` | Ya | Referensi pengguna terdaftar (NULL jika `guest`). | `NULL` |
| `source` | `VARCHAR(48)` | Default `"inspector"` | Tidak | Sumber komponen UI pemicu klik (`inspector`, `nl_search`, `map_pin`). | `inspector` |
| `clicked_at` | `TIMESTAMPTZ` | Default UTC now | Tidak | Waktu terjadinya klik tombol hubungi agen. | `2026-12-29T10:15:00Z` |

#### 5. `ENT-PG-05`: `nl_query_logs` (Status: Proposed, Migrasi 0002)

| Nama Kolom | Tipe Data | Batasan / Indeks | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` (UUID v4) | Tidak | Pengenal unik log pencarian bahasa alami. | `f47ac10b-...` |
| `user_id` | `VARCHAR(36)` | `FK users.id SET NULL`, `INDEX` | Ya | Referensi pengguna terdaftar (NULL jika `guest`). | `550e8400-...` |
| `query_text` | `TEXT` | - | Tidak | Teks asli prompt berbahasa Indonesia dari pengguna. | `Cari rumah aman banjir dekat UNS maks 800jt` |
| `parser_mode` | `VARCHAR(32)` | `INDEX` | Tidak | Mode parser aktif (`llm_structured` atau `deterministic_fallback`). | `llm_structured` |
| `parsed_json` | `TEXT` | - | Tidak | Serialisasi JSON `ParsedSpatialQuery` hasil validasi Pydantic. | `{"intent":"find_listing","max_price_idr":800000000}` |
| `relaxed` | `BOOLEAN` | Default `false`, `INDEX` | Tidak | Penanda apakah *constraint relaxation* aktif. | `false` |
| `exact_match_count` | `INTEGER` | Default `0` | Tidak | Jumlah *listing* yang cocok persis sebelum relaksasi. | `4` |
| `latency_ms` | `DOUBLE PRECISION` | - | Tidak | Waktu eksekusi end-to-end dalam milidetik. | `412.5` |
| `created_at` | `TIMESTAMPTZ` | `INDEX`, Default UTC now | Tidak | Stempel waktu permintaan pencarian. | `2026-12-29T10:20:00Z` |

#### 6. `ENT-PG-06`: `saved_comparisons` (Status: Proposed, Migrasi 0002)

| Nama Kolom | Tipe Data | Batasan / Indeks | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` (UUID v4) | Tidak | Pengenal unik sesi perbandingan tersimpan. | `e2f1a9c0-...` |
| `user_id` | `VARCHAR(36)` | `FK users.id CASCADE`, `INDEX` | Tidak | Pemilik sesi perbandingan (pengguna terdaftar). | `550e8400-...` |
| `label` | `VARCHAR(160)` | - | Tidak | Nama label sesi survei buatan pengguna. | `Kandidat Rumah Dekat UNS & RS Moewardi` |
| `profile` | `VARCHAR(32)` | - | Tidak | Profil pendatang yang digunakan saat membandingkan. | `keluarga_muda` |
| `h3_ids_json` | `TEXT` | - | Tidak | Array JSON berisi 2 hingga 3 pengenal sel `h3_id`. | `["898d8a2a4c7ffff","898d8a2a4d3ffff"]` |
| `notes` | `TEXT` | Default `""` | Tidak | Catatan pribadi hasil checklist survei lapangan. | `Cek lebar gang di sisi utara` |
| `created_at` | `TIMESTAMPTZ` | Default UTC now | Tidak | Waktu penyimpanan sesi komparasi. | `2026-12-29T10:30:00Z` |

---

### B. Entitas Analitik Spasial DuckDB (`ENT-DUCK-01` hingga `ENT-DUCK-07`)

#### 7. `ENT-DUCK-01`: `h3_cells` (2.262 baris, 52 kolom)

| Kelompok / Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `h3_id` | `VARCHAR` | `PRIMARY KEY` | Tidak | Pengenal unik heksagon Uber H3 Resolusi 9. | `898d8a2a4c7ffff` |
| `zone_name`, `kelurahan_name`, `kecamatan_name`, `kabupaten_kota` | `VARCHAR` | - | Tidak | Identitas administratif sel (4 wilayah Solo Raya). | `Jebres`, `Kota Surakarta` |
| `region_type`, `is_kota_surakarta` | `VARCHAR`, `BOOLEAN` | Enum `kota`/`penyangga` | Tidak | Klasifikasi administratif inti kota vs kabupaten sekitar. | `kota`, `true` |
| `lat`, `lon` | `DOUBLE` | - | Tidak | Koordinat sentroid heksagon H3 Res-9. | `-7.5594`, `110.8565` |
| `est_population`, `wp_pop_2025`, `wp_youth_15_34`, `wp_adult_35_59`, `wp_senior_60p`, `wp_youth_share`, `wp_senior_share` | `INTEGER` / `DOUBLE` | - | Tidak | Estimasi demografi dan struktur usia dari WorldPop 2025. | `2450`, `0.34` |
| `viirs_ntl_2025` | `DOUBLE` | - | Tidak | Intensitas cahaya malam VIIRS 2025 (proksi aktivitas/ketenangan). | `18.42` |
| `building_count`, `building_area_m2`, `res_buildings`, `comm_buildings`, `building_coverage` | `INTEGER` / `DOUBLE` | - | Tidak | Jumlah, luas, rasio tutupan, dan jenis bangunan permukiman/komersial. | `312`, `0.41` |
| `road_segments`, `major_roads`, `residential_roads`, `restricted_road_ratio`, `road_access_score` | `INTEGER` / `DOUBLE` | - | Tidak | Metrik konektivitas jalan, rasio gang sempit, dan skor akses mobil (0-100). | `28`, `78.5` |
| `rdtr_res_share`, `rdtr_comm_share`, `commercial_zone_tier`, `perwali_nsr_jt`, `bst_stops_500m` | `DOUBLE` / `VARCHAR` / `INTEGER` | - | Tidak | Data tata ruang RDTR, kelas komersial, NSR Perwali No. 24/2024, dan jumlah halte BST <500 m. | `0.72`, `4.5`, `2` |
| `dist_ppk_km`, `dist_campus_km`, `dist_river_m` | `DOUBLE` | - | Tidak | Jarak ke pusat kota (km), kampus utama (km), dan badan sungai terdekat (m). | `3.2`, `0.6`, `680.0` |
| `edu_1km`, `health_1km`, `food_1km`, `retail_1km`, `transit_1km`, `worship_1km`, `kos_1km`, `total_pois` | `INTEGER` | - | Tidak | Jumlah POI ter-deduplikasi dalam radius 1 km per kategori fasilitas harian. | `14`, `9`, `42`, `118` |
| `flood_risk_level`, `flood_risk_score`, `flood_note` | `VARCHAR`, `DOUBLE`, `VARCHAR` | Enum `rendah`/`sedang`/`tinggi` | Tidak | Kategori, skor numerik, dan catatan risiko banjir (BPBD/Geoportal + elevasi/sungai). | `rendah`, `12.0` |
| `cost_index`, `cost_tier` | `DOUBLE`, `VARCHAR` | - | Tidak | Indeks komposit biaya kawasan dan kelas keterjangkauan. | `54.2`, `Menengah` |
| `archetype_id`, `archetype_label`, `archetype_desc`, `resolution` | `INTEGER`, `VARCHAR`, `VARCHAR`, `INTEGER` | `FK cluster_metrics.archetype_id` | Tidak | Hasil segmentasi *K-Means* (k=5) dan resolusi grid (`9`). | `2`, `Hunian Tenang Sekitar Kampus`, `9` |

#### 8. `ENT-DUCK-02`: `poi_entities` (25.333 baris, 15 kolom)

| Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `poi_id` | `VARCHAR` | `PRIMARY KEY` | Tidak | Pengenal unik POI pasca deduplikasi lintas sumber. | `poi_ov_001928` |
| `h3_id` | `VARCHAR` | `FK h3_cells.h3_id` | Tidak | Sel H3 Res-9 tempat POI berada. | `898d8a2a4c7ffff` |
| `name` | `VARCHAR` | - | Tidak | Nama lokasi atau fasilitas umum. | `RSUD Dr. Moewardi` |
| `basic_category`, `taxonomy_primary` | `VARCHAR` | - | Ya | Klasifikasi kategori rinci dari sumber asli. | `hospital` |
| `amenity_group` | `VARCHAR` | 8 kategori baku | Tidak | Kelompok fasilitas (`food`, `retail`, `education`, `health`, `worship`, `transit`, `kos`, `other`). | `health` |
| `confidence` | `DOUBLE` | Rentang 0-1 | Ya | Tingkat kepercayaan rekaman sumber Overture/Foursquare. | `0.95` |
| `lat`, `lon` | `DOUBLE` | - | Tidak | Koordinat titik POI (WGS84). | `-7.5588`, `110.8415` |
| `source` | `VARCHAR` | - | Tidak | Sumber data asal (`overture`, `foursquare`, `osm`). | `overture` |
| `address`, `phone`, `website`, `social`, `updated_at` | `VARCHAR` | - | Ya | Atribut metadata kontak/alamat publik fasilitas. | `Jl. Kolonel Sutarto No. 132` |

#### 9. `ENT-DUCK-03`: `anchor_presets` (9 baris, 7 kolom)

| Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR` | `PRIMARY KEY` | Tidak | Pengenal preset bawaan DuckDB (fallback jika PG kosong). | `uns` |
| `label` | `VARCHAR` | - | Tidak | Nama titik tujuan utama Solo Raya. | `UNS Kentingan` |
| `sublabel` | `VARCHAR` | - | Tidak | Keterangan singkat wilayah. | `Jebres, Kota Surakarta` |
| `category` | `VARCHAR` | - | Tidak | Kategori titik tujuan. | `Kampus` |
| `lat`, `lon` | `DOUBLE` | - | Tidak | Koordinat preset titik tujuan. | `-7.5594`, `110.8565` |
| `h3_id` | `VARCHAR` | `FK h3_cells.h3_id` | Tidak | Sel H3 Res-9 terkait. | `898d8a2a4c7ffff` |

#### 10. `ENT-DUCK-04`: `bottleneck_points` (7 baris, 6 kolom)

| Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `VARCHAR` | `PRIMARY KEY` | Tidak | Pengenal unik simpul hambatan rute. | `bn_pasar_nongko` |
| `name` | `VARCHAR` | - | Tidak | Nama simpul rawan macet atau perlintasan KA. | `Perlintasan KA Pasar Nongko` |
| `kind` | `VARCHAR` | - | Tidak | Jenis simpul (`rail_crossing`, `intersection`, `corridor`). | `rail_crossing` |
| `lat`, `lon` | `DOUBLE` | - | Tidak | Koordinat titik simpul hambatan. | `-7.5579`, `110.8221` |
| `note` | `VARCHAR` | - | Tidak | Penjelasan konteks kepadatan jam sibuk/antrean palang KA. | `Antrean rutin saat jam berangkat sekolah dan kerja.` |

#### 11. `ENT-DUCK-05`: `cluster_metrics` (5 baris, 12 kolom)

| Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `archetype_id` | `INTEGER` | `PRIMARY KEY` | Tidak | Nomor klaster *K-Means* (0 hingga 4). | `0` |
| `archetype_label`, `archetype_desc` | `VARCHAR` | - | Tidak | Nama interpretatif dan uraian profil arketipe kawasan. | `Inti Kota Padat & Komersial` |
| `cell_count`, `total_cells` | `INTEGER` | - | Tidak | Jumlah sel dalam klaster dan total sel analisis (2.262). | `412`, `2262` |
| `avg_population`, `avg_res_buildings`, `avg_cost_index`, `avg_dist_ppk_km` | `DOUBLE` | - | Tidak | Nilai rata-rata indikator per klaster. | `3120.5`, `420.1`, `72.4`, `1.8` |
| `silhouette_score`, `davies_bouldin_score`, `calinski_harabasz_score` | `DOUBLE` | - | Tidak | Metrik kuantitatif kualitas pemisahan klaster *K-Means*. | Dihitung otomatis per build ETL |

#### 12. `ENT-DUCK-06`: `admin_boundary` (1 baris, 3 kolom)

| Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `name` | `VARCHAR` | `PRIMARY KEY` | Tidak | Nama cakupan wilayah analisis. | `Solo Raya (4 Wilayah)` |
| `area_km2` | `DOUBLE` | - | Tidak | Luas total poligon batas wilayah analisis (km2). | `238.4` |
| `geojson` | `TEXT` | - | Tidak | Geometris batas administratif dalam format GeoJSON. | `{"type":"FeatureCollection",...}` |

#### 13. `ENT-DUCK-07`: `official_roads` (1.776 baris, 4 kolom)

| Nama Kolom | Tipe Data | Batasan | Nullable | Deskripsi | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `road_class` | `VARCHAR` | - | Tidak | Kelas fungsi jalan (arteri, kolektor, lokal utama). | `Arteri Primer` |
| `remark` | `VARCHAR` | - | Ya | Nama ruas atau keterangan tambahan koridor. | `Jl. Slamet Riyadi` |
| `geom_json` | `TEXT` | - | Tidak | Geometris `LineString` ruas jalan dalam format GeoJSON. | `{"type":"LineString","coordinates":[...]}` |
| `source` | `VARCHAR` | - | Tidak | Sumber data jaringan jalan (Geoportal / OSM). | `geoportal_surakarta` |

---

## 3.4.3 Evolusi Skema dan Rencana Migrasi Alembic

Saat ini, repositori memiliki revisi migrasi tunggal `0001_initial_multirole_listings` yang terverifikasi pada SQLite lokal, namun perlu disinkronkan untuk lingkungan produksi PostgreSQL 16 (`GAP-05` dan `GAP-08`). Rencana evolusi skema dirumuskan sebagai berikut:

1. **Verifikasi Kompatibilitas PostgreSQL 16 pada Revisi `0001`**:
   - Menambahkan layanan `postgres:16-alpine` pada `docker-compose.yml` dan *service container* pada GitHub Actions CI (`.github/workflows/ci.yml`) agar `alembic upgrade head` dan `pytest` diuji langsung pada dialek PostgreSQL 16 (`psycopg[binary]`).
   - Memastikan seluruh kolom `DateTime(timezone=True)` terpetakan sebagai `TIMESTAMPTZ` dan `CheckConstraint` berjalan ketat pada mesin PostgreSQL.
2. **Revisi Usulan `0002_add_nl_query_logs_and_saved_comparisons`**:
   - Membuat tabel `nl_query_logs` (`ENT-PG-05`) untuk memantau akurasi operasional, distribusi `parser_mode`, rasio aktivasi *constraint relaxation*, dan latensi produksi secara berkala.
   - Membuat tabel `saved_comparisons` (`ENT-PG-06`) agar pengguna terdaftar (`ACT-02`) dapat menyimpan sesi perbandingan 2-3 zona dan catatan checklist survei antarperangkat.
3. **Optimasi Indeks Komposit untuk Kueri Pencarian & Moderasi**:
   - Menambahkan indeks komposit `(moderation_status, availability_status, h3_id)` pada `property_listings` untuk mempercepat `API-11` (`/search/nl`), `API-12` (`/listings`), dan `API-13` (`/area-summary/{h3_id}`).
   - Menambahkan indeks komposit `(moderation_status, created_at DESC)` pada `property_listings` untuk mempercepat antrean moderasi admin (`API-23`).
   - Menambahkan indeks `(parser_mode, created_at DESC)` pada `nl_query_logs` untuk pemantauan degradasi LLM.
