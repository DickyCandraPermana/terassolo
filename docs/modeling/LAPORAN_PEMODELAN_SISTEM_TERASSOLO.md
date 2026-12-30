# LAPORAN PEMODELAN SISTEM

## RANCANG BANGUN TERASSOLO: SISTEM REKOMENDASI HUNIAN DAN INTELIJEN KAWASAN BERBASIS NATURAL LANGUAGE QUERY, DATA GEOSPASIAL, DAN ARSITEKTUR MULTI-ROLE DI WILAYAH SOLO RAYA

---

**Disusun untuk Memenuhi Persyaratan Seminar Pemodelan Sistem Tugas Akhir**

**Oleh:**  
**Dicky Candra Permana**  
**NIM: V3424022**

**Program Studi Diploma Tiga Teknik Informatika**  
**Sekolah Vokasi**  
**Universitas Sebelas Maret**  
**Surakarta**  
**2026**

---

## HALAMAN PERSETUJUAN SEMINAR PEMODELAN SISTEM

| Atribut | Keterangan |
| :--- | :--- |
| **Judul Tugas Akhir** | Rancang Bangun TerasSolo: Sistem Rekomendasi Hunian dan Intelijen Kawasan Berbasis Natural Language Query, Data Geospasial, dan Arsitektur Multi-Role di Wilayah Solo Raya |
| **Nama Mahasiswa** | Dicky Candra Permana |
| **NIM** | V3424022 |
| **Program Studi** | Diploma Tiga Teknik Informatika, Sekolah Vokasi, Universitas Sebelas Maret |
| **Dosen Pembimbing** | Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D. |
| **NIP Pembimbing** | 1981112420130201 |
| **Kode SINTAK** | `BPP-FB683BC591A0` |
| **Status Dokumen** | Siap Seminar Pemodelan Sistem (Terverifikasi Audit Internal 100%) |

Laporan Pemodelan Sistem ini telah diperiksa dan disetujui untuk dipresentasikan pada Seminar Pemodelan Sistem Program Studi D3 Teknik Informatika, Sekolah Vokasi, Universitas Sebelas Maret.

Surakarta, 29 Desember 2026

| Mengetahui, | Menyetujui, |
| :--- | :--- |
| **Mahasiswa** | **Dosen Pembimbing** |
| | |
| **Dicky Candra Permana** | **Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D.** |
| NIM. V3424022 | NIP. 1981112420130201 |

---

## RINGKASAN PEMODELAN SISTEM

Pencarian hunian bagi pendatang di wilayah aglomerasi Solo Raya sering terhambat oleh fragmentasi informasi lokasi, kurangnya transparansi kualitas kawasan, serta kerentanan pencarian berbasis teks bebas terhadap halusinasi kecerdasan buatan. Laporan ini menyajikan pemodelan sistem secara menyeluruh untuk **TerasSolo**, sebuah aplikasi web rekomendasi hunian dan intelijen kawasan berbasis *Natural Language Query* (NLQ), data geospasial, dan arsitektur *multi-role*.

Pemodelan sistem mencakup seluruh siklus rekayasa perangkat lunak mulai dari analisis kesenjangan kebutuhan, identifikasi enam aktor (`ACT-01` hingga `ACT-06`), delapan proses bisnis utama (`BP-01` hingga `BP-08`), dua puluh dua kebutuhan fungsional (`FR-01` hingga `FR-22`), serta sepuluh kebutuhan non-fungsional (`NFR-01` hingga `NFR-10`). Arsitektur sistem dirancang dengan pola *dual-store* yang memisahkan basis data analitik spasial *read-only* **DuckDB Spatial** (7 entitas, 2.262 sel H3 Res-9, 25.333 POI, 7 simpul kemacetan) dari basis data transaksional **PostgreSQL 16** (6 entitas untuk autentikasi JWT, *listing* properti, kurasi *anchor*, dan pelacakan *lead*). Model antarmuka mencakup enam layar lintas peran (`UI-01` hingga `UI-06`) lengkap dengan prototipe interaktif mandiri, sedangkan verifikasi dikunci melalui enam belas kasus uji (`TC-01` hingga `TC-16`). Seluruh artefak terhubung dalam *Canonical System Knowledge Graph* v1.2.0 berjumlah 137 node dan 260 relasi dalam satu komponen terhubung utuh, dengan 9 dari 10 celah (100% celah rekayasa perangkat lunak) telah terselesaikan dan terdeploy di produksi.

**Kata Kunci:** Arsitektur Multi-Role; Data Geospasial H3; Intelijen Kawasan; Natural Language Query; Sistem Rekomendasi Hunian.

---

## DAFTAR ISI

