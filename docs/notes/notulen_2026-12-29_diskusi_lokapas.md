# Notulen & Analisis Diskusi: Validasi LokaPas & Arah Tugas Akhir

- **Tanggal & Waktu:** Selasa, 29 Desember 2026 (nama file `20261229_110922.aac` — indikasi mulai ±11:09 WIB; catatan pada `[01:19:12]` terdengar ucapan *"Udah mau jam sepuluh ya?"*, lihat Bagian 6)
- **Durasi Rekaman:** `01:47:59` (`6.478,81` detik; diskusi substantif TA: `00:00–01:25:30` dan `01:34:05–01:39:48`, penutupan: `01:46:43–01:47:46`, sisanya obrolan santai/personal)
- **Sumber Rekaman:** [20261229_110922.aac (Google Drive)](https://drive.google.com/file/d/1BkbjmBlIEV-q_DdvPEgxXtrPnSh7dBpb/view?usp=drivesdk) · Audio normalisasi: [20261229_110922.mp3](file:///d:/semester%206/ta-ideas-plans/geopulse-solo/meeting_2026-12-29_diskusi_lokapas/audio/20261229_110922.mp3)
- **Peserta (terverifikasi dari audio):**
  - **Dicky** — Mahasiswa D3 Teknik Informatika SV UNS (`V3424022`), pengembang LokaPas (domisili Klaten)
  - **Pak Harry** — Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D., Dosen Pembimbing TA
  - **Pak Aji** — Rekan Pak Harry / praktisi bisnis kuliner di Solo (pendiri *Duren Rakyat* di Mojosongo & UNS, *Kedai Mekar Jaya* di Slamet Riyadi, usaha katering, pembina/pengurus di HIPMI Solo; pernah tinggal 7 tahun di Australia bersama Pak Harry)
- **Produk / Referensi yang Dibahas:** Peta prototipe **LokaPas** (Kota Solo), **`domain.com.au`** (didemokan Pak Aji lewat HP), **`rumah123.com`**, data **BPS Surakarta**, **Google Maps Reviews**, serta wacana sistem **POS/kasir**.

---

## 1. Ringkasan Eksekutif (Key Takeaways)

1. **Asumsi utama LokaPas (*concept-first* untuk calon pemilik *coffee shop*) mendapat koreksi lapangan yang tajam.** Baik Pak Aji maupun Pak Harry sepakat variabel penentu sukses usaha F&B terlalu banyak dan sangat berbeda antarjenis bisnis (*hobby/destination*, *crowd/foot-traffic*, *legendary status*). Di lapangan, pelaku usaha justru sering bergerak **terbalik (*location-first*)**: dapat tempat/properti dulu karena keterbatasan modal, baru memikirkan konsep usahanya (`[32:18]`, `[50:55–51:16]`, `[58:20–58:41]`).
2. **Kelemahan terbesar model bisnis LokaPas saat ini adalah *continuous use*.** Untuk pengusaha F&B, pemetaan lokasi cenderung **sekali pakai** — setelah 1–3 bulan buka, mereka sudah punya data pelanggan sendiri (contoh: catat plat nomor, pantau CCTV) (`[40:26–40:42]`, `[42:39–43:20]`). Pengusaha UMKM juga sensitif biaya dan enggan memakai aplikasi berlangganan karena khawatir data transaksi terbuka saat audit pajak/PAD 10% (`[01:02:55–01:04:25]`).
3. **Universitas/mahasiswa dinilai sebagai "konsumen anomali", dan *coffee shop* disebut memasuki fase jenuh (*peak trend → decline*).** Pak Aji membagi bukti nyata: *Duren Rakyat* cabang UNS tutup (*KO*) dalam < 1 tahun karena *crowd* ramai tetapi daya beli rendah (`[21:03–22:03]`). Sementara itu, kontrak *Duren Rakyat* Mojosongo (4 tahun, berakhir Okt 2027) tidak diperpanjang karena kenaikan sewa **120%** di wilayah *price-sensitive* (`[01:37:07–01:38:49]`). Menurut Pak Aji, tren *coffee shop* sudah mendekati *peak trend* menuju *decline*, sementara **wedangan** mulai bangkit secara siklus (`[55:00–56:20]`).
4. **Pak Harry dan Pak Aji kompak merekomendasikan penyederhanaan *scope* dan cenderung mendukung Opsi 2 (Rekomendasi Hunian / Properti untuk Pendatang).** Pak Harry secara eksplisit menyatakan paling condong ke **hunian** (*"Wis kuwi paling well kuwi, Mas"*, `[01:06:31]`), sedangkan Pak Aji menilai variabelnya **lebih simpel** dibanding *coffee shop* (`[39:56]`) dan punya potensi ***continuous buy*** bila menyasar agen properti (`[40:52]`) atau model *pay-per-access / freemium blur* untuk pencari rumah (`[01:07:00–01:08:47]`).
5. **Muncul cetak biru alternatif yang konkret (`domain.com.au` + LLM + *dummy listing*).** Pak Aji mendemokan `domain.com.au` (fitur gratis: POI, *school catchment*, *market insight*; berbayar: *crime rates*, *household income*). Pak Harry menambahkan kebutuhan pencarian bahasa alami untuk pendatang yang tidak hafal wilayah (mis. *"rumah/tanah min. 300 m² dekat SMA 1 Solo"*), dan menyarankan penggunaan **data listing *dummy*** + arsitektur *multi-role* (`user`, `admin`, `agent`) agar TA selesai tepat waktu pada target **sidang Juni 2027** (`[01:16:13–01:18:51]`, `[01:22:28–01:23:02]`).
6. **Jalur administrasi proposal tetap terbuka dan tidak terburu-buru berubah membabi-buta.** Dicky diminta mencerna diskusi di rumah lalu mengirim **update proposal sore ini** (`[01:19:18–01:19:25]`). Unggah ke sistem **belum wajib bertanda tangan**, dan Pak Harry akan meminta komentar tambahan dari **Pak Afif `[perlu konfirmasi ejaan: Afif/Ofid?]`** lebih dulu (`[01:19:35–01:19:48]`).

---

## 2. Alur Pembahasan Kronologis (Walkthrough)

| Waktu | Topik Utama | Pembicara Utama | Poin Kunci |
| :--- | :--- | :--- | :--- |
| `00:00–05:32` | Pembukaan & studi kasus *Duren Rakyat* Mojosongo | Pak Harry, Dicky, Pak Aji | Tujuan TA vokasi berdampak langsung; produk hobi didatangi dari mana saja saat musim, tapi Mojosongo *price-sensitive* (*middle-low*) saat luar musim |
| `05:33–09:43` | Studi kasus *Kedai Mekar Jaya*, *Kopi Klotok* & persiapan demo | Pak Aji, Pak Harry, Dicky | Slamet Riyadi dekat perkantoran → *CAC* rendah; *legendary status* butuh waktu lama/lahan sendiri; *trade-off* sewa mahal vs *budget ads*; mulai buka peta Solo |
| `09:44–15:40` | 3 prinsip *coffee shop* & paparan cara kerja LokaPas | Pak Aji, Dicky | *Product, service, comfortability* (Sekutu, Koslan `[?]`); *added value* lokasi pinggiran; Dicky memaparkan estimasi penduduk/kos, POI, dan kanibalisasi |
| `15:41–20:41` | Kritik variabel terlalu lebar & beda kopi vs makanan | Pak Harry, Pak Aji | Tidak ada patokan lintas sektor; rekomendasi fokus ke kopi; Mekar Jaya mengandalkan opsi ramah anak (mewarnai + *voucher* Rp100 ribu) & ibu-ibu penjemput sekolah |
| `20:42–29:25` | Anomali mahasiswa, *income*, BPS, Indomaret & BCA | Pak Aji, Pak Harry, Dicky | Mahasiswa ramai tapi daya beli rendah (*Duren Rakyat* UNS KO < 1 th); butuh *income*/pekerjaan/industri; beda karakter Mojosongo vs Banyuanyar vs Slamet Riyadi; analogi Alfamart–Indomaret & kantor BCA |
| `29:26–34:53` | Uji peta Jl. Wahidin, PB1 & realitas *"tempat memilih kita"* | Pak Aji, Pak Harry, Dicky | Jalan satu arah & visibilitas mobil; PB1 ditagih tepat 6 bulan; modal terbatas → tidak fleksibel *bidding* tempat; segmen dewasa lebih loyal daripada Gen Z |
| `34:54–40:00` | *Use case* HIPMI, *TripAdvisor* kopi & munculnya Opsi 2 (Hunian) | Pak Harry, Pak Aji, Dicky | Wacana direktori anggota HIPMI / *legend–emerging* dari Google Maps (Mas Respati pernah minta *draft*); tetap dahulukan syarat lulus; **Opsi 2 Hunian** dinilai lebih simpel |
| `40:01–49:59` | *Continuous use*, CCTV/plat nomor & wacana integrasi POS | Pak Aji, Pak Harry, Dicky | Agen properti = *continuous buy*; pengusaha punya data sendiri dalam 3 bln (plat nomor, CCTV: ibu-ibu pilates, keluarga Chinese, anak muda); PR retensi; ide tarik data kasir |
| `50:00–59:02` | *Location-first*, *grace period*, siklus *coffee shop* vs wedangan | Pak Aji, Pak Harry, Dicky | Cerita Mekar Jaya (*deal* 1 jam, *grace period* 2 bln, *pivot* pasta → mie ayam); Jl. Wahidin sudah DP tanpa konsep; *coffee shop* *peak trend → decline*, wedangan naik lagi; sewa dekat Mak Del Penumping Rp180 jt |
| `59:03–01:05:49` | *Solo Investment Forum*, audit pajak/PAD & posisi prototipe | Pak Aji, Pak Harry, Dicky | Pemetaan *Solo Wellness* hanya untuk presentasi (sekali pakai); Pak Aji pakai POS gratis (data 1 bln) karena takut audit PAD/pajak 10%; Pak Harry tegaskan TA cukup *prototype* dulu |
| `01:05:50–01:09:59` | Preferensi Opsi 2 (Hunian) & model *freemium blur* | Pak Harry, Pak Aji, Dicky | Pak Harry paling condong ke **hunian** (Solo / Solo Raya); Pak Aji usul model **bayar per akses + *blur***; faktor mikro: *toa* masjid/pengajian & bakar sampah/jerami sawah (kasus BPJS di selatan Gentan) |
| `01:10:00–01:19:56` | Benchmark `domain.com.au`, LLM hunian, *dummy listing* & administrasi | Pak Aji, Pak Harry, Dicky | Beda dengan `rumah123.com`; demo `domain.com.au` (*school catchment, median price, crime rates, household income*); **LLM → query peta**; *dummy listing* + *multi-role*; update proposal sore ini & review **Pak Afif `[?]`** |
| `01:20:00–01:25:30` | Monetisasi, target sidang Juni & ide *AI itinerary* | Pak Harry, Pak Aji, Dicky | Jangan berhenti jadi "monumen" (*kudu isa diduwiti*); Nini Towok; target sidang **Juni** (aturan *on-time* pemerintah); *mapping* butuh jawaban *"so what?"* → contoh: *itinerary* kuliner AI |
| `01:25:31–01:33:45` | *Off-topic* & refleksi vokasi vs akademis | Pak Harry, Pak Aji | Obrolan personal anak/Beasiswa Garuda (SAT 1.200, IELTS 5,5, UGM/ITB), perbandingan vokasi (prototipe/mitra) vs S1/PhD teori |
| `01:33:46–01:39:48` | *Soft skill* komunikasi & penutupan *Duren Rakyat* Mojosongo | Pak Aji, Pak Harry, Dicky | Pengusaha menyimpan data di kepala → developer wajib pandai menggali *requirement* (Dicky samakan dgn magang IT konsultan); *Duren Rakyat* Mojosongo tidak diperpanjang (sewa naik 120% ke "35") |
| `01:39:49–01:46:42` | *Off-topic* (organisasi HIPMI & sekolah anak) | Pak Harry, Pak Aji | Rapat darurat HIPMI/SK, sekolah anak (Kidsland, Lazuardi, SMP RUS), isu *bullying* AI — *tidak terkait LokaPas* |
| `01:46:43–01:47:59` | Penutupan & rencana pertemuan lanjutan | Pak Harry, Pak Aji, Dicky | Dicky akan mengabari kembali tahun depan (2027); domisili Dicky di Klaten → lokasi bertemu berikutnya fleksibel (sekitar kampus/tengah-tengah) |

### Detail Poin Penting per Tema Substantif

#### A. Prinsip Bisnis Lokasi & Perbedaan Sektor (`00:00–20:41`, `50:00–59:02`)
- **Produk hobi/destinasi (*Duren Rakyat*, Mojosongo):** Saat musim, penggemar rela menempuh jarak dari Gentan `[?]` / Solo Raya. Namun di luar musim, demografi Mojosongo dinilai *middle-low* dan sangat *price-sensitive*, sehingga menu pendamping (es teler Rp18.000–Rp22.000) tidak laku. Bahkan di akhir rekaman (`[01:37:07–01:38:49]`), Pak Aji mengungkap kontrak 4 tahunnya (berakhir Oktober 2027) **tidak dilanjutkan** karena pemilik menaikkan sewa **120%** (meminta "35") tanpa klausul batas kenaikan sewa; *branding* Duren Rakyat dilepas.
- **Produk harian / *foot traffic* (*Kedai Mekar Jaya*, Slamet Riyadi sebelah Danar Hadi):** Berada di dekat perkantoran besar (BTN, OJK, BNI) sehingga *acquisition cost* mendekati nol karena pegawai datang jalan kaki saat makan siang. Namun Pak Harry mencatat kelemahan jalan satu arah bagi pengendara mobil non-pekerja sekitar (mudah kelewat dan kurang terlihat, `[30:17–31:04]`).
- **Tiga prinsip *survive* *coffee shop* (Pak Aji):** *Product* (konsistensi biji kopi — contoh *Sekutu* membeli 10 ton *beans* sekaligus), *service* (cerminan *owner*), dan *comfortability* (nyaman untuk berlama-lama/WFC). Jika hanya memegang 1–2 dari 3 aspek, berisiko tidak bertahan.
- **Siklus *coffee shop* vs wedangan:** Pak Aji menilai *coffee shop* di Solo sudah memasuki *peak trend → decline*, sementara **wedangan** kembali naik secara siklus (menyebut Bu Siti, Lek Man, Baturan, serta tutupnya Cangkir Blirik karena penurunan kualitas menurut Pak Harry).
- **Realitas *grace period* & *pivot* cepat:** Saat menyewa lokasi Mekar Jaya, Pak Aji *deal* dalam 1 jam (lihat 15.30, salaman 16.30) tanpa konsep matang. *Grace period* 2 bulan (bayar Januari, kontrak jalan Maret) dipakai mencari ide: rencana awal pasta → *pivot* menjadi bakmi/mie ayam modern. Bahkan properti baru di **Jl. Wahidin** sudah di-DP namun belum ditentukan konsep usahanya (`[53:56–54:04]`).

#### B. Kritik terhadap Variabel & Data LokaPas (`20:42–34:53`, `40:26–49:59`)
- **Mahasiswa = "konsumen anomali":** *Crowd* kampus besar, tapi daya beli rendah. Contoh: *Duren Rakyat* di UNS *KO* < 1 tahun; rekan Pak Aji (*Desa/Sambelan Salira*) di UMS juga mengalami hal sama; McD kampus pun menghadapi pola pembelian rendah.
- **Rentang umur ≠ daya beli:** Dicky menanyakan apakah *income* bisa digeneralisasi dari rentang umur — Pak Aji menjawab tegas: **"Nggak bisa"** (`[22:51–22:56]`).
- **Kontras hiper-lokal Solo (hanya berjarak beberapa km):**
  - *Mojosongo:* dominan pensiunan + pabrik daya beli rendah → cocok jajanan.
  - *Banyuanyar:* pekerja sibuk → cocok sayuran matang.
  - *Slamet Riyadi:* jarang rumah penduduk, dominan kantor pusat perbankan (Tower Mandiri, BTN) → daya beli pekerja tinggi.
- **Heuristik pengusaha & ritel modern:**
  - *Alfamart vs Indomaret:* menghitung jumlah KK dalam radius 5 km + demografi untuk menentukan tipe gerai (standar vs Fresh vs besar); kompetitor menempel karena menganggap riset pemain pertama sudah memvalidasi titik.
  - *Kantor cabang BCA:* dipakai pengusaha sebagai sinyal *hotspot* pergerakan uang/pelaku usaha.
- **Cara pengusaha mengumpulkan data sendiri:**
  - Restoran rekan Pak Aji (`[Kapok/Kampung? Seafood]`) mencatat plat nomor pelanggan selama 1 bulan → banyak pelintas luar kota/tol → prioritas perbaikan **toilet & mushola** (`[41:05–42:39]`).
  - Pak Aji memantau **CCTV** harian untuk melihat etnis, rombongan, dan kebiasaan (ibu-ibu pilates jam 09.00 min. 2 meja/3 orang, diberi *exemption* membawa *tumbler*; keluarga Chinese sangat *concern* kebersihan & menolak lesehan; anak muda datang berdua) (`[43:58–45:28]`).
- **Hambatan adopsi POS berbayar / *subscription*:** Pak Aji sengaja memakai POS gratis (riwayat data hanya 1 bulan) agar tidak semua data transaksi tersimpan permanen dan terbuka ketika diaudit PAD (pajak restoran 10%) (`[01:03:03–01:04:25]`).

#### C. Opsi Alternatif: Hunian/Properti, Benchmark `domain.com.au`, & HIPMI (`35:08–40:00`, `01:05:50–01:25:30`)
- **Benchmarking `domain.com.au` (Australia):**
  - *Gratis:* peta + POI, detail properti, ***school catchment*** (zonasi sekolah), *market insight* (harga median 3 *bedroom*, riwayat harga terjual terakhir).
  - *Berbayar:* ***crime rates*** dan ***household income***.
- **Faktor mikro hunian yang paling menentukan di Solo (Pak Aji):** profil KK/demografi tetangga, **listrik (sering mati lampu atau tidak)**, **aktivitas/pengeras suara (*toa*) masjid & pengajian**, serta **kebiasaan bakar sampah atau pembakaran jerami sawah** (kasus rekan pindahan dari Bengkulu di BPJS Solo yang hendak menjual rumahnya di selatan Gentan karena asap pembakaran sawah mengganggu anak kecilnya).
- **Wacana direktori kuliner / HIPMI:** Pak Aji mengungkap sebelum menjadi Wali Kota Solo, **Mas Respati** pernah memintanya mendata kuliner *legend* Solo lewat HIPMI (sempat jalan 3 bulan berupa *draft*, terhenti saat maju pilwalkot). Pak Harry melihat peluang penggunaan rutin oleh organisasi seperti HIPMI, atau pengelompokan *legend*/*emerging* dari ulasan Google Maps (ala TripAdvisor), namun keduanya menegaskan itu sebagai ***next step*** setelah syarat kelulusan TA terpenuhi.

---

## 3. Analisis Mendalam & Implikasi bagi LokaPas / Proposal TA

### A. Posisi Objektif: Fakta Rekaman vs. Sintesis
Berdasarkan seluruh rekaman `01:47:59`, diskusi ini **bukan sekadar validasi minor**, melainkan menghasilkan **uji realitas (*reality check*) fundamental** terhadap positioning LokaPas saat ini (`coffee shop` *site selection*).

| Aspek LokaPas Saat Ini | Temuan Ground-Truth di Rekaman | Tingkat Dampak |
| :--- | :--- | :--- |
| **Target *use case*: *coffee shop*** | Dinilai sudah *peak trend → decline* (`[55:00]`), sangat bergantung 3 faktor internal (*product, service, comfortability*), dan segmen Gen Z punya loyalitas/daya beli berbeda dari segmen dewasa (`[33:22–34:23]`). | **Tinggi (Strategis)** |
| **Alur pengguna: *concept-first → cari titik*** | Di lapangan sering terbalik (**lokasi dulu → tentukan bisnis**), terutama UMKM bermodal terbatas (`[32:18]`, `[50:55–51:16]`, `[58:20]`). | **Tinggi (Alur Produk)** |
| **Variabel *crowd* / kampus** | Kampus/mahasiswa dikritik sebagai **konsumen anomali** (*crowd* besar, daya beli rendah); rentang umur ditolak sebagai proksi *income* (`[21:03–22:56]`). | **Tinggi (Validitas Fitur)** |
| **Retensi (*continuous use*)** | Pemetaan lokasi F&B cenderung **sekali pakai**; pengusaha sudah punya data sendiri dalam 1–3 bulan & sensitif terhadap biaya/audit pajak (`[40:26]`, `[42:39]`, `[01:02:22–01:04:25]`). | **Tinggi (Nilai Bisnis)** |
| **Data regulasi / biaya sewa** | Kenaikan sewa (contoh: +120% tanpa klausul *cap* di Mojosongo; ruko Rp180 jt dekat Mak Del Penumping) & PB1 (ditagih mulai bulan ke-6) sangat menentukan keberlanjutan (`[31:31]`, `[58:55]`, `[01:37:13]`). | **Sedang (Pengayaan Domain)** |
| **Kesiapan *scope* kelulusan** | Kedua pembimbing/praktisi berulang kali memperingatkan agar **memperkecil *scope*** supaya lulus *on time* (target **Juni 2027**) (`[38:36]`, `[50:12]`, `[57:53]`, `[01:18:51]`, `[01:24:24]`). | **Kritis (Jadwal TA)** |

### B. Perbandingan 4 Opsi Arah TA yang Muncul di Rekaman

| Opsi | Inti Konsep | Penilaian Pak Harry | Penilaian Pak Aji | Risiko & Usaha (*Effort*) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Pertahankan LokaPas (*coffee shop* / risiko lokasi F&B)** | Skor lokasi + kanibalisasi + simulasi ekonomi untuk pembukaan *coffee shop* Solo (revisi narasi *reverse flow* / *risk mitigation*) | Tidak melarang (*"bukan berarti punyamu nggak bisa"*), tapi memperingatkan aspeknya terlalu banyak (`[01:18:43–01:18:51]`) | Menyarankan persempit hanya kopi jika tetap F&B, namun mengkritik tren jenuh & sifat *one-off* (`[16:45]`, `[55:00]`, `[01:02:22]`) | **Effort rendah–sedang** (prototipe & proposal `v3` sudah jalan), tapi **perlu pembelaan kuat saat Sempro** soal *continuous use*, anomali kampus, & *location-first* |
| **2. Pivot ke Hunian / Properti Pendatang** | Intelijen kawasan Solo/Solo Raya + opsional pencarian bahasa alami (**LLM → query peta**, mis. *"dekat SMA 1, min. 300 m²"*) + *dummy listing* *multi-role* | **Paling direkomendasikan** (*"paling well"*, bermanfaat bagi masyarakat umum, bisa ke dinas/agen) (`[01:06:31–01:06:46]`, `[01:16:13–01:18:27]`) | **Lebih simpel** variabelnya dibanding kopi; ***continuous buy*** untuk agen; sarankan *freemium blur* / *pay-per-access* (`[39:56]`, `[40:52]`, `[01:07:31]`) | **Effort tinggi jika ganti total** sebelum deadline unggah STARTIKA (30 Des 2026); perlu data listing *dummy* & desain ulang BAB I–III |
| **3. Direktori / *Mapping* F&B Terfokus (HIPMI / TripAdvisor Kopi) + *AI Itinerary*** | Pemetaan *coffee shop*/kuliner Solo berbasis ulasan Google Maps (*legend* vs *emerging*) atau anggota HIPMI; *so what* → *itinerary* kuliner AI | Menilai lebih berkelanjutan untuk organisasi (HIPMI) & ringan bila *mapping* + *itinerary* (`[35:08–35:50]`, `[01:24:33–01:25:30]`) | Menilai *next step* menjanjikan (pernah diminta Mas Respati), namun **dahulukan lulus** dulu (`[36:22–38:46]`) | **Effort sedang**; harus tetap jelas kontribusi teknisnya agar tidak dianggap *"mapping tok"* |
| **4. Pivot ke *Post-Opening* Analytics (Integrasi POS)** | Tarik data transaksi kasir harian untuk deteksi *peak hour* & saran *spreading crowd* | Terbuka asalkan bermanfaat ke mitra, namun tidak menampik variabel bisnis tetap kompleks (`[48:18–49:25]`) | Usulan praktis untuk retensi harian vendor, **tetapi** kontradiksi dengan pengakuan sendiri bahwa UMKM enggan POS berbayar karena takut audit PAD (`[46:37]`, `[01:03:03–01:04:15]`) | **Effort tinggi & butuh mitra POS nyata** (risiko penolakan mitra karena privasi data pajak) |

### C. Sintesis Rekomendasi Strategis *(Analisis — bukan fakta rekaman)*
1. **Keputusan Mendesak (sebelum unggah proposal 30 Desember 2026):** Mengingat batas unggah sangat dekat dan Pak Harry memberi pesan *"dicerna dulu di rumah... masih punya waktu"* serta akan meminta komentar **Pak Afif `[?]`**, **jangan langsung merombak total proposal menjadi hunian dalam hitungan jam** tanpa keputusan sadar dan restu tegas dari Pak Harry.
   - **Jalur A (Paling aman untuk tenggat 30 Des):** Pertahankan fondasi **LokaPas (`v3`)** yang sudah matang, **lakukan bedah mikro** yang jujur memasukkan temuan wawancara Pak Aji sebagai bukti primer (realitas *location-first*, *grace period*, anomali daya beli kampus, keterbatasan faktor non-data & sifat *screening* awal, serta perbandingan alternatif hunian di *future work* / saran pengembangan), **sambil** menyiapkan ringkasan 1 halaman opsi *pivot* ke **Hunian/Properti** untuk dikonsultasikan ke Pak Harry & Pak Afif `[?]`.
   - **Jalur B (Jika Pak Harry & Pak Afif `[?]` mengunci *pivot* ke Hunian saat review):** Manfaatkan fondasi teknis yang sudah ada (H3 hex grid, PostGIS/DuckDB, peta interaktif, data POI/akses jalan/WorldPop/VIIRS Solo) lalu **re-skin** *domain logic* ke rekomendasi kawasan hunian (`domain.com.au`-style) + *dummy listing* *multi-role* + *query* LLM sebelum masa pengembangan semester 6 dimulai. **Ini sangat menghemat tenaga** karena 60–70% infrastruktur spasial sudah selesai dibangun!
2. **Jika tetap di LokaPas (Opsi 1), ada 3 celah wajib ditutup di Proposal & Sempro:**
   - **Anomali kampus:** Jelaskan secara jujur bahwa variabel kampus/kos memang menarik *crowd* tinggi, namun *purchase power* mahasiswa rendah (kutip temuan lapangan *Duren Rakyat* UNS), sehingga skor kesesuaian tidak boleh diartikan sebagai jaminan omzet.
   - **Alur *location-first*:** Posisikan LokaPas tidak hanya untuk *"pilih titik dari nol"*, tetapi juga untuk **mengevaluasi titik properti yang sudah telanjur ditemukan / sedang di-DP** (persis kasus *Jl. Wahidin* dan *Mekar Jaya* Pak Aji!). Ini justru *use case* yang sangat relevan dan langsung membantah kritik *"tempat yang memilih kita"*.
   - **Model nilai & retensi (*one-off vs continuous*):** Akui secara lugas bahwa bagi pemilik tunggal UMKM, penggunaan LokaPas bersifat *pre-lease screening* (bukan dashboard harian), sehingga potensi *continuous use* berada pada **agen properti, pemilik ruko/investor, asosiasi (HIPMI), atau ekspansi *multi-outlet***.

---

## 4. Bank Kutipan Verbatim Penting (Bukti Primer Wawancara)

*(Siap dikutip secara anonim — mis. "Narasumber Praktisi Kuliner Surakarta (P1), 29 Desember 2026" — setelah konfirmasi izin narasumber.)*

| Timestamp | Pembicara | Kutipan Verbatim | Konteks / Kegunaan di Proposal & Sempro |
| :--- | :--- | :--- | :--- |
| `[01:40]` | Pak Aji | *"Lokasi dalam sebuah penentuan sebuah usaha itu pertama harus melihat jenis usaha apa yang kita jalankan."* | Bukti urgensi membatasi satu kategori usaha spesifik |
| `[04:45]` | Pak Aji | *"Karena Mojosongo ini, ini adalah daerah yang sangat price-sensitive. Masyarakatnya, nuwun sewu, dari segi demografi itu agak middle-low."* | Bukti pentingnya faktor daya beli / *income* per kawasan |
| `[07:07]` | Pak Aji | *"...kalau bisa mendekatkan diri dengan crowd, itu acquisition cost terhadap konsumennya itu bisa rendah."* | Justifikasi ekonomi kedekatan dengan *crowd* / perkantoran |
| `[08:36]` | Pak Aji | *"Budget marketing-nya dipilih: mau budget di pinggiran kota tapi budget marketing-nya berupa ads, atau sewa di tengah kota yang mahal tapi budget marketing-nya untuk ads dan lain sebagainya minimum."* | Bingkai *trade-off* biaya sewa vs akuisisi pelanggan |
| `[10:14]` | Pak Aji | *"Selama coffee shop pegang tiga aspek ini, dia survive. Dia nggak pegang tiga ini—hanya pegang dua, pegang satu—nggak survive."* | Justifikasi batasan masalah faktor internal (*product, service, comfortability*) |
| `[15:56]` | Pak Aji | *"Nggak ada patokannya, Mas."* | Alasan tidak menggeneralisasi satu skor untuk semua sektor F&B |
| `[21:19]` | Pak Aji | *"Universitas dan mahasiswa itu adalah konsumen anomali, kalau tak sebutnya. Karena apa? Crowd-nya besar, daya belinya rendah. Sangat rendah."* | Temuan lapangan kritis terhadap bias POI kampus |
| `[21:41]` | Pak Aji | *"Duren Rakyat-ku UNS, KO-ne mergo ngopo? Aku buka di UNS, Mas, KO, Mas! Nggak ada satu tahun aku KO."* | Bukti empiris kegagalan lokasi dekat kampus |
| `[22:56]` | Pak Aji | *"Nggak bisa. Nggak bisa, rentang umur nggak bisa."* | Penolakan atas asumsi rentang umur sebagai proksi *income* |
| `[32:18]` | Pak Aji | *"Jadi pada dasarnya orang punya usaha itu, kita bukan milih tempat, Mas. Tempat yang milih kita."* | Mengubah/melengkapi narasi menjadi *site evaluation* (evaluasi titik tersedia) |
| `[38:36]` | Pak Aji | *"Itu next step-nya, tapi sing penting sing nggo jenengan lulus sik kuwi opo kuwi syarate kuwi, sing penting kuwi sik to! Ngko tekan endi ora lulus-lulus ngko!"* | Batasan *scope* TA agar selesai tepat waktu |
| `[40:52]` | Pak Aji | *"Tapi kalau seperti ini, property agent, dia akan anu terus. Ada continuous buy terus."* | Justifikasi segmen pengguna berulang (agen properti) |
| `[42:54]` | Pak Aji | *"Nah, sekarang pertanyaannya jenengan adalah: bagaimana orang ini tetap menggunakan jasa saya setelah membeli data yang pertama ini?"* | Pertanyaan retensi kunci yang wajib dijawab di bab produk/evaluasi |
| `[55:00]` | Pak Aji | *"Nek kita bikin coffee shop meneh yo kuwi bunuh diri jenenge. Karena gini: coffee shop ini sudah memasuki peak trend. Udah mau decline ini."* | Catatan risiko pasar lokal *coffee shop* Solo (konteks 2026) |
| `[01:02:22]` | Pak Aji | *"Cuma itu hanya untuk kebutuhan presentasi, Mas. Dalam artian bukan sebagai kebutuhan untuk digunakan secara continuous."* | Kritik penggunaan *one-off* (termasuk kasus *Solo Investment Forum*) |
| `[01:03:43]` | Pak Aji | *"Cuma kalau dari sisi pengusaha, saya melihatnya kalau misalnya saya menggunakan yang berlangganan, engko suatu ketika aku diaudit... datane kebuka kabeh!"* | Alasan realistis UMKM menolak SaaS/POS berbayar (risiko audit PAD) |
| `[01:06:31]` | Pak Harry | *"Nek saya cenderung yang kedua tadi, Mas... Hunian. Wis kuwi paling well kuwi, Mas."* | Sinyal paling jelas preferensi dosen pembimbing |
| `[01:07:31]` | Pak Aji | *"Terus aku ngeklik misalnya di daerah Banyuanyar... Nah, itu hanya disajikan data yang minimal aja. 'Aman' gitu tok... Nah, tapi nanti di bawahnya itu mbok blur."* | Konsep monetisasi *freemium / pay-per-access* |
| `[01:08:41]` | Pak Aji | *"Nah sampai sedetail itu. Terus termasuk bakar-bakar—orang yang suka bakar sampah dan sebagainya."* | Contoh faktor kualitas lingkungan mikro untuk hunian |
| `[01:17:41]` | Pak Harry | *"Listing itu nanti mainnya dummy dulu... nggak apa-apa dummy. Nah, nanti bayangan ke depannya adalah kamu bisa merangkul agen properti untuk mengisi datamu."* | Arahan teknis praktis agar TA *feasible* |
| `[01:35:05]` | Pak Aji | *"Karena kita sudah tidak pegang data. Datanya wis ning jero otak iki."* | Karakteristik *requirement elicitation* dengan praktisi UMKM |
| `[01:37:13]` | Pak Aji | *"Yang di Mojosongo tak tutup karena kontraknya naik. Naiknya 120%."* | Bukti empiris risiko sewa tanpa klausul *cap* kenaikan kontrak |

---

## 5. Keputusan & Tindak Lanjut (Action Items)

| No | Action Item | PIC / Owner | Target / Prioritas | Timestamp & Catatan |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Cerna hasil diskusi dan tentukan keputusan tegas: **tetap di LokaPas (dengan *scope* diperkecil + framing *site evaluation* & catatan *continuous use*)** ATAU **geser ke Opsi 2 (Rekomendasi Hunian/Properti Pendatang)**. | Dicky | **Hari ini (29 Des 2026)** | `[01:19:18]`, `[01:24:12]` |
| 2 | Kirim **update proposal** kepada Pak Harry (sore hari ini) sesuai arah yang dipilih. | Dicky | **29 Des 2026 sore** | `[01:19:25]` |
| 3 | Teruskan draft proposal untuk mendapatkan komentar tambahan dari **Pak Afif `[?]`** sebelum finalisasi ACC / unggah sistem (unggah awal sistem belum wajib bertanda tangan). | Pak Harry | **Segera setelah draft diterima (pra-30 Des 2026)** | `[01:19:35–01:19:48]` |
| 4 | Unggah proposal Sempro ke sistem memanfaatkan jeda libur awal tahun; jaga *scope* agar **ujian sidang Juni 2027** tercapai (*on time*). | Dicky | **Pra-Sempro / Juni 2027** | `[01:22:08–01:23:02]` |
| 5 | Pelajari benchmark **`domain.com.au`** (fitur *school catchment*, *market insight*, pembedaan gratis vs berbayar) dan bandingkan dengan **`rumah123.com`**. | Dicky | Jangka pendek (jika eksplorasi Opsi 2) | `[01:11:20]`, `[01:14:22–01:16:12]` |
| 6 | Jika memilih Opsi 2 (Hunian), rancang alur **LLM → query peta** (mis. *"dekat SMA 1, min. 300 m²"*), **data listing *dummy***, arsitektur ***multi-role*** (`user`, `admin`, `agent`), dan catat fitur mikro lanjutan (*toa* masjid, bakar sampah/sawah, listrik) sebagai pengembangan. | Dicky | Tahap desain & implementasi | `[01:07:31–01:09:44]`, `[01:16:46–01:18:27]` |
| 7 | Jika ingin membuka peluang *next step* pasca-TA (non-prioritas kelulusan), pertimbangkan direktori *coffee shop*/kuliner Solo berbasis ulasan Google Maps (*legend* / *emerging*) untuk HIPMI / Mas Respati. | Dicky (via Pak Aji) | Pasca-TA / *next step* | `[36:22–38:46]` |
| 8 | Hubungi kembali Pak Harry & Pak Aji untuk penjadwalan pertemuan lanjutan (sekitar kampus atau titik tengah mengingat domisili Dicky di Klaten). | Dicky | Awal tahun **2027** | `[01:46:55–01:47:39]` |

---

## 6. Pertanyaan Terbuka / Hal yang Perlu Dikonfirmasi

1. **Keputusan akhir arah topik (Opsi 1 vs Opsi 2):** Belum dikunci secara eksplisit di rekaman; Pak Harry cenderung ke **Hunian (Opsi 2)**, tetapi memberi waktu Dicky mencerna dulu dan belum memaksa meninggalkan LokaPas jika *scope*-nya dirapikan.
2. **Ejaan nama dosen pemberi review tambahan (`[01:19:43]`):** Terdengar seperti **`Pak Afif`** atau **`Pak Ofid`** — perlu dikonfirmasi.
3. **Ejaan beberapa nama tempat/merek lokal di Solo:** `Koslan` `[10:25]`, `Sekutu` `[10:44]`, `Loske` `[12:18]`, `Bu Bejo` `[17:16]`, `Fatimah` `[19:53]`, `Teati` `[30:06]`, `Hidden Swargi` `[32:53]`, `Rumah Karya` / `Bumakarya` `[33:50]`, `Kapok/Kampung Seafood` `[41:01]`, `Mie Saira` / `Siwodari` `[53:38]`, `Perfetto` `[55:42]`, `Lodran` `[59:31]`, `Hen Siang` `[01:39:10]`, serta angka/satuan `"35"` untuk penawaran sewa Mojosongo (`[01:38:21]`, kemungkinan Rp35 juta/tahun — `[perlu konfirmasi]`).
4. **Kesesuaian jam pada rekaman:** Metadata nama file menunjukkan `20261229_110922.aac` (±11:09–12:57 WIB), namun pada `[01:19:12]` Pak Harry terdengar mengucapkan *"Udah mau jam sepuluh ya?"* (kemungkinan selisih ucap atau jam perangkat perekam).
5. **Kontrak angka/skala `"variabelé papat"` (`[39:56]`):** Tidak jelas apakah Pak Aji menyebut *"papat"* (empat) atau *"padat"* dalam konteks variabel *coffee shop*.
6. **Bagian *off-topic* yang tidak dimasukkan dalam analisis:** Rentang `01:25:45–01:30:00` (Beasiswa Garuda, SAT/IELTS) dan `01:40:00–01:46:42` (internal HIPMI, sekolah anak Kidsland/Lazuardi/SMP RUS, isu *bullying* AI) tetap tercatat di transkrip lengkap, tetapi sengaja dikecualikan dari analisis TA agar dokumen tetap fokus.

---

## 7. Indeks Media & Artefak Ekstraksi

- **Rekaman Sumber (Google Drive):** [20261229_110922.aac](https://drive.google.com/file/d/1BkbjmBlIEV-q_DdvPEgxXtrPnSh7dBpb/view?usp=drivesdk)
- **Audio Normalisasi (MP3):** [20261229_110922.mp3](file:///d:/semester%206/ta-ideas-plans/geopulse-solo/meeting_2026-12-29_diskusi_lokapas/audio/20261229_110922.mp3)
- **Audio 16 kHz Mono (WAV):** [20261229_110922_16k.wav](file:///d:/semester%206/ta-ideas-plans/geopulse-solo/meeting_2026-12-29_diskusi_lokapas/audio/20261229_110922_16k.wav)
- **Laporan Diagnostik Audio:** [audio_report.json](file:///d:/semester%206/ta-ideas-plans/geopulse-solo/meeting_2026-12-29_diskusi_lokapas/audio/audio_report.json)
- **Transkrip Lengkap (Timestamped, 22 Chunk):** [transcript_timestamped.md](file:///d:/semester%206/ta-ideas-plans/geopulse-solo/meeting_2026-12-29_diskusi_lokapas/transcript/transcript_timestamped.md)
