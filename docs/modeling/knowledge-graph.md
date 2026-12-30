# Panduan Canonical System Knowledge Graph TerasSolo

Dokumen ini merupakan panduan keterlacakan (*traceability*) dari berkas sumber kebenaran tunggal [knowledge-graph.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/knowledge-graph.json) untuk pemodelan sistem **TerasSolo**. Seluruh dokumen pemodelan hilir (UML, ERD, spesifikasi UI/UX, rencana pengujian, dan audit kesesuaian kode) wajib mengunci referensi pada ID kanonik yang tercantum di bawah ini.

---

## 1. Ringkasan Entitas dan Relasi Graf

| Kategori Node | Rentang ID | Jumlah | Deskripsi |
| :--- | :--- | :---: | :--- |
| Aktor & Sistem Eksternal | `ACT-01` s.d. `ACT-06` | 6 | Guest, User Terdaftar, Agen Properti, Administrator, LLM API, Sumber Data Geospasial |
| Proses Bisnis (*Business Process*) | `BP-01` s.d. `BP-08` | 8 | Proses bisnis ujung-ke-ujung (*As-Is* ke *To-Be*) lintas peran dan pipeline ETL |
| Kebutuhan Fungsional | `FR-01` s.d. `FR-22` | 22 | Spesifikasi kapabilitas fungsional beserta prioritas dan kriteria penerimaan |
| Kebutuhan Non-Fungsional | `NFR-01` s.d. `NFR-10` | 10 | Target kinerja, akurasi LLM, keamanan JWT/RBAC, UU PDP, *usability* SUS, dan integritas spasial |
| *Use Case* | `UC-01` s.d. `UC-19` | 19 | Skenario interaksi aktor dengan sistem yang dipetakan dari `FR` dan `BP` |
| Endpoint REST API | `API-01` s.d. `API-27` | 27 | Seluruh kontrak endpoint FastAPI pada `backend/main.py` dan `backend/routers/*.py` |
| Entitas PostgreSQL (Transaksional) | `ENT-PG-01` s.d. `ENT-PG-06` | 6 | 4 tabel terimplementasi (`users`, `anchor_landmarks`, `property_listings`, `lead_clicks`) + 2 usulan (`nl_query_logs`, `saved_comparisons`) |
| Entitas DuckDB Spatial (Analitik) | `ENT-DUCK-01` s.d. `ENT-DUCK-07` | 7 | 7 tabel *read-only* hasil ETL (`h3_cells`, `poi_entities`, `anchor_presets`, `bottleneck_points`, `cluster_metrics`, `admin_boundary`, `official_roads`) |
| Tampilan Antarmuka (UI) | `UI-01` s.d. `UI-06` | 6 | Layar/modal utama lintas peran yang selaras antara React dan prototipe HTML |
| Kasus Uji & KPI | `TC-01` s.d. `TC-16` | 16 | Pemetaan langsung terhadap Proposal Tabel 3.3 (*Black-Box*, *Grey-Box*, Performa, LLM, Klaster, Lapangan, SUS) |
| Kesenjangan (*Known Gaps*) | `GAP-01` s.d. `GAP-10` | 10 | Kesenjangan teridentifikasi antara target proposal dan status implementasi aktual (diselaraskan dengan `00-codebase-inventory.json`) |

### Jenis Relasi (*Typed Edges*)

- `PERFORMS`: `ACT -> UC` (aktor menjalankan *use case*)
- `REALIZES`: `FR -> BP` (kebutuhan fungsional merealisasikan proses bisnis)
- `IMPLEMENTS`: `UC -> FR` (*use case* mengimplementasikan kebutuhan fungsional)
- `EXPOSES`: `UC -> API` (*use case* memanggil endpoint REST API)
- `READS` / `WRITES`: `API/UC -> ENT` (operasi baca atau tulis terhadap tabel PostgreSQL/DuckDB)
- `RENDERED_BY`: `UC -> UI` (*use case* disajikan pada layar/modal antarmuka)
- `VERIFIED_BY`: `FR/NFR -> TC` (kebutuhan diverifikasi oleh kasus uji/KPI)
- `HAS_GAP`: `FR/NFR/UC/ENT/UI/TC -> GAP` (node memiliki catatan kesenjangan terbuka)