- HALAMAN PERSETUJUAN SEMINAR PEMODELAN SISTEM
- RINGKASAN PEMODELAN SISTEM
- DAFTAR ISI
- DAFTAR TABEL
- DAFTAR GAMBAR
- BAB I PENDAHULUAN
  - 1.1 Latar Belakang dan Konteks Sistem
  - 1.2 Tujuan dan Ruang Lingkup Pemodelan
- BAB II ANALISIS KEBUTUHAN SISTEM
  - 2.1 Analisis Sistem Berjalan dan Identifikasi Masalah
  - 2.2 Identifikasi Aktor / Pengguna Sistem
  - 2.3 Kebutuhan Fungsional dan Non-Fungsional
- BAB III PERANCANGAN DAN PEMODELAN SISTEM
  - 3.1 Arsitektur Sistem dan Tumpukan Teknologi
  - 3.2 Pemodelan Proses dan Alur Kerja
  - 3.3 Pemodelan Struktur dan Interaksi
  - 3.4 Pemodelan Basis Data / Struktur Data
  - 3.5 Perancangan Antarmuka Pengguna (UI/UX)
  - 3.6 Rencana Implementasi dan Skenario Pengujian
- LAMPIRAN INDEKS DOKUMEN DAN KNOWLEDGE GRAPH

---

## DAFTAR TABEL

- Tabel 2.1 Perbandingan Proses Bisnis Berjalan (*As-Is*) dan Usulan (*To-Be*)
- Tabel 2.2 Identifikasi Aktor dan Matriks Hak Akses Multi-Role (`ACT-01` s.d. `ACT-06`)
- Tabel 2.3 Daftar Kebutuhan Fungsional Sistem (`FR-01` s.d. `FR-22`)
- Tabel 2.4 Daftar Kebutuhan Non-Fungsional Sistem (`NFR-01` s.d. `NFR-10`)
- Tabel 3.1 Spesifikasi Tumpukan Teknologi Empat Lapis TerasSolo
- Tabel 3.2 Ringkasan Spesifikasi *Use Case* (`UC-01` s.d. `UC-19`)
- Tabel 3.3 Daftar Entitas Basis Data Transaksional PostgreSQL 16 (`ENT-PG-01` s.d. `ENT-PG-06`)
- Tabel 3.4 Daftar Entitas Basis Data Analitik DuckDB Spatial (`ENT-DUCK-01` s.d. `ENT-DUCK-07`)
- Tabel 3.5 Matriks Layar Antarmuka & Token Sistem Desain v2.0 (`UI-01` s.d. `UI-06`)
- Tabel 3.6 Matriks Kasus Uji & Indikator Keberhasilan (`TC-01` s.d. `TC-16`)

---

## DAFTAR GAMBAR

- Gambar 3.1 Diagram Arsitektur Empat Lapis TerasSolo (`flowchart TB`)
- Gambar 3.2 Diagram *Use Case* Multi-Role (`ACT-01..06` -> `UC-01..19`)
- Gambar 3.3 Diagram Aktivitas Proses Bisnis Inti (`BP-01` s.d. `BP-08`, 8 diagram di `03-architecture-and-process-models.md`)
- Gambar 3.4 Diagram Alir Data (*DFD Level 0* dan *DFD Level 1*)
- Gambar 3.5 Diagram Kelas & Komponen Backend (`classDiagram`)
- Gambar 3.6 Diagram Urutan Interaksi Kritikal (`SEQ-01` s.d. `SEQ-05`) & *State Diagram* Siklus Hidup Listing (`stateDiagram-v2`)
- Gambar 3.7 *Entity Relationship Diagram* Dual-Store (PostgreSQL 16 & DuckDB Spatial di `04-erd-and-data-dictionary.md`)
- Gambar 3.8 Peta Situs & Alur Navigasi Antarmuka (`05b-ui-ux-specification.md` & `ui-prototype/brand-kit.html`)

---

## BAB I PENDAHULUAN

### 1.1 Latar Belakang dan Konteks Sistem

Wilayah aglomerasi Solo Raya yang meliputi Kota Surakarta serta koridor pertumbuhan aktif di Kabupaten Sukoharjo, Kabupaten Karanganyar, dan Kabupaten Boyolali mengalami dinamika mobilitas pendatang yang tinggi dari kalangan mahasiswa, pekerja muda, maupun keluarga muda. Pada praktiknya, portal properti konvensional masih berpusat pada filter administratif kaku (kecamatan dan harga) tanpa memberikan pemahaman menyeluruh mengenai kualitas lingkungan mikro, keterjangkauan menuju lebih dari satu titik aktivitas (*multi-anchor*), risiko kemacetan pada perlintasan sebidang kereta api, maupun konteks peruntukan ruang (RDTR) dan potensi genangan banjir.

