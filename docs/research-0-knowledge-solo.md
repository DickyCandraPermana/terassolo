# Riset & Blueprint Produk: GeoPulse Solo (Hunian Pendatang 0-Knowledge)

**Status:** Baseline Riset & Arsitektur Domain Pivot (`geopulse-alt` dari `../geopulse-solo`)  
**Target Pengguna:** Pendatang baru (*0-knowledge relocators*) yang akan pindah atau mencari rumah/kontrakan/kos di Kota Solo (Surakarta)

---

## 1. Konteks & Tujuan `geopulse-alt`

`geopulse-alt` adalah adaptasi domain dari proyek existing `../geopulse-solo` (**LokaPas**, platform analitik kelayakan lokasi usaha UMKM & simulasi kanibalisasi ruko di Kota Surakarta berbasis Uber H3 Res-9).

Jika `../geopulse-solo` menjawab pertanyaan pebisnis (*"Apakah ruko ini ramai dan tidak terlalu padat saingan?"*), maka `geopulse-alt` membalik perspektifnya untuk menjawab pertanyaan **pendatang baru yang masuk ke Kota Solo dengan 0-knowledge**:

> *"Saya baru pindah ke Solo dan sama sekali belum hafal wilayahnya. Kalau kantor/kampus saya di titik X dan profil kebutuhan saya seperti Y, zona mana saja yang paling masuk akal untuk tinggal, apa komprominya, dan hal apa yang wajib dicek saat survei?"*

**Tesis Produk:** Pendatang 0-knowledge tidak gagal mencari tempat tinggal karena kekurangan iklan properti, melainkan karena **tidak memiliki peta mental (*Awareness Space*)** untuk menyaring zona yang tepat sebelum melakukan survei fisik atau mengikat komitmen finansial (sewa tahunan, kontrak kerja, maupun KPR).

---

## 2. Riset Pola Pencarian Rumah Pendatang 0-Knowledge

### 2.1 Landasan Perilaku Spasial (*Behavioral Geography*)
Merujuk model pencarian hunian **Brown & Moore (1970)** serta studi beban kognitif pada sistem informasi geografis (*Spatial Decision-Making & Cognitive Load*), pencari rumah di kota asing menghadapi tiga kondisi psikologis:

1. **Zero Awareness Space (*Blank-Canvas Paralysis*):** Portal properti konvensional langsung memaksa pengguna mengisi filter wilayah (*"Mau cari di kecamatan/kelurahan mana?"*). Bagi pendatang 0-knowledge, pertanyaan ini langsung menciptakan kebuntuan karena nama kelurahan belum memiliki makna spasial maupun sosial.
2. **Anchor-Point Behavior:** Orientasi awal pendatang selalu bertumpu pada **1–2 titik jangkar (*anchor points*)** yang sudah pasti dalam rutinitas barunya, seperti lokasi kantor baru, kampus, stasiun kereta api, rumah sakit rujukan, atau gerbang tol. Pencarian hunian bergerak memancar dari titik jangkar tersebut.
3. **Bounded Rationality & Proxy Heuristics:** Karena taruhan finansial besar dan waktu riset terbatas, pendatang memakai jalan pintas kognitif (*heuristics*) yang sering meleset: misalnya *"asal dekat pusat kota"*, *"asal paling murah"*, atau percaya klaim brosur *"lokasi strategis & bebas banjir"*.

### 2.2 Lima Fase Pola Nyata Pencarian Rumah di Kota Baru

