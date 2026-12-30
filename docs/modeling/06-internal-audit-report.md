# Laporan Audit Internal Pemodelan Sistem TerasSolo

**Tanggal Audit:** 29 Desember 2026  
**Auditor Internal:** Principal Internal Auditor & Master Report Assembler  
**Cakupan Audit:** Seluruh berkas pada `docs/modeling/` (10 dokumen Markdown, 2 berkas JSON, 6 prototipe HTML, dan 1 berkas CSS) serta pemeriksaan keamanan Git repositori `d:\semester 6\ta-ideas-plans\geopulse-alt`.

---

## 1. Executive Audit Scorecard

| No | Dimensi Audit | Kriteria Kelulusan | Temuan Awal | Setelah Remediasi | Skor | Status |
| :-: | :--- | :--- | :---: | :---: | :-: | :---: |
| 1 | **Integritas Knowledge Graph (`knowledge-graph.json`)** | JSON valid, 0 duplikat ID, 0 *broken edge*, 0 *orphan node*, *summary count* sinkron | 1 *orphan node* (`NFR-05`) | 137 node, 227 edge, 0 *broken*, 0 *orphan* | **100%** | `PASS` |
| 2 | **Konsistensi ID Lintas Dokumen** | 100% node KG tercakup pada dokumen pemodelan; 0 ID asing/typo di luar `SEQ-01..05` | 5 ID celah lokal non-kanonik (nomor 11-15) di `01` | 137/137 (100%) tercakup; 0 ID asing | **100%** | `PASS` |
| 3 | **Higiene Diagram Mermaid** | Fence seimbang, hanya tipe diagram didukung, 0 tag HTML (`<br/>`, `<b>`, dll.) | 11 tag `<br/>` di `knowledge-graph.md` | 24 blok Mermaid valid, 0 kesalahan | **100%** | `PASS` |
| 4 | **Kepatuhan Gaya & Narasi (`DESIGN.md` / EYD)** | 0 *em-dash*, 0 istilah terlarang, 0 *AI buzzwords* pada seluruh `.md`/`.html`/`.css` | 30 *em-dash* & 3 kata terlarang di `01` | 0 pelanggaran pada 16 berkas | **100%** | `PASS` |
| 5 | **Kepatuhan Prototipe UI Mandiri (`ui-prototype/`)** | `./tokens.css`, toggle `terassolo-theme`, tautan `.html` valid, 0 gradien ungu-biru | 0 masalah | 6 HTML + `tokens.css` lulus 100% | **100%** | `PASS` |
| 6 | **Keamanan Git (*Zero Unintended Code Drift*)** | 0 modifikasi baru pada `backend/`, `frontend/`, `pipelines/`, `tests/` selama pemodelan | 0 modifikasi baru | 0 modifikasi baru (11 berkas pre-eksisting) | **100%** | `PASS` |
| 7 | **Kepatuhan Template SV UNS (`LAPORAN_PEMODELAN_SISTEM_TERASSOLO.md`)** | Ringkasan 150-250 kata, 5 kata kunci alfabetis, struktur Sampul-Bab I-III-Lampiran | Baru dirakit | Terverifikasi Python (184 kata, 5 kata kunci alfabetis) | **100%** | `PASS` |

---

## 2. Hasil Verifikasi Otomatis

### 2.1 Integritas Canonical Knowledge Graph
Pemeriksaan terotomasi terhadap [knowledge-graph.json](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/knowledge-graph.json) mengonfirmasi validitas penuh struktur graf dengan rincian node sebagai berikut:

| Kategori Node | Prefiks ID | Jumlah | Kesesuaian `summary_counts` |
| :--- | :--- | :---: | :---: |
| Aktor & Sistem Eksternal | `ACT` | 6 | Sinkron |
| Proses Bisnis | `BP` | 8 | Sinkron |
| Kebutuhan Fungsional | `FR` | 22 | Sinkron |
| Kebutuhan Non-Fungsional | `NFR` | 10 | Sinkron |
| *Use Case* | `UC` | 19 | Sinkron |
| Endpoint REST API | `API` | 27 | Sinkron |
| Entitas PostgreSQL | `ENT-PG` | 6 | Sinkron |
| Entitas DuckDB Spatial | `ENT-DUCK` | 7 | Sinkron |
| Tampilan Antarmuka | `UI` | 6 | Sinkron |
| Kasus Uji & KPI | `TC` | 16 | Sinkron |
| Kesenjangan Terbuka | `GAP` | 10 | Sinkron |
| **Total** | **11 kategori** | **137 node / 227 edge** | **0 duplikat, 0 *broken*, 0 *orphan*** |