---

## 2. Diagram Keterlacakan Sistem (*Traceability Architecture*)

```mermaid
flowchart LR
    ACT["Aktor & Sistem Eksternal (ACT-01..ACT-06)"]
    BP["Proses Bisnis (BP-01..BP-08)"]
    FR["Kebutuhan Fungsional (FR-01..FR-22)"]
    NFR["Kebutuhan Non-Fungsional (NFR-01..NFR-10)"]
    UC["Use Cases (UC-01..UC-19)"]
    API["REST API FastAPI (API-01..API-27)"]
    UI["Antarmuka Web (UI-01..UI-06)"]
    PG["PostgreSQL Transaksional (ENT-PG-01..06)"]
    DUCK["DuckDB Spatial Read-Only (ENT-DUCK-01..07)"]
    TC["Pengujian & KPI (TC-01..TC-16)"]
    GAP["Kesenjangan Terbuka (GAP-01..GAP-10)"]

    ACT -->|PERFORMS| UC
    FR -->|REALIZES| BP
    UC -->|IMPLEMENTS| FR
    UC -->|EXPOSES| API
    UC -->|RENDERED_BY| UI
    API -->|READS / WRITES| PG
    API -->|READS| DUCK
    UC -->|WRITES ETL| DUCK
    FR -->|VERIFIED_BY| TC
    NFR -->|VERIFIED_BY| TC
    FR -.->|HAS_GAP| GAP
    NFR -.->|HAS_GAP| GAP
```

### Peta Aliran Domain Inti

```mermaid
flowchart TD
    subgraph Pencari["Alur Pencari Hunian (ACT-01, ACT-02)"]
        BP1["BP-01: Anchor-First Exploration"]
        BP2["BP-02: NL Query & Constraint Relaxation"]
        BP3["BP-03: Area Insight & Bottleneck"]
        BP4["BP-04: Compare & Survey Export"]
    end

    subgraph MultiRole["Alur Multi-Role & Governance (ACT-03, ACT-04)"]
        BP5["BP-05: Auth JWT & RBAC"]
        BP6["BP-06: Agent Listing Lifecycle"]
        BP7["BP-07: Admin Moderation & Anchor Curation"]
    end

    subgraph DataPipe["Pipeline Data Spasial (ACT-06)"]
        BP8["BP-08: Spatial ETL & K-Means"]
    end

    BP8 -->|"Bangun 2.262 sel H3 & 25.333 POI"| BP1
    BP8 -->|"Sediakan 7 simpul macet/KA"| BP3
    BP7 -->|"Kurasi anchor_landmarks"| BP1
    BP7 -->|"Moderasi approved listings"| BP2
    BP6 -->|"Submit listing pending"| BP7
    BP5 -->|"Otorisasi sesi JWT"| BP6
    BP5 -->|"Otorisasi sesi JWT"| BP7
    BP1 --> BP3
    BP2 --> BP3
    BP3 --> BP4
```

---

## 3. Matriks Keterlacakan Lengkap (*End-to-End Traceability Matrix*)