| Fase | Perilaku Nyata Pendatang | Pertanyaan di Kepala User | Hambatan Utama |
| :--- | :--- | :--- | :--- |
| **1. Anchor-Point Framing** | Berangkat dari titik jangkar pasti (kantor/kampus) + batas anggaran, lalu menebak-nebak radius jarak di peta. | *"Kalau kerja di area X, tinggal sejauh apa yang masih wajar ditempuh tiap hari?"* | Tidak memahami skala kemacetan dan arti jarak di kota baru (5 km di kota besar berbeda jauh dengan 5 km di kota kompak). |
| **2. Crowdsourcing "Aturan Tak Tertulis"** | Mencari informasi warga lokal di X/Twitter, Reddit, Quora, grup Facebook, atau bertanya ke rekan kerja. | *"Area mana yang tenang buat keluarga? Daerah mana yang langganan banjir atau macet?"* | Informasi tercecer di banyak utas, sangat subjektif, sering bias, dan kadang sudah kedaluwarsa. |
| **3. Lifestyle & Proxy Filtering** | Membuka Google Maps untuk mengecek kepadatan faskes, sekolah, pasar/minimarket, kuliner, dan akses jalan besar secara manual. | *"Kalau tinggal di sini, kebutuhan harian gampang dicari atau terisolasi?"* | Beban kognitif tinggi karena harus membandingkan belasan titik di banyak tab sekaligus. |
| **4. Virtual Ground-Truth** | "Keliling" virtual memakai Google Street View untuk memeriksa lebar jalan, kepadatan permukiman, serta kedekatan dengan sungai atau rel kereta. | *"Mobil bisa papasan tidak? Lingkungannya rapi atau masuk gang sempit?"* | Memakan waktu lama dan tidak menangkap kondisi dinamis seperti genangan hujan atau kepadatan jam berangkat kerja. |
| **5. De-Risking / Stepping-Stone** | Banyak pendatang akhirnya memilih kontrak/kos 6–12 bulan lebih dulu sebelum membeli rumah, atau melakukan survei fisik di 3 waktu berbeda (pagi kerja, siang, malam). | *"Bagaimana caranya yakin tidak salah pilih lingkungan sebelum keluar uang besar?"* | Biaya transportasi, akomodasi, dan waktu survei sangat tinggi bagi pendatang dari luar kota. |

### 2.3 Celah Portal Properti Indonesia (Rumah123, OLX, Lamudi)
Riset UX pencarian properti online di Indonesia menunjukkan empat friksi lokasi yang merugikan pendatang baru:
- **Location Blindness:** Banyak listing sengaja menyamarkan alamat atau hanya menaruh titik pin di tengah kecamatan/kantor agen.
- **Klaim Subjektif Tanpa Bukti Spasial:** Deskripsi *"bebas banjir"*, *"akses mobil"*, dan *"dekat fasilitas umum"* tidak disertai jarak terukur atau indikator lingkungan objektif.
- **Ghost Listing & Friksi Survei:** Jadwal survei bergantung penuh pada respons agen via WhatsApp, sementara listing kadaluwarsa sering masih tayang.
- **Efek *Catfish* Visual:** Foto interior rumah tampak bagus dengan lensa lebar, tetapi kondisi jalan masuk dan lingkungan sekitar baru ketahuan setelah datang langsung ke lokasi.

---

## 3. Blind Spot Khusus Pendatang 0-Knowledge di Kota Solo

Pendatang yang baru pertama kali mencari hunian di Solo hampir selalu melewatkan lima karakter lokal berikut:

1. **Jebakan Batas Administratif (Kota Surakarta vs Solo Raya / *Urban Fringe*)**
   - Luas wilayah resmi **Kota Surakarta** hanya sekitar **46,51 km²**, sehingga lahan permukiman di dalam batas kota sangat terbatas dan harga tanahnya relatif tinggi.
   - Pendatang 0-knowledge sering hanya mengetik *"Kota Surakarta"* di portal properti. Padahal secara fungsional komuter, wilayah penyangga (*urban fringe*) seperti **Colomadu (Karanganyar)**, **Solo Baru / Grogol / Baki / Kartasura (Sukoharjo)**, serta **Ngemplak / pinggiran Mojosongo (Boyolali)** sudah menjadi kantong hunian utama pekerja Solo.

2. **Jebakan Topografi Mangkok & Dua Tipe Banjir Solo**
   - Wilayah Kota Surakarta memiliki karakter cekungan yang dilalui Sungai Bengawan Solo beserta anak sungainya (Kali Anyar, Kali Pepe, dan Kali Premulung).
   - **Tipe A — Luapan Bengawan Solo** (genangan bervolume besar dan relatif lebih lama surut saat muka air tinggi): perlu diwaspadai di bantaran **Pasar Kliwon** dan **Jebres** (seperti Semanggi, Sangkrah, Kedunglumbu, Joyosuran, Pasar Kliwon, Sewu, Pucangsawit).
   - **Tipe B — Banjir Kiriman / Genangan Cepat Kali Anyar, Kali Pepe, & Premulung** (naik cepat saat hulu di Boyolali/Karanganyar hujan deras): memiliki titik rawan di sebagian **Kadipiro, Sumber, Banyuanyar, Gilingan, Nusukan, Gandekan, Bumi**, serta titik genangan lokal di sekitar **Pajang, Tipes, dan Joyotakan** saat hujan ekstrem.

