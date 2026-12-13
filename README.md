# TerasSolo (Tentative) — Panduan Lokasi Hunian Solo Raya untuk Pendatang 0-Knowledge

> Adaptasi domain dari [geopulse-solo](../geopulse-solo) (*LokaPas*) untuk membantu pendatang baru yang belum mengenal peta mental Kota Solo menyaring zona tempat tinggal (rumah, kontrakan, atau kos adaptasi awal) secara *anchor-first* di seluruh aglomerasi **Solo Raya**.

## Cakupan Data & Metodologi

- **Cakupan Solo Raya (`2.262` Sel H3 Res-9):**
  - **Kota Surakarta:** `469` sel resmi (`46,51 km²`)
  - **Kawasan Penyangga (`1.793` sel):** `1.059` sel Kab. Sukoharjo (Solo Baru/Grogol, Baki, Mojolaban, Pabelan/UMS, Kartasura hingga Tugu Kartasura), `506` sel Kab. Karanganyar (Colomadu, Jaten/Palur, Gondangrejo selatan), dan `228` sel Kab. Boyolali (Ngemplak/Bandara Adi Soemarmo).
- **Integrasi Data Terbuka:** Overture Maps (`2026-11-18.0`: `22.743` places, `65.666` segmen jalan, `406.764` bangunan), Foursquare Open Source Places (`13.128`), OpenStreetMap Overpass (`1.874` POI + `2.441` titik koridor sungai utama), WorldPop 2025 & VIIRS Nighttime Lights 2025, serta RDTR/Halte BST/Perwali 24/2024 dan daftar kelurahan rawan BPBD Kota Surakarta (`25.333` total POI ter-deduplikasi).
- **Hybrid Scoring Engine:**
  1. **Real-Time Anchor-Aware Multi-Criteria (`0–100`):** Menghitung skor kecocokan secara dinamis terhadap *Anchor Point* pengguna (kantor, kampus, stasiun, atau RS) untuk 3 profil pendatang (`keluarga_muda`, `pekerja_muda`, `perantau_awal`) dengan dekomposisi kontribusi faktor yang bersifat *exact additive* (`50 + Σkontribusi == skor`).
  2. **Unsupervised K-Means Archetypes (`k=5`):** Mengelompokkan `2.262` sel Solo Raya ke dalam 5 karakter lingkungan (`Pusat Kota & Komersial`, `Koridor Kampus & Perantau`, `Permukiman Inti Kota`, `Suburban Nyaman & Lega`, `Pinggiran Tenang & Hemat`; *Silhouette = 0.1810*, *Davies-Bouldin = 1.6762*).
- **Fitur Utama Pendatang 0-Knowledge:**
  - *Anchor-First Orientation* di beranda `/` dan workspace `/cek-lokasi` + Top 5 Rekomendasi Zona.
  - Peringatan rute komuter melewati titik *bottleneck* (seperti Perlintasan KA Pasar Nongko, Tugu Kartasura, Pabelan/UMS, Jembatan Bacem–Solo Baru).
  - Rekomendasi alternatif lebih nyaman (`< 1,5 km`), perbandingan 2–3 kandidat zona, serta ekspor **Ringkasan WhatsApp + Checklist Wajib Saat Survei**.

## Cara Menjalankan Lokal

```bash
# 1. Refresh DuckDB store (opsional — data/processed/terassolo.duckdb sudah tersedia)
pip install -r requirements.txt
python pipelines/build_terassolo_db.py

# 2. Jalankan Backend FastAPI (sekaligus melayani frontend/dist jika sudah di-build)
uvicorn backend.main:app --reload --port 8000

# 3. Mode pengembangan Frontend (opsional)
cd frontend
pnpm install
pnpm dev

# 4. Jalankan seluruh automated test
pytest -v
```

## Dokumen Terkait

- Riset perilaku 0-knowledge & blueprint produk: [docs/research-0-knowledge-solo.md](docs/research-0-knowledge-solo.md)
- Sistem desain UI: [DESIGN.md](DESIGN.md)