| BP | FR | UC | API | Entitas Data | UI | Test Case | Status Kode |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BP-01` | `FR-01` | `UC-01` | `API-02`, `API-03` | `ENT-PG-02`, `ENT-DUCK-03` | `UI-01`, `UI-02` | `TC-01` | `implemented` |
| `BP-01` | `FR-02` | `UC-02` | `API-05`, `API-06`, `API-08` | `ENT-DUCK-01`, `ENT-DUCK-06`, `ENT-DUCK-07` | `UI-02` | `TC-01`, `TC-10` | `implemented` |
| `BP-01` | `FR-03` | `UC-03` | `API-07` | `ENT-PG-02`, `ENT-DUCK-01`, `ENT-DUCK-02` | `UI-01`, `UI-02` | `TC-01` | `implemented` |
| `BP-01` | `FR-04` | `UC-02` | `API-08`, `API-09` | `ENT-DUCK-01` | `UI-02` | `TC-07` | `implemented` |
| `BP-02` | `FR-05` | `UC-04` | `API-11` | `ENT-PG-02`, `ENT-PG-03`, `ENT-DUCK-01` | `UI-01`, `UI-02` | `TC-02`, `TC-11`, `TC-12` | `implemented` (`GAP-01`) |
| `BP-02` | `FR-06` | `UC-04` | `API-11` | `ENT-PG-02` | `UI-02` | `TC-08` | `implemented` |
| `BP-02` | `FR-07` | `UC-05` | `API-11` | `ENT-PG-03`, `ENT-DUCK-01` | `UI-02` | `TC-02`, `TC-12` | `implemented` |
| `BP-03` | `FR-08` | `UC-06` | `API-09` | `ENT-DUCK-01`, `ENT-DUCK-02`, `ENT-DUCK-05` | `UI-02` | `TC-01`, `TC-10` | `implemented` |
| `BP-03` | `FR-09` | `UC-06` | `API-09` | `ENT-DUCK-04`, `ENT-DUCK-01` | `UI-02` | `TC-09` | `implemented` |
| `BP-03` | `FR-10` | `UC-07` | `API-10` | `ENT-DUCK-01` | `UI-02` | `TC-01` | `implemented` |
| `BP-03` | `FR-11` | `UC-08` | `API-12`, `API-13` | `ENT-PG-03`, `ENT-PG-01`, `ENT-PG-04`, `ENT-DUCK-01` | `UI-02` | `TC-01` | `implemented` |
| `BP-04` | `FR-12` | `UC-09` | `API-09` | `ENT-DUCK-01` | `UI-03` | `TC-03` | `implemented` |
| `BP-04` | `FR-13` | `UC-10` | `API-09` | `ENT-DUCK-01` | `UI-03` | `TC-03` | `partial` (`GAP-03`) |
| `BP-04` | `FR-14` | `UC-11` | `API-14` | `ENT-PG-03`, `ENT-PG-04` | `UI-02` | `TC-03` | `implemented` |
| `BP-05` | `FR-15` | `UC-12` | `API-15`, `API-16`, `API-17` | `ENT-PG-01` | `UI-06` | `TC-06` | `implemented` (`GAP-04`) |
| `BP-05` | `FR-16` | `UC-13` | `API-18` (middleware RBAC) | `ENT-PG-01` | `UI-06` | `TC-06` | `implemented` |
| `BP-06` | `FR-17` | `UC-14` | `API-19`, `API-20`, `API-21`, `API-22` | `ENT-PG-03`, `ENT-DUCK-01` | `UI-04` | `TC-04`, `TC-06` | `implemented` |
| `BP-06` | `FR-18` | `UC-15` | `API-19`, `API-21` | `ENT-PG-03`, `ENT-PG-04` | `UI-04` | `TC-04` | `implemented` |
| `BP-07` | `FR-19` | `UC-16` | `API-23`, `API-24` | `ENT-PG-03` | `UI-05` | `TC-05`, `TC-06` | `implemented` |
| `BP-07` | `FR-20` | `UC-17` | `API-25`, `API-26`, `API-27` | `ENT-PG-02`, `ENT-DUCK-01` | `UI-05` | `TC-05`, `TC-06` | `implemented` |
| `BP-08` | `FR-21` | `UC-18` | `API-01`, `API-04` | `ENT-DUCK-01`, `ENT-DUCK-02`, `ENT-DUCK-05` | `UI-06` | `TC-13` | `implemented` |
| `BP-08` | `FR-22` | `UC-19` | Offline ETL (`build_terassolo_db.py`) | `ENT-DUCK-01` s.d. `ENT-DUCK-07` | N/A | `TC-09`, `TC-13` | `implemented` |

---

## 4. Ringkasan Kesenjangan Teridentifikasi (*Known Gaps*)

| ID Gap | Tingkat | Ringkasan Kesenjangan | Node Terkait | Rencana Mitigasi |
| :--- | :---: | :--- | :--- | :--- |
| `GAP-01` | Tinggi | Evaluasi NL Search baru tercatat pada mode `deterministic_fallback` (35 prompt, 100% slot, 0% halusinasi, rata-rata 70,06 ms); benchmark API LLM riil belum dijalankan dan `_try_llm_parse` memotong `landmarks[:24]` dari 32 *anchor*. | `FR-05`, `NFR-03`, `TC-12` | Hapus batas `landmarks[:24]`, jalankan `pipelines/eval_nl_search.py` memakai API LLM aktif, dan bandingkan akurasi serta latensi (< 3 detik). |
| `GAP-02` | Sedang | `Vitest` dan workflow GitHub Actions CI tercantum pada Proposal Tabel 3.2 dan 3.3, namun belum terpasang di repositori. | `NFR-09`, `TC-16` | Tambahkan konfigurasi `Vitest` pada `frontend/` dan berkas `.github/workflows/ci.yml`. |
| `GAP-03` | Rendah | Ekspor ringkasan survei WhatsApp sekali klik dan tab monitoring admin lanjutan baru lengkap pada prototipe UI target. | `FR-13`, `UI-03`, `UI-05` | Integrasikan generator teks ringkasan WhatsApp pada `CompareModal.tsx`. |
| `GAP-04` | Sedang | Utilitas refresh token tersedia di `backend/auth.py`, tetapi endpoint `POST /api/v1/auth/refresh` belum diekspos di `backend/routers/auth.py`. | `FR-15`, `BP-05` | Ekspos endpoint refresh token tervalidasi `token_version` untuk rotasi sesi tanpa login ulang. |
| `GAP-05` | Rendah | Entitas `nl_query_logs` (`ENT-PG-05`) dan `saved_comparisons` (`ENT-PG-06`) masih berstatus *proposed*. | `ENT-PG-05`, `ENT-PG-06` | Siapkan migrasi Alembic `0002` bila pencatatan audit NL produksi dan bookmark user diaktifkan. |
| `GAP-06` | Info | Layer resmi RDTR, halte BST, dan Perwali NSR No. 24 Tahun 2024 hanya penuh di Kota Surakarta; 3 kabupaten sekitar memakai proksi data merata. | `ENT-DUCK-01`, `FR-08` | Batasan ruang lingkup resmi (Proposal Bab 1.5); ditampilkan transparan pada panel Area Insight. |
| `GAP-07` | Sedang | Verifikasi lapangan 15-20 titik *anchor* (`TC-14`) dan sesi UAT/SUS 10-20 responden (`TC-15`) dijadwalkan pada fase evaluasi April-Mei 2027. | `TC-14`, `TC-15`, `NFR-07`, `NFR-10` | Eksekusi sesuai Tabel 3.4 Proposal memakai lembar survei lapangan dan kuesioner SUS anonim. |
| `GAP-08` | Tinggi | `Dockerfile` dan `requirements-prod.txt` belum memuat dependensi *multi-role*/NL (`sqlalchemy`, `alembic`, `PyJWT`, `argon2-cffi`, `psycopg`, `httpx`) maupun `seed_app_db.py`; `docker-compose.yml` belum memuat PostgreSQL 16. | `NFR-09` | Sinkronkan `requirements-prod.txt`, `Dockerfile`, dan `docker-compose.yml` dengan PostgreSQL 16 serta uji `alembic upgrade head`. |
| `GAP-09` | Tinggi | `frontend/src/lib/api.ts` memanggil `res.json()` pada HTTP `204 No Content` saat `DELETE` *listing* agen atau *anchor* admin. | `FR-17`, `FR-20` | Tangani respons `204 No Content` sebelum memanggil `res.json()` pada helper API frontend. |
| `GAP-10` | Sedang | Latensi hangat `GET /api/v1/hexgrid` tercatat `109,96 ms` (sedikit di atas target `< 100 ms`), sedangkan `/inspect` sudah `29,52 ms`. | `NFR-01`, `TC-10` | Optimalkan serialisasi respons 2.262 sel (`orjson`/cache) agar `/hexgrid` konsisten `< 100 ms`. |