3. **Jebakan Bottleneck Harian & Perlintasan Sebidang Kereta Api**
   - Lalu lintas Solo memang jauh lebih ringan dibanding Jakarta atau Bandung, tetapi memiliki titik friksi harian yang memengaruhi kenyamanan komuter:
     - **Perlintasan Sebidang KA:** Frekuensi tinggi KRL Solo–Jogja, kereta jarak jauh, dan KA Batara Kresna memicu antrean rutin, terutama di **Perlintasan Pasar Nongko**, koridor **Jl. S. Parman / HOS Cokroaminoto**, kawasan **Ledoksari / Jebres**, serta jalur komuter **Kartasura–Makamhaji**.
     - **Gerbang Komuter Utama:** Koridor barat (**Tugu Kartasura – Pabelan/UMS – Kleco**), selatan (**Jembatan Bacem – Bundaran Solo Baru**), utara (**koridor Joglo – Gilingan – Proliman Balapan**), area kampus **UNS Kentingan**, serta koridor bisnis/belanja (**Slamet Riyadi, Pasar Gede, Klewer**) saat jam sibuk dan akhir pekan/CFD.

4. **Jebakan Mikro-Fisik: Lebar Jalan & Kualitas Air Bersih**
   - Baik di perkampungan padat dalam kota maupun di klaster perumahan murah pinggiran, cukup banyak unit hunian berada di gang sempit yang tidak memungkinkan dua mobil berpapasan.
   - Di beberapa titik padat atau dekat bantaran sungai, kualitas air tanah (sumur) kurang ideal untuk konsumsi sehingga ketersediaan sambungan **PDAM** menjadi poin verifikasi wajib saat survei.

5. **Jebakan Mobilitas Tanpa Kendaraan Pribadi (Cakupan BST & Feeder)**
   - Solo memiliki jaringan **Batik Solo Trans (BST)** dan angkutan *feeder* yang menjangkau koridor utama kota secara cukup rapat (**675 titik halte BST** tercatat pada data infrastruktur RDTR Surakarta), tetapi jangkauannya mulai menipis di kantong-kantong permukiman pinggiran.

---

## 4. Bedah Persona Utama Pendatang 0-Knowledge (3 Profil Hunian)

Secara arsitektural, `../geopulse-solo` melayani 3 kategori usaha (`coffee_shop`, `laundry`, `minimarket`). Untuk `geopulse-alt`, struktur 3 pilihan ini diadaptasi menjadi **3 Profil Pendatang Hunian** yang langsung memetakan bobot fitur spasial di DuckDB:

| Dimensi | 1. Keluarga Muda / Pekerja Mutasi (`keluarga_muda`) | 2. Profesional Muda / Pekerja Remote (`pekerja_muda`) | 3. Perantau Awal / Mahasiswa (`perantau_awal`) |
| :--- | :--- | :--- | :--- |
| **Profil & Kebutuhan** | Pindah bersama pasangan/anak; mencari rumah tapak atau kontrakan 2–3 kamar untuk tinggal jangka menengah–panjang. | Lajang atau pasangan tanpa anak; mencari rumah mungil, paviliun, atau kontrakan modern yang praktis. | Mahasiswa (UNS/UMS/ISI) atau pekerja kontrak tahun pertama yang mencari hunian *stepping-stone* 6–12 bulan. |
| **Anchor Point Khas** | Kantor dinas/perusahaan, rumah sakit, sekolah anak, akses tol/stasiun. | Kantor pusat kota, coworking/cafe hub, stasiun Solo Balapan/Purwosari. | Kampus (UNS Kentingan, UMS, ISI), halte utama BST, terminal/stasiun. |
| **Prioritas Spasial (Fitur DuckDB)** | - Dominasi permukiman tenang (`rdtr_res_share` tinggi, `rdtr_comm_share` & `viirs_ntl_2025` tidak terlalu bising)<br>- Akses jalan mobil lega (`restricted_road_ratio` rendah, `residential_roads` & `major_roads` seimbang)<br>- Kedekatan sekolah & faskes (`edu`, `office_health`)<br>- Aman risiko banjir | - *Livability* & fasilitas harian lengkap (`food_drink`, `retail`)<br>- Akses arteri & transportasi (`major_roads`, `bst_stops_500m`)<br>- Lingkungan usia produktif & hidup di malam hari (`wp_youth_share`, `viirs_ntl_2025` moderat–baik)<br>- Jarak pendek ke pusat kota / anchor (`dist_ppk_km`) | - Kelas biaya kawasan terjangkau (`perwali_nsr_jt` rendah / Zona C–D)<br>- Dekat kampus & ekosistem kos (`dist_campus_km`, `kos_dorm_count`)<br>- Akses jalan kaki ke BST (`bst_stops_500m`) bagi yang belum bawa kendaraan<br>- Kuliner & kebutuhan harian padat (`food_drink`, `retail`) |
| **Deal-Breaker** | Kelurahan rawan banjir tinggi, gang sempit tidak masuk mobil, kebisingan pasar/komersial padat. | Area terisolasi minim kuliner/minimarket, titik macet gerbang komuter yang jauh dari anchor. | Kawasan komersial premium mahal (Zona A), area sepi tanpa angkutan umum atau warung harian. |

