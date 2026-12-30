# Context Handover: Migrasi Project TA ke `geopulse-alt` (TerasSolo)

Dokumen ini menjadi pegangan operasional untuk melanjutkan seluruh pengerjaan Tugas Akhir **TerasSolo** di repositori **`D:\semester 6\ta-ideas-plans\geopulse-alt`** setelah migrasi dari **`geopulse-solo`** (*LokaPas*). Seluruh keputusan narasi, inventaris file lintas folder, status teknis codebase, dan checklist tindak lanjut dirangkum per **29 Desember 2026**.

---

## 1. Identitas TA & Keputusan Migrasi

- **Mahasiswa:** Dicky Candra Permana (`V3424022`) — Program Studi D3 Teknik Informatika, Sekolah Vokasi UNS
- **Pembimbing:** Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D. (`NIP. 1981112420130201`)
- **Kode SINTAK:** `BPP-FB683BC591A0`
- **Judul Resmi Final (tanpa `*OPEN SOURCE*`):**
  > **RANCANG BANGUN TERASSOLO: SISTEM REKOMENDASI HUNIAN DAN INTELIJEN KAWASAN BERBASIS *NATURAL LANGUAGE QUERY*, DATA GEOSPASIAL, DAN ARSITEKTUR *MULTI-ROLE* DI WILAYAH SOLO RAYA**