Di sisi lain, pemanfaatan *Large Language Model* (LLM) untuk pencarian properti secara langsung berisiko menimbulkan halusinasi harga, alamat, maupun ketersediaan unit apabila tidak dibatasi oleh mekanisme validasi skema dan eksekusi deterministik terhadap basis data terkurasi. Untuk menjawab permasalahan tersebut, **TerasSolo** dirancang sebagai sistem rekomendasi hunian dan intelijen kawasan yang memadukan:

1. **Pemodelan Spasial Grid Heksagonal H3 Resolusi 9:** Membagi wilayah studi Solo Raya menjadi 2.262 sel heksagonal seragam yang mengagregasi 25.333 titik fasilitas umum (POI), 1.776 segmen koridor jalan resmi, 7 simpul rawan kemacetan atau perlintasan kereta api, serta 5 arketipe kawasan hasil klasterisasi K-Means.
2. **Skoring Kecocokan Hunian Aditif Lima Pilar:** Menerapkan Persamaan (3.1) $S = 50 + \sum_{k=1}^{5} w_k (s_k - 50)$ yang transparan dan dapat ditelusuri kontribusinya per pilar untuk tiga profil pendatang (`keluarga_muda`, `pekerja_muda`, dan `perantau_awal`) terhadap 1 hingga 4 titik *anchor*.
3. ***Natural Language Query* Anti-Halusinasi dengan *Constraint Relaxation*:** Menerjemahkan kalimat bebas pengguna melalui LLM ke format JSON terstruktur tervalidasi Pydantic, disertai *fallback* parser deterministik saat layanan LLM tidak tersedia serta relaksasi kendala bertahap yang transparan ketika hasil eksak bernilai nol.
4. **Arsitektur *Multi-Role* (RBAC JWT):** Memisahkan siklus kerja pencari hunian (publik dan terdaftar), agen properti yang mengelola *listing* dengan *auto-snap* koordinat H3, serta administrator yang menjalankan moderasi *listing* dan kurasi titik *anchor* terverifikasi.

### 1.2 Tujuan dan Ruang Lingkup Pemodelan

Pemodelan sistem ini bertujuan menyusun spesifikasi teknis yang terverifikasi, konsisten lintas dokumen, dan dapat ditelusuri ujung-ke-ujung (*end-to-end traceability*) sebagai dasar implementasi produksi, pengujian, serta evaluasi Tugas Akhir. Ruang lingkup pemodelan mencakup:

- **Audit Kesenjangan (*Gap Analysis*):** Pembandingan objektif antara spesifikasi Proposal TA (`Draft_Proposal_TerasSolo_V3424022.pdf`) terhadap kondisi kode aktual pada repositori (`geopulse-alt`), terdokumentasi pada [01-gap-audit-proposal-vs-system.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/01-gap-audit-proposal-vs-system.md).
- **Analisis Kebutuhan & Aktor:** Perbandingan proses bisnis *As-Is* vs. *To-Be*, matriks hak akses RBAC untuk 6 aktor (`ACT-01` s.d. `ACT-06`), 22 kebutuhan fungsional (`FR-01` s.d. `FR-22`), dan 10 kebutuhan non-fungsional (`NFR-01` s.d. `NFR-10`).
- **Perancangan Arsitektur, Proses, Struktur, & Interaksi:** Arsitektur empat lapis, 19 *use case* (`UC-01` s.d. `UC-19`), 8 diagram aktivitas (`BP-01` s.d. `BP-08`), DFD Level 0 dan Level 1, diagram kelas backend, serta 5 diagram urutan (`SEQ-01` s.d. `SEQ-05`).
- **Pemodelan Basis Data *Dual-Store*:** ERD dan kamus data lengkap untuk 6 entitas transaksional PostgreSQL 16 (`ENT-PG-01` s.d. `ENT-PG-06`) dan 7 entitas analitik spasial DuckDB (`ENT-DUCK-01` s.d. `ENT-DUCK-07`), lengkap dengan rencana migrasi Alembic.
- **Perancangan Antarmuka & Prototipe Mandiri:** Spesifikasi UI/UX lintas 6 layar (`UI-01` s.d. `UI-06`), sistem token desain, kepatuhan WCAG 2.2 AA, serta prototipe HTML/CSS/JS interaktif mandiri pada direktori `ui-prototype/`.
- **Rencana Pengujian & Audit Internal:** 16 kasus uji (`TC-01` s.d. `TC-16`) yang mencakup *black-box*, *grey-box* (`pytest` + `Vitest`), *benchmark* latensi, evaluasi NLQ, verifikasi lapangan 15-20 titik *anchor*, dan UAT/SUS, serta laporan audit internal terotomasi.

---

## BAB II ANALISIS KEBUTUHAN SISTEM

Dokumentasi rinci analisis kebutuhan, perbandingan proses bisnis, dan matriks hak akses tersedia pada [02-requirements-and-actors.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/02-requirements-and-actors.md).

### 2.1 Analisis Sistem Berjalan dan Identifikasi Masalah