---

## 5. User Journey End-to-End MVP (`Anchor-First, Bukan Kecamatan-First`)

Alur pengguna dirancang mengikuti 2 rute SPA yang sudah ada pada `../geopulse-solo` (`/` dan `/cek-lokasi`):

```mermaid
flowchart LR
    A["1. Landing Page (/): Pilih Profil Pendatang + Ketik Anchor Point + Preferensi Jarak"] --> B["2. Peta Mental Map (/cek-lokasi): Heatmap Skor Kecocokan + Top 3-5 Rekomendasi Zona"]
    B --> C["3. Inspector Drawer: Skor Hunian, Kenyamanan & Akses, Kewaspadaan Lingkungan, Alternatif Geser (< 1,5 km)"]
    C --> D["4. CompareModal & Persiapan Survei: Bandingkan 2-3 Zona + Salin Ringkasan WA & Checklist Lapangan"]
```

### Tahap 1 — Orientasi Cepat di Landing Page (`/`)
- Widget **"Mulai dari Titik Tujuanmu"** menggantikan pemilihan kategori UMKM:
  1. Pilih 1 dari 3 **Profil Pendatang** (`Keluarga Muda`, `Profesional Muda`, `Perantau Awal`).
  2. Ketik atau pilih **Anchor Point** (kantor, kampus, stasiun, rumah sakit) lewat autocomplete `/api/v1/search` yang sudah mengindeks **15.875 POI** di Kota Surakarta.
  3. Pilih preferensi radius komuter (misal `<= 15 menit` / `<= 3 km` vs fleksibel).
- Klik CTA utama langsung mengarahkan ke `/cek-lokasi` dalam keadaan peta sudah terfokus pada Anchor Point dan menampilkan zona terbaik di sekitarnya.

### Tahap 2 — Membangun Mental Map di Peta H3 (`/cek-lokasi`)
- Seluruh **469 sel H3 Res-9** menampilkan **Skor Kecocokan Hunian (0–100)** yang dihitung dinamis berdasarkan **Profil Pendatang + Kedekatan ke Anchor Point**.
- Pin khusus menandai lokasi **Anchor Point** pengguna agar orientasi arah (utara/selatan/timur/barat) langsung terbentuk.
- Panel/strip **Top 3–5 Rekomendasi Zona** langsung menyorot kandidat terbaik dengan tag karakter singkat yang mudah dipahami pendatang (contoh: *"Tenang & Ramah Keluarga"*, *"Strategis Dekat BST"*, *"Hemat & Dekat Kampus"*).