### 2.2 Keterlacakan Lintas Dokumen (*Cross-Document Traceability*)
- **Cakupan ID Kanonik:** Seluruh **137 dari 137** ID node pada `knowledge-graph.json` (100,0%) direferensikan secara konsisten di seluruh dokumen Markdown (`01` hingga `06`, `knowledge-graph.md`, dan `LAPORAN_PEMODELAN_SISTEM_TERASSOLO.md`).
- **ID Non-KG:** Satu-satunya pola prefiks terstruktur di luar node KG adalah `SEQ-01` hingga `SEQ-05` yang secara sah digunakan sebagai pengenal 5 *Sequence Diagram* pada `03-architecture-and-process-models.md` dan dirujuk kembali pada laporan utama.

### 2.3 Higiene Diagram Mermaid
- Seluruh **24 blok Mermaid** yang tersebar pada dokumen pemodelan (23 blok pada dokumen `02` s.d. `knowledge-graph.md` ditambah 1 blok ringkasan arsitektur pada laporan utama) telah diverifikasi memiliki *fence* terbuka dan tertutup seimbang.
- Seluruh diagram hanya menggunakan tipe yang didukung (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `erDiagram`, `stateDiagram-v2`).
- Jumlah tag HTML (`<br>`, `<br/>`, `<b>`, `<i>`, `<span>`, dsb.) di dalam blok Mermaid: **0**.

### 2.4 Kepatuhan Gaya Penulisan dan Prototipe UI
- **Gaya & Narasi:** Pemeriksaan lintas seluruh 16 berkas `.md`, `.html`, dan `.css` pada `docs/modeling/` memastikan **0** penggunaan *em-dash*, **0** istilah non-baku atau terlarang, serta **0** kata klise pemasaran AI (*AI buzzwords*).
- **Prototipe UI (`ui-prototype/`):** Keenam berkas HTML (`index.html`, `01-landing-anchor-first.html`, `02-map-workspace-area-insight.html`, `03-compare-and-survey-export.html`, `04-agent-dashboard.html`, `05-admin-moderation-portal.html`) memuat tautan `./tokens.css`, menyediakan *toggle* tema persisten `terassolo-theme`, memiliki 100% tautan internal `.html` yang valid, serta bebas dari warna/gradien ungu-biru generik (`#6366f1`, `#8b5cf6`, `indigo`, `purple`, `violet`).

### 2.5 Pemeriksaan Keamanan Git (*Repository Safety Check*)
Pemeriksaan `git diff --name-only` beserta *timestamp* modifikasi berkas mengonfirmasi bahwa 11 berkas kode yang berstatus termodifikasi pada *working tree* (`backend/main.py`, `backend/schemas.py`, `docker-compose.yml`, `requirements.txt`, dan 7 berkas `frontend/src/`) seluruhnya berasal dari *baseline* perubahan *multi-role* sebelum sesi pemodelan dimulai (tercatat pada `01-gap-audit-proposal-vs-system.md` bagian 2.1, *mtime* `15:27-15:33`). Tidak terdapat satu pun modifikasi tidak disengaja pada `backend/`, `frontend/`, `pipelines/`, atau `tests/` selama penyusunan artefak pemodelan di `docs/modeling/`.

---

## 3. Log Temuan dan Remediasi Cacat (*Defects Found & Remediated*)

| ID Cacat | Berkas Terdampak | Temuan Awal Audit Otomatis | Tindakan Remediasi | Verifikasi Ulang |
| :--- | :--- | :--- | :--- | :---: |
| `AUD-01` | `knowledge-graph.json` | Node `NFR-05` (*Kepatuhan UU PDP & Etika AI Kampus*) tidak memiliki relasi (*orphan node*). | Menambahkan edge `VERIFIED_BY` dari `NFR-05` ke `TC-06` (total edge menjadi 227). | `RESOLVED` |
| `AUD-02` | `knowledge-graph.md` | Ditemukan 11 tag HTML `<br/>` pada label node blok Mermaid baris 40-50. | Mengganti seluruh `<br/>` dengan spasi biasa agar sintaks Mermaid bersih 100%. | `RESOLVED` |
| `AUD-03` | `01-gap-audit-proposal-vs-system.md` | Ditemukan 30 *em-dash* dan 3 kemunculan istilah terlarang pada narasi dan tabel. | Menormalisasi seluruh tanda baca dan mengganti istilah ke terminologi baku TerasSolo. | `RESOLVED` |
| `AUD-04` | `01-gap-audit-proposal-vs-system.md` | Menggunakan penomoran lokal 15 item celah yang tidak selaras dengan ID kanonik `GAP-01..10` pada `knowledge-graph.json`. | Menyelaraskan seluruh referensi celah pada Bagian 4 dan 5 ke ID kanonik `GAP-01..GAP-10`. | `RESOLVED` |