Pada kondisi berjalan (*As-Is*), pencari hunian di Solo Raya harus berpindah-pindah antara portal properti, peta daring, dan forum lokal untuk menakar jarak komuter, kepadatan fasilitas, risiko banjir, serta potensi kemacetan perlintasan kereta api. Agen properti menyebarkan informasi secara tidak terstruktur tanpa verifikasi spasial maupun pelacakan efektivitas kontak, sementara belum tersedia mekanisme kurasi titik referensi (*anchor*) terverifikasi untuk meredam *geocoding noise*.

TerasSolo mentransformasikan kondisi tersebut ke model *To-Be* melalui delapan proses bisnis terintegrasi (`BP-01` hingga `BP-08`):

| Kode | Proses Bisnis (*To-Be*) | Ringkasan Transformasi dari *As-Is* |
| :--- | :--- | :--- |
| `BP-01` | Eksplorasi Kawasan Berbasis Titik Tujuan | Mengganti filter kecamatan kaku dengan orientasi 1-4 titik *anchor* dan grid H3 Res-9. |
| `BP-02` | Pencarian Bahasa Alami & Relaksasi Kendala | Menerjemahkan kalimat bebas ke filter spasial tervalidasi Pydantic dengan relaksasi transparan saat hasil kosong. |
| `BP-03` | Inspeksi Profil Kawasan & Peringatan Hambatan Rute | Menyajikan *waterfall* skor 5 pilar, deteksi 7 simpul macet/KA, serta alternatif nyaman `< 1,5 km`. |
| `BP-04` | Komparasi Multi-Zona, Checklist Survei, & Kontak Agen | Membandingkan hingga 3 kawasan berdampingan, *checklist* survei kontekstual, dan pencatatan *lead click*. |
| `BP-05` | Registrasi, Autentikasi JWT, & Otorisasi Multi-Role | Mengamankan identitas dengan Argon2id dan RBAC JWT (`user`, `agent`, `admin`). |
| `BP-06` | Siklus Hidup Listing Properti Agen | Menyediakan CRUD *listing* dengan *auto-snap* H3, pembaruan ketersediaan, dan metrik *lead*. |
| `BP-07` | Moderasi Listing & Kurasi Titik Anchor Admin | Memastikan hanya *listing* terverifikasi dan *anchor* terkurasi yang tampil ke publik. |
| `BP-08` | Pipeline ETL Spasial & Klasterisasi K-Means | Mengagregasi data terbuka multi-sumber ke DuckDB *read-only* dengan deduplikasi POI dan 5 klaster K-Means. |

### 2.2 Identifikasi Aktor dan Pengguna Sistem

TerasSolo melibatkan empat aktor manusia dan dua sistem eksternal yang dikunci pada `knowledge-graph.json`:

| ID Aktor | Nama Aktor / Sistem | Peran Teknis | Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| `ACT-01` | Pencari Hunian Publik (*Guest*) | `guest` | Eksplorasi peta H3, pilih profil & 1-4 *anchor*, NL Query, *Area Insight*, komparasi, dan klik kontak agen anonim. |
| `ACT-02` | Pencari Hunian Terdaftar (*User*) | `user` | Seluruh kapabilitas *Guest* ditambah autentikasi sesi JWT dan kesiapan penyimpanan komparasi/riwayat survei. |
| `ACT-03` | Agen Properti (*Agent*) | `agent` | Registrasi, kelola *listing* miliknya (CRUD dengan *auto-snap* H3), ubah status ketersediaan, dan pantau *lead click*. |
| `ACT-04` | Administrator (*Admin*) | `admin` | Moderasi antrean *listing* (`approved`/`rejected` beserta catatan) dan kurasi katalog *anchor* terverifikasi. |
| `ACT-05` | Layanan Eksternal LLM API | `external_llm` | Menerjemahkan kalimat bebas NLQ menjadi JSON terstruktur (*OpenAI/Gemini*) dengan *fallback* lokal bila tidak aktif. |
| `ACT-06` | Sumber Data Geospasial & Regulasi | `external_data` | Menyediakan dataset Overture, Foursquare OS, OSM, Geoportal/BPBD, Perwali 24/2024, WorldPop, dan VIIRS NTL. |

### 2.3 Kebutuhan Fungsional dan Non-Fungsional

#### Ringkasan Kebutuhan Fungsional (`FR-01` hingga `FR-22`)