### Tahap 3 — Inspeksi Zona dalam Bahasa "Warga Lokal" (`InspectorDrawer`)
Menggantikan metrik UMKM dengan 3 pilar evaluasi hunian:
1. **Skor Kecocokan Hunian (`0–100`)**: kesesuaian keseluruhan zona terhadap profil + jarak ke titik jangkar.
2. **Kenyamanan & Akses**: proporsi zonasi permukiman RDTR, indikasi lebar jalan (*road access* vs `restricted_road_ratio`), jumlah halte BST radius 500 m, serta fasilitas harian (faskes, sekolah, kuliner, ritel).
3. **Kewaspadaan Lingkungan**: status kerawanan banjir tingkat kelurahan/DAS, kelas kawasan biaya hidup/lahan (Zona A–D Perwali 24/2024), serta tingkat aktivitas komersial/kebisingan.

Dilengkapi:
- **Kenapa Zona Ini Cocok / Perlu Diwaspadai?**: dekomposisi kontribusi faktor positif dan catatan risiko dalam bahasa sehari-hari.
- **Carikan Alternatif Lebih Nyaman / Lebih Hemat (`< 1,5 km`)**: adaptasi dari fitur relokasi counterfactual untuk menunjukkan sel tetangga yang lebih tenang, lebih aman banjir, atau lebih rendah kelas harganya dibanding sel yang sedang dibuka.

### Tahap 4 — Komparasi & Persiapan Survei (`CompareModal` + Ringkasan WA)
- Pengguna dapat menyimpan **2–3 kandidat zona** ke tray perbandingan (`localStorage`) dan melihat tabel perbandingan berdampingan (jarak ke anchor, skor cocok, dominasi permukiman, akses mobil/BST, kelas harga Zona A–D, risiko banjir).
- Tombol **Salin Ringkasan WA + Checklist Survei Lapangan** menghasilkan teks siap kirim ke pasangan/keluarga/agen properti, lengkap dengan **checklist verifikasi spesifik lokasi** (misal: otomatis menyisipkan *"Cek akses masuk 2 mobil"* bila `restricted_road_ratio` sel tinggi, atau *"Tanya warga soal riwayat genangan hujan deras"* bila kelurahan termasuk area rawan banjir BPBD).

---

## 6. Audit Aset `../geopulse-solo` & Blueprint Tweak (Reuse vs Tweak Matrix)

Berdasarkan inspeksi langsung terhadap struktur DuckDB (`data/processed/geopulse_solo.duckdb`), backend FastAPI (`backend/`), dan frontend React (`frontend/src/`):

### 6.1 Inventaris Aset Existing yang Sudah Terverifikasi
- **`h3_cells` (469 sel H3 Res-9, cakupan resmi Kota Surakarta 46,51 km²):** Sudah memiliki `h3_id`, `zone_name`, `kelurahan_name`, `kecamatan_name`, `commercial_zone_tier` (Zona A–D), `perwali_nsr_jt`, `rdtr_comm_share`, `rdtr_res_share`, `dist_ppk_km`, `bst_stops_500m`, `est_population`, `wp_pop_2025`, `wp_youth_share`, `viirs_ntl_2025`, `kos_dorm_count`, `dist_campus_km`, `road_segments`, `major_roads`, `residential_roads`, `restricted_road_ratio`, `building_count`, `res_buildings`, `comm_buildings`, `building_coverage`, `total_pois`.
- **`poi_entities` (15.875 POI inti Kota Surakarta):** Terkelompok dalam `demand_group` (`other`: 5.662, `food_drink`: 4.384, `retail`: 2.969, `office_health`: 1.416, `edu`: 1.263, `transit`: 181) yang langsung dapat dipakai sebagai basis pencarian **Anchor Point** maupun hitungan fasilitas sekitar.
- **Lapisan Spasial & Infrastruktur (`admin_boundary`, `official_roads`, `surakarta_rdtr_zones.parquet`, `surakarta_rdtr_infra.parquet`):** Mencakup 8.938 poligon pola ruang RDTR (`residential` 5.016, `commercial` 3.735, `office` 187) dan 675 titik `halte_bst`.
- **Pondasi Aplikasi & UI (`DESIGN.md`):** Arsitektur FastAPI + DuckDB, sistem desain Light-first (*Warm Stone* `#FAFAF8` + *Deep Solo Teal* `#0F766E`, font `Plus Jakarta Sans`), serta komponen peta `SoloHexMap`, `InspectorDrawer`, `CounterfactualCard`, `CompareModal`, `BenchmarkModal`, `TopControlBar`, dan `LandingPage`.

### 6.2 Matriks Reuse vs Tweak