---

## 4. Kesiapan Sistem & Peta Jalan Eksekusi Rekayasa (P0 -> P1 -> P2)

Berdasarkan sintesis hasil audit dokumen pemodelan (kesiapan dokumentasi **100%**) dan audit implementasi kode aktual pada [01-gap-audit-proposal-vs-system.md](file:///d:/semester%206/ta-ideas-plans/geopulse-alt/docs/modeling/01-gap-audit-proposal-vs-system.md) (kesiapan sistem terukur **~75%**, dengan 14/14 tes `pytest` lulus), urutan eksekusi rekayasa yang direkomendasikan menuju produksi dan sidang TA adalah sebagai berikut:

### Prioritas P0 (Blocker Produksi & Integrasi Awal)
1. **Sinkronisasi Packaging Docker & PostgreSQL 16 (`GAP-08`):** Lengkapi `requirements-prod.txt`, perbarui `Dockerfile` agar menyalin `alembic/` dan `pipelines/seed_app_db.py`, tambahkan layanan `postgres:16-alpine` pada `docker-compose.yml`, serta uji `alembic upgrade head` + `pytest` pada PostgreSQL 16.
2. **Perbaikan Bug Runtime HTTP `204 No Content` (`GAP-09`):** Tangani respons `204` pada `requestJson()` di `frontend/src/lib/api.ts` agar operasi hapus *listing* agen dan hapus *anchor* admin tidak melempar galat parsing JSON.
3. **Pemasangan Vitest & Pipeline CI (`GAP-02`):** Pasang `vitest` dan `@testing-library/react` pada `frontend/`, tambahkan unit test komponen inti, dan integrasikan ke `.github/workflows/ci-cd.yml`.
4. **Evaluasi API LLM Riil & Perbaikan Truncation Anchor (`GAP-01`):** Hapus pemotongan `landmarks[:24]` pada prompt LLM, isi `unresolved_anchors`, dan jalankan `pipelines/eval_nl_search.py` menggunakan API LLM sungguhan.

### Prioritas P1 (Target Proposal & Penguatan Keamanan)
5. **Optimasi Latensi `/api/v1/hexgrid` ke `< 100 ms` (`GAP-10`):** Kurangi pemanggilan ganda `get_hexgrid()` pada `nl_search.py` dan optimalkan komputasi 2.262 sel dari `109,96 ms` menuju target `< 60 ms`.
6. **Penguatan Siklus Autentikasi & RBAC (`GAP-04`):** Implementasikan `POST /api/v1/auth/refresh`, invalidasi `token_version` saat *logout*, batasi kredensial demo hanya untuk `DEV`, reset moderasi ke `pending` saat *listing* disunting, dan tambahkan *rate limiting*.
7. **Migrasi Skema 0002 & Kebersihan Repositori (`GAP-05`, `GAP-06`):** Implementasikan tabel `nl_query_logs` dan `saved_comparisons`, dokumentasikan asimetri data resmi luar Surakarta, serta bersihkan `README.md` dan dependensi tak terpakai.
8. **Eksekusi Validasi Empiris TA (`GAP-07`):** Jalankan *black-box* lintas 3 peran, audit lapangan 15-20 titik *anchor* Solo Raya, serta sesi UAT + kuesioner SUS 10-20 responden (target `>= 68`).

### Prioritas P2 (Penyempurnaan UX Pra-Sidang)
9. **Kelengkapan CRUD Admin/Agen & Ekspor Survei (`GAP-03`):** Tambahkan `PATCH /api/v1/admin/anchors/{id}`, form sunting lengkap pada modal agen/admin, paginasi daftar *listing*, dan penyempurnaan ekspor ringkasan survei WhatsApp.