| Rentang ID | Kelompok Kapabilitas | Rincian Kebutuhan Fungsional | Status Aktual |
| :--- | :--- | :--- | :--- |
| `FR-01` s.d. `FR-04` | Orientasi *Anchor*, Peta H3, & Skoring Aditif | Pemilihan profil & 1-4 *anchor* (`FR-01`), visualisasi peta H3 & filter banjir (`FR-02`), *autocomplete* lokasi (`FR-03`), serta perhitungan skor aditif 5 pilar Persamaan 3.1 (`FR-04`). | `implemented` |
| `FR-05` s.d. `FR-07` | *Natural Language Query* & Anti-Halusinasi | Penerjemahan NLQ ke JSON via LLM (`FR-05`), validasi Pydantic & *fallback* parser deterministik (`FR-06`), serta eksekusi deterministik anti-halusinasi dengan 5 tahap *constraint relaxation* (`FR-07`). | `implemented` (`GAP-01` uji API LLM riil) |
| `FR-08` s.d. `FR-11` | *Area Insight*, *Bottleneck*, Alternatif, & Pasar Lokal | Inspeksi *waterfall* 5 pilar, demografi, RDTR, POI terdekat (`FR-08`), deteksi 7 simpul macet/KA (`FR-09`), rekomendasi alternatif `< 1,5 km` (`FR-10`), serta ringkasan pasar & *listing* aktif (`FR-11`). | `implemented` |
| `FR-12` s.d. `FR-14` | Komparasi, *Checklist* Survei, & Pelacakan *Lead* | Komparasi 3 zona berdampingan (`FR-12`), *checklist* survei kontekstual & ekspor ringkasan (`FR-13`), serta pelacakan klik kontak agen (`FR-14`). | `implemented` / `partial` (`GAP-03`) |
| `FR-15` s.d. `FR-18` | Autentikasi Multi-Role & Portal Agen | Registrasi/login/logout JWT (`FR-15`), otorisasi RBAC & isolasi kepemilikan (`FR-16`), CRUD *listing* agen dengan *auto-snap* H3 (`FR-17`), serta pembaruan status ketersediaan & pantauan *lead* (`FR-18`). | `implemented` (`GAP-04`, `GAP-09`) |
| `FR-19` s.d. `FR-22` | Moderasi Admin, Metodologi, & ETL Spasial | Moderasi antrean *listing* admin (`FR-19`), kurasi *anchor* terverifikasi (`FR-20`), transparansi metodologi & 5 klaster K-Means (`FR-21`), serta pipeline ETL spasial DuckDB (`FR-22`). | `implemented` |

#### Ringkasan Kebutuhan Non-Fungsional (`NFR-01` hingga `NFR-10`)

| ID | Kategori | Target Terukur | Status & Catatan |
| :--- | :--- | :--- | :--- |
| `NFR-01` | Performa Peta & *Inspect* | Latensi lokal `< 100 ms` untuk `/hexgrid` dan `/inspect` | `partial` (`/inspect` 29,52 ms; `/hexgrid` 109,96 ms, `GAP-10`) |
| `NFR-02` | Performa NL Query | Latensi *end-to-end* `< 3 detik` | `implemented` (*fallback* 70,06 ms; perlu *benchmark* LLM riil) |
| `NFR-03` | Akurasi & Anti-Halusinasi NLQ | Akurasi intent/slot `>= 85%` dan halusinasi `0%` pada 30-50 prompt | `partial` (*fallback* 109/109 slot & 0% halusinasi; `GAP-01`) |
| `NFR-04` | Keamanan Auth & RBAC | Argon2id, JWT HS256, isolasi ketat lintas peran & kepemilikan | `implemented` (uji `pytest` lulus; penguatan `GAP-04`) |
| `NFR-05` | Kepatuhan UU PDP & Etika AI | Data properti simulasi non-scraping, minimasi data pribadi, transparansi AI | `implemented` (diverifikasi oleh `TC-06`) |
| `NFR-06` | *Graceful Degradation* | *Fallback* otomatis saat API LLM/Geoportal tidak tersedia | `implemented` (diverifikasi oleh `TC-08`) |
| `NFR-07` | *Usability* & Aksesibilitas | Skor SUS `>= 68` (10-20 responden) dan kepatuhan WCAG 2.2 AA | `planned` (`GAP-07`) |
| `NFR-08` | Transparansi & *Explainability* | Invarian skor aditif `<= 0,25` poin & alasan relaksasi kendala eksplisit | `implemented` (diverifikasi oleh `TC-07`) |
| `NFR-09` | Arsitektur *Dual-Store* & CI | Pemisahan DuckDB *read-only* vs. PostgreSQL 16 + CI `pytest` & `Vitest` | `partial` (`GAP-02`, `GAP-08`) |
| `NFR-10` | Integritas Spasial & Lapangan | Validitas topologi 2.262 sel H3 & verifikasi lapangan 15-20 *anchor* | `partial` (pipeline lulus; verifikasi lapangan `GAP-07`) |

---

## BAB III PERANCANGAN DAN PEMODELAN SISTEM

### 3.1 Arsitektur Sistem dan Tumpukan Teknologi