- **Konteks Keputusan Pivot (29 Desember 2026):**
  - Berdasarkan hasil diskusi lapangan bersama **Pak Harry** dan **Pak Aji** (notulen lengkap: `D:\semester 6\ta-ideas-plans\geopulse-solo\meeting_2026-12-29_diskusi_lokapas\notulen_2026-12-29_diskusi_lokapas.md`), fokus TA diputuskan beralih dari **LokaPas** (pemilihan lokasi F&B/*coffee shop* di `geopulse-solo`) ke **TerasSolo** (rekomendasi hunian & intelijen kawasan Solo Raya di `geopulse-alt`).
  - Alasan utama: variabel hunian lebih terukur, ruang lingkup lebih realistis untuk diselesaikan utuh, serta relevan langsung bagi kebutuhan pendatang baru di Solo Raya.
- **Live Production URL:** `https://terassolo.thearinazs.my.id`
- **Milestone Administrasi Terdekat:**
  - **29 Des 2026 sore:** Draf PDF proposal (`Draft_Proposal_TerasSolo_V3424022.pdf`, 35 halaman) sudah selesai di-build dan draf chat WA untuk Pak Harry sudah disiapkan untuk dikirim sebelum unggah sistem.
  - **30 Des 2026:** Batas unggah proposal ke sistem **STARTIKA**.
  - **18–29 Jan 2027:** Jadwal Seminar Proposal (Sempro).

---

## 2. Keputusan Narasi & Standar Dokumen yang Sudah Dikunci

Seluruh poin di bawah sudah disepakati dan diterapkan pada `Proposal_TA_TerasSolo_V3424022.md` maupun hasil export DOCX/PDF. **Jaga konsistensi ini pada sesi berikutnya (termasuk saat sinkronisasi PPT Sempro & laporan akhir):**

1. **Dibangun dari awal sebagai satu kesatuan TA:**
   - TerasSolo **tidak** diposisikan sebagai kelanjutan purwarupa awal (`purwarupa`: `0×`).
   - Seluruh sistem (basis data spasial H3, model penilaian aditif, klasterisasi *K-Means*, *natural language query* LLM deterministik + *constraint relaxation*, serta aplikasi web *multi-role*) adalah inti Tugas Akhir.
   - Angka *baseline* purwarupa lama (`Silhouette 0,1810` / `Davies-Bouldin 1,6762`) sudah dihapus dari proposal.
2. **Sistem manajemen *listing* riil vs. data sampel *dummy*:**
   - Fitur manajemen *listing* properti (`user`, `agent`, `admin`, CRUD, moderasi, RBAC JWT) dibangun penuh/riil.
   - Yang bersifat simulasi (*dummy*) hanya **data sampel propertinya** (`100–150` data).
   - Penyebutan `dummy` di proposal dibatasi **4×** saja: **1.5 Ruang Lingkup**, **Tabel 2.1 (Keterbatasan)**, **3.4.1 Pengumpulan Data**, dan **3.6 Etika Penelitian**. Frasa `dummy listing` = `0×`.
3. **Rumusan Masalah non-teknis vs. Tujuan teknis:**
   - **Bab 1.2 (Rumusan Masalah)** fokus pada persoalan/kebutuhan non-teknis.
   - **Bab 1.3 (Tujuan)** menjawabnya secara teknis (basis data spasial, skor aditif, *K-Means*, LLM, *multi-role*, pengujian).
4. **Ringkasan Proposal:**
   - Tetap **3 paragraf**, **229 kata** (dalam rentang 200–300 kata), **tanpa sitasi**, dan **5 kata kunci alfabetis** dipisahkan titik koma (`;`).
5. **Struktur & Pengenalan Lima Pilar Evaluasi:**
   - Lima pilar evaluasi (*akses ke titik tujuan*, *ketenangan lingkungan & lebar jalan*, *kelengkapan fasilitas harian*, *keamanan banjir*, *keterjangkauan biaya kawasan*) diperkenalkan pertama kali di **Bab 2.1.3 (GIS-MCDA)** — tidak lagi muncul menggantung di Bab 1.6 atau Sprint 1.
   - Tidak menggunakan SHAP karena skor aditif linear sudah transparan (*intrinsically explainable*).
   - **Bab 3.4** dipecah menjadi `3.4.1 Pengumpulan Data` (3 jalur, tanpa frasa *"yang saling melengkapi"*) dan `3.4.2 Pengolahan Analitik dan Pencarian Berbasis LLM`. Sesi pengujian pengguna (UAT/SUS) dipindah ke **Bab 3.5 poin 5**.
   - Deteksi **7 simpul rawan kemacetan dan perlintasan sebidang KA** dijelaskan konkret dengan contoh lokasi (Perlintasan KA Pasar Nongko, Simpang Tugu Kartasura, Flyover Palur) dan fungsinya sebagai peringatan rute harian.
6. **Dua Persamaan *Native Editable* Word OMML:**
   - **Persamaan (3.1)** (Bab 3.4.2, hal. 20): skor kecocokan aditif lima pilar sesuai `backend/services/spatial.py`:
     $$S = 50 + \sum_{k=1}^{5} w_k (s_k - 50)$$
   - **Persamaan (3.2)** (Bab 3.5, hal. 22): rumus SUS (Brooke, 1996).
7. **Wawancara & UAT:**
   - **Tidak** menjanjikan wawancara agen properti. Wawancara awal hanya perwakilan pendatang baru; kebutuhan pengelolaan *listing* agen dirumuskan dari observasi portal properti eksisting; sesi UAT menggunakan simulasi peran agen.
8. **Tabel 3.4 (Jadwal & Rencana Kerja):**
   - **8 kolom** (`No | Tahap / Kegiatan | Jan–Jun`, kolom `Target Luaran` sudah dihapus).
   - Dipasang `page_break_before` pada caption agar seluruh tabel + legenda + poin **Kebutuhan Sumber Daya** & **Mitigasi Risiko Pelaksanaan** tampil utuh pada satu halaman (hal. 25).
   - Frasa *"target sidang Juni 2027"* dihapus dari Bab 3.2.
9. **Daftar Pustaka & PDF Hyperlink:**
   - **25/25** referensi Harvard tersinkronisasi dua arah.
   - Seluruh **20 URL eksternal** dibungkus `<w:hyperlink>` asli Word (tetap hitam Times New Roman) agar tautan multi-baris di PDF — termasuk URL panjang BPS Kota Surakarta — tidak terpotong saat diklik.
10. **Status Audit Gaya Bahasa:**
    - `audit_terassolo_proposal.py`: `Blacklist failures: 0`, `em-dash=0`, `en-dash=0`, `Equations: 2`, `BIB SYNC: 25/25`.
    - `wilayah penyangga` sudah diganti menjadi frasa deskriptif (*kawasan sekitar perbatasan / kabupaten sekitar Kota Surakarta*).
    - `terkurasi` dipangkas menjadi **2×**, demografi usia muda `156.200 jiwa` sudah dihapus.
    - Manfaat agen properti sudah disesuaikan menjadi sarana pengelolaan *listing* terstruktur + profil kawasan otomatis.
    - Manfaat pencari hunian: *"tanpa harus melakukan riset wilayah secara manual satu per satu"*.

---

## 3. Inventaris Aset TerasSolo yang Masih di `geopulse-solo` & Scratch

File-file berikut **belum dipindahkan** ke `geopulse-alt` dan perlu disalin pada langkah awal migrasi agar repositori `geopulse-alt` sepenuhnya *self-contained*:

### A. Dokumen Proposal, Presentasi, Diagram, & Arsip (dari `geopulse-solo`)

| Sumber Saat Ini | Rekomendasi Tujuan di `geopulse-alt` | Status / Catatan |
| :--- | :--- | :--- |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\docs\proposal\Proposal_TA_TerasSolo_V3424022.md` | `docs\proposal\Proposal_TA_TerasSolo_V3424022.md` | Terbaru & lolos audit (29 Des 2026, 17:47) |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\Draft_Proposal_TerasSolo_V3424022.docx` | `Draft_Proposal_TerasSolo_V3424022.docx` | Terbaru (1.736.616 bytes, native OMML & hyperlink) |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\Draft_Proposal_TerasSolo_V3424022.pdf` | `Draft_Proposal_TerasSolo_V3424022.pdf` | Terbaru (1.214.320 bytes, **35 halaman**: sampul + i–vi, 1–27, Lampiran 28) |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\docs\proposal\Naskah_Presentasi_Sempro_TerasSolo_V3424022.md` | `docs\proposal\Naskah_Presentasi_Sempro_TerasSolo_V3424022.md` | **Perlu disinkronkan** (masih ada `4× purwarupa`, `11× dummy listing`, judul lama) |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\Presentasi_Sempro_TerasSolo_V3424022.pptx` | `Presentasi_Sempro_TerasSolo_V3424022.pptx` | **Perlu rebuild** setelah naskah presentasi disinkronkan |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\docs\proposal\figures\terassolo_3_1_metode_pengembangan.{html,png}` | `docs\proposal\figures\` | Sudah disinkronkan & re-render 3× DPR |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\docs\proposal\figures\terassolo_3_2_arsitektur_sistem.{html,png}` & `terassolo_3_2_arsitektur_sistem_landscape.png` | `docs\proposal\figures\` | Sudah disinkronkan & re-render 3× DPR (`landscape` untuk PPTX, rotated 90° CCW untuk DOCX) |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\docs\proposal\figures\terassolo_3_3_jadwal_kerja.png` | `docs\proposal\figures\` | Arsip opsional (tidak dipakai di DOCX karena pakai Tabel 3.4 asli) |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\Template_Proposal_TA_SV_UNS.docx` | `docs\proposal\Template_Proposal_TA_SV_UNS.docx` | Acuan template resmi SV UNS |
| `D:\semester 6\ta-ideas-plans\geopulse-solo\meeting_2026-12-29_diskusi_lokapas\notulen_2026-12-29_diskusi_lokapas.md` | `docs\notes\notulen_2026-12-29_diskusi_lokapas.md` | Arsip bukti primer diskusi Pak Harry & Pak Aji (opsional) |

### B. Skrip Build, Audit, & Aset Logo (dari Brain Scratch)

| Sumber Saat Ini | Rekomendasi Tujuan di `geopulse-alt` | Catatan Pembaruan Path |
| :--- | :--- | :--- |
| `C:\Users\candr\.gemini\antigravity\brain\ceb6e7c3-6431-4799-a280-7768f8216a91\scratch\build_proposal_terassolo.py` | `scripts\proposal\build_proposal_terassolo.py` | Versi terbaru (judul tanpa *open source*, Tabel 3.4 8-kolom + `page_break_before`, OMML 3.1 & 3.2, native `<w:hyperlink>`). Perbarui konstanta `MD_PATH`, `OUT_DOCX`, `OUT_PDF`, `LOGO_PATH`, `FIG_3_1..3`. |
| `C:\Users\candr\.gemini\antigravity\brain\ee139218-4182-425d-a40d-e4465e84c03e\scratch\audit_terassolo_proposal.py` | `scripts\proposal\audit_terassolo_proposal.py` | Perbarui path `Proposal_TA_TerasSolo_V3424022.md`. |
| `C:\Users\candr\.gemini\antigravity\brain\ee139218-4182-425d-a40d-e4465e84c03e\scratch\build_sempro_pptx_terassolo.py` | `scripts\proposal\build_sempro_pptx_terassolo.py` | Perbarui path output & sumber gambar sebelum rebuild PPTX. |
| `C:\Users\candr\.gemini\antigravity\brain\ee139218-4182-425d-a40d-e4465e84c03e\scratch\build_terassolo_arch_diagram.py` | `scripts\proposal\build_terassolo_arch_diagram.py` | Generator SVG/PNG Gambar 3.1 & 3.2 (opsional salin jika ingin re-generate dari kode). |
| `C:\Users\candr\.gemini\antigravity\brain\ed978920-00c2-421f-aaa4-a2aeb1a1eee0\scratch\image1.png` | `docs\proposal\figures\logo_uns.png` | Logo UNS untuk Halaman Sampul DOCX. |

---

## 4. Status Teknis Codebase `geopulse-alt` Saat Ini

### A. Status Git & Perubahan *Uncommitted*

- **Base commit terakhir:** `367f3fb` (`feat: add multi-anchor recommendations (1-4 points) and Solo Raya road corridors`)
- **Commit sebelumnya:**
  - `8f7dfd1` — `polish: apply UI/UX, anti-slop, accessibility, and Indonesian humanizer audit`
  - `0bd8522` — `fix: snap anchor presets to active H3 cells and show top recommendations on anchor pick`
  - `bd75214` — `feat: initial TerasSolo Solo Raya residential finder & deployment`
- **File dimodifikasi (belum di-commit):**
  - Backend/config: `backend/main.py`, `backend/schemas.py`, `docker-compose.yml`, `requirements.txt`
  - Frontend: `frontend/src/App.tsx`, `frontend/src/components/{InspectorDrawer,LandingPage,SoloHexMap,TopControlBar}.tsx`, `frontend/src/lib/api.ts`, `frontend/src/types/terassolo.ts`
- **File baru (*untracked*) untuk fitur *multi-role* & *natural language query*:**
  - DB/Auth/API: `alembic.ini`, `alembic/versions/0001_initial_multirole_listings.py`, `backend/auth.py`, `backend/db.py`, `backend/models.py`, `backend/routers/{auth,listings,nl_search,admin}.py`, `backend/services/nl_search.py`
  - Frontend UI: `frontend/src/components/{AdminDashboardModal,AgentDashboardModal,AuthModal,NaturalSearchBar}.tsx`, `frontend/src/lib/auth.ts`
  - Data, Pipeline, & Test: `data/terassolo_app.db`, `data/processed/nl_eval_report.json`, `pipelines/eval_nl_search.py`, `pipelines/seed_app_db.py`, `tests/test_multirole_and_nl.py`

### B. Ringkasan Data & Hasil Evaluasi Awal di Repo

- **Analitik Spasial (`data/processed/terassolo.duckdb`, 5,5 MB):** 2.262 sel H3 Res-9 Solo Raya (`469` Kota Surakarta, `1.059` Kab. Sukoharjo, `506` Kab. Karanganyar, `228` Kab. Boyolali), `25.333` POI ter-deduplikasi, 7 titik rawan macet/perlintasan sebidang KA, dan fitur *multi-anchor* (1–4 titik).
- **App DB & Seeder (`data/terassolo_app.db`, `pipelines/seed_app_db.py`):** Skema SQLAlchemy + Alembic untuk akun `user`/`agent`/`admin`, *verified anchors*, dan `120` data *listing* simulasi (lihat `pipelines/seed_app_db.py` untuk daftar akun demo lokal — **jangan** hardcode/commit kredensial produksi).
- **Evaluasi NL Search (`data/processed/nl_eval_report.json`):** `35` prompt, `109/109` slot (`100%`) pada mode **`deterministic_fallback`**, `0` halusinasi dari `112` *listing* yang dicek, `16` *relaxed queries*, rata-rata latensi `70,06 ms`. *(Catatan: evaluasi mode LLM API riil via OpenAI/Gemini belum tercatat di laporan ini.)*

### C. Environment Variables (Nama Kunci Saja)

- Auth & Runtime: `ENV`, `REQUIRE_JWT_SECRET`, `JWT_SECRET`
- Database: `DATABASE_URL` (default lokal `sqlite:///./data/terassolo_app.db`, produksi PostgreSQL 16)
- LLM Query Parser: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `GEMINI_API_KEY`, `LLM_MODEL`

### D. Perintah Kerja Cepat (di `D:\semester 6\ta-ideas-plans\geopulse-alt`)

```bash
# Seed ulang app DB lokal (idempotent)
python pipelines/seed_app_db.py

# Jalankan backend FastAPI
uvicorn backend.main:app --reload --port 8000

# Jalankan frontend dev server / build produksi
cd frontend && pnpm dev
cd frontend && pnpm build

# Jalankan test & evaluasi NL search
pytest -v
python pipelines/eval_nl_search.py
```

---

## 5. Checklist Tindak Lanjut Prioritas (Next Session di `geopulse-alt`)

- [ ] **P0 — Migrasi Aset & Rapikan Path:** Salin seluruh file pada Bagian 3 ke dalam struktur `geopulse-alt`, lalu ubah path absolut pada `scripts/proposal/*.py` agar mengarah relatif ke repo `geopulse-alt`.
- [ ] **P0 — Tindak Lanjut Review Proposal & STARTIKA:** Tunggu arahan/revisi dari Pak Harry (dan dosen rekan penelaah) atas `Draft_Proposal_TerasSolo_V3424022.pdf`, rebuild via `build_proposal_terassolo.py` jika ada revisi, lalu unggah sebelum deadline **30 Desember 2026**.
- [ ] **P1 — Sinkronisasi Bahan Sempro (target 18–29 Jan 2027):**
  - Perbarui `Naskah_Presentasi_Sempro_TerasSolo_V3424022.md` agar selaras dengan proposal final (hapus `purwarupa`, pangkas `dummy listing`, perbarui judul tanpa `*OPEN SOURCE*`, selaraskan RM non-teknis, lima pilar di awal, Persamaan 3.1/3.2, dan Tabel 3.4 8-kolom).
  - Rebuild `Presentasi_Sempro_TerasSolo_V3424022.pptx` memakai `terassolo_3_2_arsitektur_sistem_landscape.png` dan `terassolo_3_1_metode_pengembangan.png` terbaru.
- [ ] **P1 — Verifikasi & Commit `geopulse-alt`:**
  - Jalankan `pytest -v` dan `cd frontend && pnpm build` untuk memverifikasi seluruh perubahan *uncommitted*.
  - Perbarui `README.md` agar berdiri sendiri sebagai proyek TA TerasSolo (hapus narasi "adaptasi domain dari `geopulse-solo`", tambahkan dokumentasi fitur *natural language query* & *multi-role*, serta perbarui istilah `kawasan penyangga`).
  - Commit rapi perubahan fitur *multi-role* & NL Search + aset proposal yang sudah dipindahkan.
- [ ] **P2 — Pengembangan & Evaluasi TA (Feb–Jun 2027):**
  - Uji `pipelines/eval_nl_search.py` menggunakan API LLM sungguhan (`GEMINI_API_KEY` atau `OPENAI_API_KEY`) dan bandingkan akurasi + latensinya dengan `deterministic_fallback`.
  - Lakukan verifikasi lapangan terhadap `15–20` titik *anchor* dan sampel profil kawasan Solo Raya.
  - Siapkan instrumen UAT + kuesioner SUS (`10–20` responden, termasuk simulasi peran agen).
  - Deploy pembaruan *multi-role* & NL Query ke VPS (`https://terassolo.thearinazs.my.id`) dengan PostgreSQL & `JWT_SECRET` produksi.