| Komponen | Strategi | Rincian Tweak untuk `geopulse-alt` |
| :--- | :---: | :--- |
| **Database Inti (`h3_cells`, `poi_entities`, `official_roads`, `admin_boundary`)** | **Reuse (~85%)** | Gunakan ulang 469 sel H3 Res-9, 15.875 POI, dan jaringan jalan. Tambahkan tabel/kolom lookup **Risiko Banjir Kelurahan (BPBD Surakarta)** dan opsional koordinat **titik perlintasan KA / bottleneck**. |
| **Scoring Engine (`backend/services/spatial.py` & `backend/schemas.py`)** | **Tweak Utama** | Ganti model kelayakan UMKM + Huff Cannibalization dengan **Residential Fit Scoring** berbasis 3 profil (`keluarga_muda`, `pekerja_muda`, `perantau_awal`), fungsi jarak ke Anchor Point dinamis (`anchor_lat`, `anchor_lon`), serta kontribusi faktor yang transparan (*Explainable Feature Contributions*). |
| **Counterfactual Relocation (`find_counterfactual`)** | **Tweak Ringan** | Ubah kriteria optimasi dari *"kurangi kanibalisasi ruko"* menjadi *"cari sel tetangga (`<= 1,5 km`) dengan skor kecocokan lebih tinggi, risiko banjir lebih rendah, atau lebih tenang/terjangkau"*. |
| **Search Endpoint (`/api/v1/search`)** | **Reuse + Perluas Label** | Langsung dipakai sebagai **Anchor Point Picker** (cari kampus, kantor, stasiun, RS, atau nama kawasan). |
| **Landing Page (`LandingPage.tsx`)** | **Tweak Copy & Widget** | Ubah form hero menjadi **Widget Anchor & Profil Pendatang**; ubah showcase komparasi menjadi contoh nyata *"Tinggal di Area Padat/Rawan vs Zona Rekomendasi yang Lebih Nyaman"*. |
| **Workspace Peta & Drawer (`SoloHexMap.tsx`, `TopControlBar.tsx`, `InspectorDrawer.tsx`, `CompareModal.tsx`)** | **Tweak UI & Kamus Bahasa** | Terapkan kamus bahasa pendatang hunian, tampilkan **Pin Anchor Point** + garis jarak ke sel terpilih, tampilkan **Top Rekomendasi Zona**, dan tambahkan **Checklist Survei Lapangan** otomatis pada fitur *Salin Ringkasan WA*. |
| **Identitas & Konfigurasi (`frontend/src/config/brand.ts`)** | **Tweak Konfigurasi** | Pisahkan brand, deskripsi, dan kamus istilah dari *LokaPas* menjadi identitas hunian Solo. |

### 6.3 Tiga Keputusan Terbuka Sebelum Implementasi

1. **Cakupan Wilayah MVP:**
   - *Opsi A (Cepat & Konsisten):* Pertahankan **469 sel Kota Surakarta** dulu (seluruh data RDTR, Perwali 24/2024, dan WFS 100% seragam), sambil menambahkan catatan orientasi tentang kawasan penyangga (*urban fringe* Colomadu, Solo Baru, Kartasura).
   - *Opsi B (Cakupan Penuh Solo Raya):* Perluas grid H3 ke wilayah penyangga Karanganyar/Sukoharjo/Boyolali sejak awal, dengan konsekuensi data RDTR dan Perwali tidak tersedia seragam di luar batas Kota Surakarta sehingga skema fitur perlu disesuaikan.
2. **Pendekatan Scoring:**
   - *Opsi A (Transparent Multi-Criteria Weighted Scoring + Anchor Decay):* Bobot eksplisit per profil pendatang, cepat dihitung *real-time* saat user mengganti Anchor Point, dan sangat mudah dijelaskan alasannya ke pengguna awam.
   - *Opsi B (Hybrid + ML Typology/Clustering):* Menambahkan *clustering* tipologi lingkungan hunian atau model prediksi untuk kebutuhan validasi akademik jika proyek ini juga ditujukan sebagai alternatif topik TA.
3. **Identitas Brand `geopulse-alt`:**
   - Tetap memakai nama **GeoPulse Solo (Hunian)** atau menyiapkan nama baru yang terpisah dari *LokaPas*?