TerasSolo menerapkan arsitektur empat lapis yang memisahkan antarmuka peta interaktif, layanan API dan mesin inferensi, penyimpanan hibrida (*dual-store*), serta integrasi eksternal. Diagram arsitektur lengkap dan justifikasi teknologi terdapat pada [03-architecture-and-process-models.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/03-architecture-and-process-models.md).

```mermaid
flowchart TB
    subgraph L1["Lapisan Presentasi (Frontend SPA)"]
        FE["React 19 + TypeScript + Tailwind CSS"]
        MAP["MapLibre GL + Deck.gl 3D H3 Grid"]
        MOD["Auth, Agent Portal, Admin Console, Compare"]
    end

    subgraph L2["Lapisan Aplikasi & API (FastAPI)"]
        GW["27 Endpoint REST API (API-01..API-27)"]
        SP["Spatial Scoring Engine (5 Pilar & Bottleneck)"]
        NL["NL Query Service (LLM JSON + Fallback + Relaxation)"]
        RBAC["Auth & RBAC Service (JWT HS256 + Argon2id)"]
    end

    subgraph L3["Lapisan Penyimpanan Dual-Store"]
        DUCK["DuckDB Spatial Read-Only (ENT-DUCK-01..07)"]
        PG["PostgreSQL 16 + Alembic (ENT-PG-01..06)"]
    end

    subgraph L4["Lapisan Eksternal & ETL Offline"]
        LLM["LLM API Eksternal (ACT-05)"]
        ETL["Pipeline ETL Spasial & K-Means (ACT-06 / BP-08)"]
    end

    FE --> GW
    MAP --> GW
    MOD --> GW
    GW --> SP
    GW --> NL
    GW --> RBAC
    SP --> DUCK
    NL --> SP
    NL --> PG
    NL -.-> LLM
    RBAC --> PG
    ETL --> DUCK
```

### 3.2 Pemodelan Proses dan Alur Kerja

Pemodelan proses sistem disusun secara berjenjang pada [03-architecture-and-process-models.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/03-architecture-and-process-models.md):

- **Diagram & Spesifikasi *Use Case* (`UC-01` s.d. `UC-19`):** Memetakan interaksi enam aktor terhadap 19 skenario utama yang merealisasikan `FR-01` s.d. `FR-22` dan terekspos melalui 27 endpoint REST API (`API-01` s.d. `API-27`).
- **Diagram Aktivitas (`BP-01` s.d. `BP-08`):** Menggambarkan alur kontrol *swimlane* lintas aktor dan layanan, termasuk jalur *fallback* parser deterministik pada `BP-02`, deteksi 7 simpul kemacetan dan saran geser `< 1,5 km` pada `BP-03`, isolasi kepemilikan *listing* pada `BP-06`, serta moderasi dan kurasi *anchor* pada `BP-07`.
- **Data Flow Diagram (DFD Level 0 & Level 1):** Mendekomposisi aliran data dari entitas eksternal ke enam proses inti (`P1` Eksplorasi & Skoring H3, `P2` Pencarian NLQ & Relaksasi, `P3` Inspeksi Kawasan & Komparasi, `P4` Autentikasi & RBAC, `P5` Manajemen Listing & Moderasi, serta `P6` Pipeline ETL Spasial) menuju *data store* DuckDB (`D1`) dan PostgreSQL (`D2`).

### 3.3 Pemodelan Struktur dan Interaksi

- **Diagram Kelas & Komponen Backend:** Memodelkan relasi antarkelas domain SQLAlchemy (`User`, `AnchorLandmark`, `PropertyListing`, `LeadClick`), skema validasi Pydantic (`ParsedSpatialQuery`, `NLSearchResponse`, `HexCellItem`, `AreaInspectResponse`), serta lapisan layanan (`SpatialService`, `NLSearchService`, `AuthService`).
- **Lima Diagram Urutan Kritis (`SEQ-01` s.d. `SEQ-05`):**
  1. `SEQ-01`: Alur *Natural Language Query* melalui LLM terstruktur, validasi Pydantic, *fallback* deterministik, hingga 5 tahap *constraint relaxation*.
  2. `SEQ-02`: Komputasi *Multi-Anchor Area Insight*, skor aditif 5 pilar, deteksi simpul *bottleneck*, dan rekomendasi alternatif `< 1,5 km`.
  3. `SEQ-03`: Siklus pembuatan *listing* agen dengan *auto-snap* koordinat H3 Res-9, antrean `pending`, moderasi `approved` oleh admin, hingga tampil pada peta publik.
  4. `SEQ-04`: Pencatatan *lead click* pada basis data transaksional saat pengguna mengklik kontak agen WhatsApp.
  5. `SEQ-05`: Kurasi titik *anchor* terverifikasi oleh admin dan sinkronisasi katalog ke mesin spasial serta NLQ.

### 3.4 Pemodelan Basis Data

