# TerasSolo: Sistem Rekomendasi Hunian dan Intelijen Kawasan Solo Raya

**Live Production:** https://terassolo.thearinazs.my.id

TerasSolo adalah aplikasi web rekomendasi hunian dan intelijen kawasan berbasis *natural language query*, data geospasial, dan arsitektur *multi-role* di wilayah aglomerasi **Solo Raya**. Aplikasi ini membantu pendatang baru menyaring kandidat lokasi tempat tinggal (rumah tapak, kontrakan, tanah kavling, maupun kos) mulai dari titik tujuan harian (*anchor point*) tanpa harus menghafal nama kecamatan atau kelurahan setempat.

## Cakupan Data dan Metodologi

- **Cakupan Solo Raya (`2.262` sel Uber H3 Res-9):** Terdiri dari `469` sel di Kota Surakarta (`46,51 km²`) dan `1.793` sel di kabupaten sekitar Kota Surakarta:
  - **Kab. Sukoharjo:** `1.059` sel meliputi Solo Baru/Grogol, Baki, Mojolaban, Pabelan/UMS, hingga Tugu Kartasura.
  - **Kab. Karanganyar:** `506` sel meliputi Colomadu, Jaten/Palur, dan Gondangrejo bagian selatan.
  - **Kab. Boyolali:** `228` sel meliputi Ngemplak dan sekitar Bandara Adi Soemarmo.
- **Sumber Data Geospasial Open Source & Regulasi Lokal:** Integrasi Overture Maps (`2026-11-18.0`: `22.743` places, `65.666` segmen jalan, `406.764` bangunan), Foursquare Open Source Places (`13.128`), OpenStreetMap Overpass (`1.874` POI dan `2.441` titik sungai utama), WorldPop 2025, VIIRS Nighttime Lights 2025, serta data RDTR, Halte BST, Perwali Surakarta No. 24/2024, dan zona banjir BPBD Kota Surakarta (`25.333` total POI ter-deduplikasi).
- **Model Analitik & Pencarian Deterministik:**
  1. **Skor Kecocokan Hunian Aditif 5 Pilar (`0` sampai `100`):** Menghitung kontribusi berbobot untuk tiga profil pendatang (`keluarga_muda`, `pekerja_muda`, dan `perantau_awal`) pada lima pilar (akses ke titik tujuan, ketenangan & lebar jalan, kelengkapan fasilitas harian, keamanan banjir, dan keterjangkauan biaya kawasan) dengan invarian aditif `50 + Σkontribusi == skor`.
  2. **Klasterisasi Karakter Kawasan (`K-Means`, `k=5`):** Mengelompokkan seluruh `2.262` sel Solo Raya ke dalam lima karakter lingkungan.
  3. **Natural Language Query Berbasis LLM + Constraint Relaxation:** Menerjemahkan kalimat kebutuhan menjadi parameter JSON tervalidasi Pydantic dengan *fallback* parser deterministik dan pelonggaran syarat transparan saat *exact match* kosong (`0%` halusinasi properti).
- **Arsitektur Multi-Role (`user`, `agent`, `admin`):**
  - **Pencari Hunian (`user`):** Orientasi *anchor-first* (1–4 titik tujuan), pencarian *natural language*, peta interaktif H3, peringatan 7 simpul macet/perlintasan sebidang KA, alternatif lebih nyaman (`< 1,5 km`), perbandingan maksimal 3 zona, serta ekspor ringkasan WhatsApp, KML, dan *checklist* survei.
  - **Agen Properti (`agent`):** Manajemen CRUD *listing* properti terstruktur dengan profil kawasan otomatis dan pelacakan *lead click*.
  - **Administrator (`admin`):** Moderasi antrean *listing* dan kurasi tabel *verified anchor* untuk meminimalkan *geocoding noise*.

## Cara Menjalankan Lokal

```bash
# 1. Instal dependensi & seed basis data aplikasi lokal (idempotent)
pip install -r requirements.txt
python pipelines/seed_app_db.py

# 2. Jalankan backend FastAPI (sekaligus melayani frontend/dist jika sudah dibangun)
uvicorn backend.main:app --reload --port 8000

# 3. Mode pengembangan frontend (opsional)
cd frontend
pnpm install
pnpm dev

# 4. Jalankan seluruh automated test & evaluasi NL search
pytest -v
python pipelines/eval_nl_search.py
```

## Dokumen Terkait

- Sistem desain antarmuka: [DESIGN.md](DESIGN.md)
- Dokumen proposal & presentasi TA: [docs/proposal/](docs/proposal/)
- Pemodelan sistem lengkap (SV UNS), Knowledge Graph, Audit Gap, & Prototipe UI Mandiri: [docs/modeling/LAPORAN_PEMODELAN_SISTEM_TERASSOLO.md](docs/modeling/LAPORAN_PEMODELAN_SISTEM_TERASSOLO.md)
- Riset perilaku pendatang baru Solo Raya: [docs/research-0-knowledge-solo.md](docs/research-0-knowledge-solo.md)
