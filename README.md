# TerasSolo: Panduan Lokasi Hunian Solo Raya

**Live Production:** https://terassolo.thearinazs.my.id

TerasSolo adalah adaptasi domain dari [geopulse-solo](../geopulse-solo) (*LokaPas*). Aplikasi ini membantu pendatang baru yang belum mengenal wilayah Kota Solo menyaring zona tempat tinggal (rumah, kontrakan, maupun kos adaptasi awal) berdasarkan titik tujuan harian di seluruh aglomerasi **Solo Raya**.

## Cakupan Data dan Metodologi

- **Cakupan Solo Raya (`2.262` sel H3 Res-9):** Terdiri dari `469` sel di Kota Surakarta (`46,51 km²`) dan `1.793` sel di kawasan penyangga sekitarnya.
  - **Kab. Sukoharjo:** `1.059` sel meliputi Solo Baru/Grogol, Baki, Mojolaban, Pabelan/UMS, hingga Tugu Kartasura.
  - **Kab. Karanganyar:** `506` sel meliputi Colomadu, Jaten/Palur, dan Gondangrejo bagian selatan.
  - **Kab. Boyolali:** `228` sel meliputi Ngemplak dan sekitar Bandara Adi Soemarmo.
- **Sumber Data Terbuka:** Integrasi Overture Maps (`2026-11-18.0`: `22.743` places, `65.666` segmen jalan, `406.764` bangunan), Foursquare Open Source Places (`13.128`), OpenStreetMap Overpass (`1.874` POI dan `2.441` titik sungai utama), WorldPop 2025, VIIRS Nighttime Lights 2025, serta data RDTR, Halte BST, Perwali 24/2024, dan kerawanan banjir BPBD Kota Surakarta (`25.333` total POI ter-deduplikasi).
- **Sistem Penilaian Hibrida:**
  1. **Skor Hunian Berbasis Titik Tujuan (`0` sampai `100`):** Sistem menghitung skor kecocokan terhadap titik tujuan pengguna untuk tiga profil pendatang (`keluarga_muda`, `pekerja_muda`, dan `perantau_awal`). Setiap faktor menyumbang nilai secara aditif (`50 + Σkontribusi == skor`).
  2. **Pengelompokan Karakter Kawasan (`K-Means`, `k=5`):** Seluruh `2.262` sel Solo Raya dikelompokkan ke dalam lima karakter lingkungan (*Silhouette = 0,1810*, *Davies-Bouldin = 1,6762*).
- **Fitur Utama:**
  - Orientasi berbasis titik tujuan di `/` serta peta interaktif `/cek-lokasi` dengan **Top 5 Rekomendasi Zona**.
  - Peringatan rute komuter yang melewati titik padat atau perlintasan kereta api.
  - Pencarian alternatif lebih nyaman (`< 1,5 km`), perbandingan maksimal tiga zona, serta ekspor ringkasan WhatsApp dan daftar cek wajib saat survei.

## Cara Menjalankan Lokal

```bash
# 1. Perbarui DuckDB store (opsional, data/processed/terassolo.duckdb sudah tersedia)
pip install -r requirements.txt
python pipelines/build_terassolo_db.py

# 2. Jalankan backend FastAPI (sekaligus melayani frontend/dist jika sudah dibangun)
uvicorn backend.main:app --reload --port 8000

# 3. Mode pengembangan frontend (opsional)
cd frontend
pnpm install
pnpm dev

# 4. Jalankan seluruh automated test
pytest -v
```

## Dokumen Terkait

- Riset perilaku pendatang dan blueprint produk: [docs/research-0-knowledge-solo.md](docs/research-0-knowledge-solo.md)
- Sistem desain antarmuka: [DESIGN.md](DESIGN.md)