TerasSolo memisahkan beban kerja analitik geospasial dan transaksi operasional melalui arsitektur *dual-store* yang dirinci lengkap (ERD, kamus data per kolom, indeks, dan rencana migrasi Alembic) pada [04-erd-and-data-dictionary.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/04-erd-and-data-dictionary.md).

#### A. Entitas Transaksional PostgreSQL 16 (`ENT-PG-01` s.d. `ENT-PG-06`)

| ID Entitas | Nama Tabel | Status | Peran Utama |
| :--- | :--- | :---: | :--- |
| `ENT-PG-01` | `users` | `implemented` | Menyimpan akun `user`, `agent`, `admin`, hash Argon2id, dan `token_version` untuk invalidasi JWT. |
| `ENT-PG-02` | `anchor_landmarks` | `implemented` | Katalog 32 titik *anchor* terverifikasi (koordinat, alias, kategori) yang dikurasi admin. |
| `ENT-PG-03` | `property_listings` | `implemented` | 120 *listing* properti dengan *auto-snap* `h3_index`, status moderasi, dan ketersediaan. |
| `ENT-PG-04` | `lead_clicks` | `implemented` | Pencatatan interaksi klik kontak agen per *listing* dan kanal komunikasi. |
| `ENT-PG-05` | `nl_query_logs` | `proposed` | Audit pencarian NLQ, mode parser, status relaksasi, dan latensi (Migrasi Alembic `0002`, `GAP-05`). |
| `ENT-PG-06` | `saved_comparisons` | `proposed` | Penyimpanan daftar komparasi kawasan dan *checklist* survei untuk pengguna terdaftar (`GAP-05`). |

#### B. Entitas Analitik Spasial DuckDB Read-Only (`ENT-DUCK-01` s.d. `ENT-DUCK-07`)

| ID Entitas | Nama Tabel | Volume Aktual | Peran Utama |
| :--- | :--- | :---: | :--- |
| `ENT-DUCK-01` | `h3_cells` | 2.262 baris (52 kolom) | Grid H3 Res-9 Solo Raya berisi fitur POI, banjir, RDTR, demografi, NTL, dan label klaster. |
| `ENT-DUCK-02` | `poi_entities` | 25.333 baris (15 kolom) | Titik POI terdeduplikasi lintas 8 kategori fasilitas umum. |
| `ENT-DUCK-03` | `anchor_presets` | 9 baris | Preset *anchor* dasar untuk inisialisasi peta publik. |
| `ENT-DUCK-04` | `bottleneck_points` | 7 baris | 7 simpul kemacetan dan perlintasan sebidang KA Solo Raya. |
| `ENT-DUCK-05` | `cluster_metrics` | 5 baris | Metrik evaluasi 5 klaster K-Means (`Silhouette = 0,1810`, `DBI = 1,6762`, `CH = 709,13`). |
| `ENT-DUCK-06` | `admin_boundary` | 1 baris | Poligon batas administratif wilayah studi Solo Raya. |
| `ENT-DUCK-07` | `official_roads` | 1.776 baris | Jaringan koridor jalan utama untuk konteks visualisasi peta. |

### 3.5 Perancangan Antarmuka Pengguna

Spesifikasi arsitektur informasi, peta situs, token desain, serta daftar periksa WCAG 2.2 AA terdokumentasi pada [05b-ui-ux-specification.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/05b-ui-ux-specification.md), dan direalisasikan dalam prototipe interaktif HTML/CSS/JS mandiri tanpa *build step* pada [ui-prototype/index.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/index.html):

| ID UI | Nama Layar / Modul | Prototipe Mandiri | Aktor Utama |
| :--- | :--- | :--- | :--- |
| `UI-01` | *Landing Page Anchor-First* | [01-landing-anchor-first.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/01-landing-anchor-first.html) | `ACT-01`, `ACT-02` |
| `UI-02` | *Interactive Map Workspace* & *Area Insight Drawer* | [02-map-workspace-area-insight.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/02-map-workspace-area-insight.html) | `ACT-01`, `ACT-02` |
| `UI-03` | *Multi-Zone Comparison & Survey Export* | [03-compare-and-survey-export.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/03-compare-and-survey-export.html) | `ACT-01`, `ACT-02` |
| `UI-04` | *Agent Property Management Portal* | [04-agent-dashboard.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/04-agent-dashboard.html) | `ACT-03` |
| `UI-05` | *Admin Moderation & Anchor Curation Console* | [05-admin-moderation-portal.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/05-admin-moderation-portal.html) | `ACT-04` |
| `UI-06` | *Authentication & Methodology Modals* | Terintegrasi lintas layar prototipe & [tokens.css](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/tokens.css) | Semua aktor manusia |

Seluruh prototipe mematuhi sistem desain TerasSolo: palet terakota dan hijau zaitun Solo Raya, dukungan *light/dark mode* persisten (`terassolo-theme`), bebas gradien ungu-biru generik, serta kontras teks sesuai standar WCAG 2.2 AA.

### 3.6 Rencana Implementasi dan Skenario Pengujian

Strategi verifikasi dan validasi sistem dirinci pada [05-testing-and-verification-plan.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/05-testing-and-verification-plan.md) melalui 16 kasus uji (`TC-01` s.d. `TC-16`):

| Kelompok Uji | ID Kasus Uji | Metode & Target Kelulusan | Status Baseline |
| :--- | :--- | :--- | :--- |
| *Black-Box* 3 Peran | `TC-01` s.d. `TC-05` | Pengujian skenario ujung-ke-ujung Guest/User, Agent, dan Admin. | Terotomatisasi sebagian di `pytest` (14/14 lulus) |
| *Grey-Box* & Otomasi | `TC-06` s.d. `TC-09`, `TC-13`, `TC-16` | Isolasi JWT/RBAC (`TC-06`), invarian aditif `<= 0,25` (`TC-07`), Pydantic + *fallback* (`TC-08`), invarian ETL H3 (`TC-09`), kualitas 5 klaster (`TC-13`), serta Vitest + CI (`TC-16`). | Backend lulus 100%; Vitest & CI `GAP-02` |
| *Benchmark* Performa | `TC-10`, `TC-11` | Latensi `/hexgrid` & `/inspect` `< 100 ms`; NL Query `< 3 detik`. | `/inspect` 29,52 ms; `/hexgrid` 109,96 ms (`GAP-10`) |
| Evaluasi NLQ & LLM | `TC-12` | 30-50 prompt uji: akurasi intent/slot `>= 85%`, halusinasi `0%`. | *Fallback* 109/109 slot & 0% halusinasi; API LLM riil `GAP-01` |
| Verifikasi Lapangan & UAT/SUS | `TC-14`, `TC-15` | Audit fisik 15-20 titik *anchor* Solo Raya (`TC-14`) dan UAT + SUS 10-20 responden dengan skor `>= 68` (`TC-15`). | Instrumen siap; eksekusi jadwal TA (`GAP-07`) |

---

## LAMPIRAN: INDEKS DOKUMEN PEMODELAN & KNOWLEDGE GRAPH

Seluruh artefak pemodelan tersimpan terstruktur di direktori `docs/modeling/` dan terikat pada satu sumber kebenaran kanonik:

| No | Artefak | Deskripsi |
| :-: | :--- | :--- |
| 1 | [00-codebase-inventory.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/00-codebase-inventory.json) | Inventaris terstruktur kode backend, frontend, pipeline, pengujian, dan basis data aktual. |
| 2 | [01-gap-audit-proposal-vs-system.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/01-gap-audit-proposal-vs-system.md) | Audit kesenjangan Proposal TA vs. sistem aktual beserta peta jalan remediasi P0-P2. |
| 3 | [knowledge-graph.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/knowledge-graph.json) | *Canonical System Knowledge Graph* (137 node, 227 relasi terverifikasi, 0 *orphan*). |
| 4 | [knowledge-graph.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/knowledge-graph.md) | Panduan keterlacakan graf sistem dan matriks *end-to-end traceability*. |
| 5 | [02-requirements-and-actors.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/02-requirements-and-actors.md) | Analisis kebutuhan lengkap: *As-Is* vs. *To-Be*, RBAC 6 aktor, `FR-01..22`, dan `NFR-01..10`. |
| 6 | [03-architecture-and-process-models.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/03-architecture-and-process-models.md) | Arsitektur 4 lapis, `UC-01..19`, 8 *Activity Diagram* (`BP-01..08`), DFD L0/L1, *Class Diagram*, dan `SEQ-01..05`. |
| 7 | [04-erd-and-data-dictionary.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/04-erd-and-data-dictionary.md) | ERD *dual-store* PostgreSQL 16 + DuckDB, kamus data 13 entitas, dan rencana migrasi Alembic. |
| 8 | [05-testing-and-verification-plan.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/05-testing-and-verification-plan.md) | Rencana pengujian menyeluruh (`TC-01..16`), protokol NLQ/performa, verifikasi lapangan, dan kuesioner SUS. |
| 9 | [05b-ui-ux-specification.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/05b-ui-ux-specification.md) | Spesifikasi UI/UX lintas 6 layar (`UI-01..06`), tabel token desain, dan audit WCAG 2.2 AA. |
| 10 | [ui-prototype/index.html](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/ui-prototype/index.html) | Indeks prototipe HTML/CSS/JS interaktif mandiri (6 layar + `tokens.css`). |
| 11 | [06-internal-audit-report.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/06-internal-audit-report.md) | Laporan Audit Internal terotomasi, log remediasi cacat, dan peta jalan rekayasa P0-P2. |
