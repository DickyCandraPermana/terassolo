# Naskah Presentasi Seminar Proposal Tugas Akhir & Panduan Tanya-Jawab

**Judul:** Rancang Bangun TerasSolo: Sistem Rekomendasi Hunian dan Intelijen Kawasan Berbasis *Natural Language Query*, Data Geospasial *Open Source*, dan Arsitektur *Multi-Role* di Wilayah Solo Raya  
**Penyaji:** Dicky Candra Permana (NIM V3424022)  
**Program Studi:** Diploma Tiga Teknik Informatika, Sekolah Vokasi UNS  
**Pembimbing:** Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D.  
**Estimasi Durasi Presentasi:** ± 10 menit (12 *slide*, tempo bicara santai 140 kata/menit)  
**File Slide Terkait:** `Presentasi_Sempro_TerasSolo_V3424022.pptx`

---

## Panduan Alokasi Waktu

| Slide | Topik | Target Waktu |
| :-: | :--- | :-: |
| 1 | Pembukaan dan Judul | 0:40 |
| 2 | Latar Belakang & Realitas Spasial Solo Raya | 1:00 |
| 3 | Celah Portal Properti vs Solusi TerasSolo | 0:55 |
| 4 | Rumusan Masalah, Tujuan, dan Ruang Lingkup | 0:55 |
| 5 | Tinjauan Pustaka dan Posisi Tugas Akhir | 0:50 |
| 6 | Cakupan Solo Raya & Fusi Data Geospasial *Open Source* | 0:55 |
| 7 | Metode Pengembangan *Agile* Iteratif | 0:45 |
| 8 | Arsitektur 4-*Layer* & *Tech Stack* | 0:55 |
| 9 | Mekanisme Inti: Skor Aditif, *K-Means*, *LLM Query*, & *Multi-Role* | 1:05 |
| 10 | Rancangan Evaluasi, Indikator Keberhasilan, & Luaran | 0:50 |
| 11 | Jadwal Kerja Jan–Jun 2027, Etik, & Deklarasi AI | 0:45 |
| 12 | Penutup | 0:25 |
| **Total** | **12 Slide** | **± 10:00** |

---

## Naskah Presentasi Per Slide

### Slide 1: Pembukaan dan Judul (~40 detik)

Assalamualaikum warahmatullahi wabarakatuh. Selamat pagi Bapak dan Ibu Tim Penguji Seminar Proposal, serta Bapak Eko Harry Pratisto selaku dosen pembimbing.

Perkenalkan, saya Dicky Candra Permana dengan NIM V3424022 dari Program Studi D3 Teknik Informatika Sekolah Vokasi UNS. Pada kesempatan ini saya memaparkan rencana Tugas Akhir berjudul **Rancang Bangun TerasSolo**. TerasSolo adalah sistem rekomendasi hunian dan intelijen kawasan untuk wilayah Solo Raya yang memadukan *natural language query* berbasis LLM, data geospasial *open source*, dan arsitektur *multi-role*.

### Slide 2: Latar Belakang & Realitas Spasial Solo Raya (~1 menit)

Ide ini berangkat dari masalah nyata pendatang baru yang pindah bekerja atau berkuliah ke wilayah Solo Raya tanpa peta mental wilayah. Dalam teori migrasi intra-kota Brown and Moore tahun 1970, pencari hunian bertumpu pada satu atau dua titik tujuan harian seperti kantor atau kampus sebelum menyaring kawasan di sekitarnya.

Sementara itu, data BPS Kota Surakarta 2026 menunjukkan luas administratif Kota Surakarta hanya 46,51 kilometer persegi dengan 529.966 jiwa dan kepadatan 11.343 jiwa per kilometer persegi. Keterbatasan lahan membuat kebutuhan hunian meluas ke koridor penyangga seperti Colomadu, Solo Baru, Kartasura, dan Ngemplak sebagaimana dicatat studi Noviani dan rekan tahun 2024.

Di lapangan, ada tiga titik buta yang sering terlewat pendatang baru. Pertama, risiko genangan banjir di cekungan Sungai Bengawan Solo dan anak sungainya. Kedua, antrean rutin di perlintasan sebidang kereta api. Ketiga, lebar jalan lingkungan yang belum terlihat dari foto iklan rumah. Di sisi lain, portal internasional seperti Domain.com.au sudah memadukan peta dengan zonasi sekolah dan ringkasan harga median kawasan, sedangkan layanan serupa di Solo Raya yang mendukung pencarian berbasis *anchor* belum tersedia.

### Slide 3: Celah Portal Properti vs Solusi TerasSolo (~55 detik)

Jika kita bandingkan layanan yang beredar, portal iklan properti di Indonesia seperti Rumah123 dan Lamudi unggul pada katalog fisik dan kontak agen. Namun, pengguna dipaksa langsung memilih nama kecamatan yang belum mereka kenal, tanpa skor kecocokan berbasis titik tujuan maupun peringatan risiko banjir.

Di luar negeri, portal seperti Domain.com.au sudah memadukan peta dengan zonasi sekolah dan ringkasan harga median kawasan. Kendati demikian, layanan tersebut khusus pasar Australia dan tetap bertumpu pada pengetahuan nama sub-wilayah.

TerasSolo mengisi celah itu untuk Solo Raya lewat tiga pilar. Pertama, *natural language query* *anchor-first* memakai LLM yang diterjemahkan ke JSON terstruktur. Kedua, intelijen kawasan H3 dan *K-Means* dengan penjelasan skor lima pilar yang jujur. Ketiga, pengelolaan *dummy listing* *multi-role* untuk pencari hunian, agen properti, dan administrator.

### Slide 4: Rumusan Masalah, Tujuan, dan Ruang Lingkup (~55 detik)

Ada tiga rumusan masalah yang selaras dengan tujuan Tugas Akhir. Pertama, bagaimana memetakan kebutuhan pencarian hunian pendatang di Solo Raya memakai data geospasial *open source* yang representatif. Kedua, bagaimana merancang dan membangun aplikasi web TerasSolo yang memadukan *natural language query* LLM, intelijen kawasan, dan pengelolaan *listing* *multi-role*. Ketiga, bagaimana mengevaluasi kualitas fungsional dan performa, akurasi *parsing* LLM beserta kecocokan lapangan, serta *usability* oleh pengguna.

Ruang lingkup kami batasi tegas agar selesai tepat waktu pada Juni 2027. Cakupannya meliputi aglomerasi Solo Raya dengan catatan bahwa data RDTR, halte BST, dan Perwali NSR tersedia penuh di Kota Surakarta sedangkan penyangga memakai proksi data terbuka merata. Tahap Tugas Akhir memakai 100 sampai 150 *dummy listing* tanpa *scraping* portal pihak ketiga dan tanpa *payment gateway*. Fitur *freemium* maupun pelaporan mikro komunitas seperti *toa* masjid dan bakar sampah dicatat sebagai pengembangan lanjutan.

### Slide 5: Tinjauan Pustaka dan Posisi Tugas Akhir (~50 detik)

Pada Bab II, rujukan akademik dipisahkan tegas dari observasi langsung pada platform komersial. Studi Vitianingsih dan rekan tahun 2024 menunjukkan efektivitas WebGIS multi-kriteria untuk kesesuaian lahan hunian, tetapi masih statis tanpa *natural language query*. Studi Jiang and Yang serta Mansourian and Oucheikh tahun 2024 membuktikan potensi LLM untuk menerjemahkan kalimat bebas ke operasi spasial, sedangkan Li dan rekan tahun 2024 menekankan pentingnya *structured JSON output* agar konsistensi skema terjaga.

Sesuai karakter pendidikan Diploma Tiga Vokasi, TerasSolo tidak mengklaim penemuan algoritma baru. Posisi kami adalah integrasi rekayasa perangkat lunak terapan yang menghubungkan metode teruji dengan konteks spasial Solo Raya dan jaminan pencarian deterministik tanpa halusinasi.

### Slide 6: Cakupan Solo Raya & Fusi Data Geospasial (~55 detik)

Purwarupa TerasSolo sudah mencakup 2.262 sel Uber H3 Resolusi 9 yang terdiri dari 469 sel Kota Surakarta dan 1.793 sel kawasan penyangga di Kabupaten Sukoharjo (1.059 sel), Karanganyar (506 sel), serta Boyolali (228 sel).

Tujuh kelompok sumber data digabungkan ke dalam grid tersebut. Overture Maps menyediakan 22.743 *places*, 65.666 segmen jalan, dan 406.764 bangunan. Foursquare OS menambah 13.128 POI, sedangkan OpenStreetMap Overpass menyumbang 1.874 POI dan 2.441 titik sungai utama. Hasil deduplikasi menghasilkan 25.333 titik POI lintas delapan kategori fasilitas. Data resmi Geoportal WFS Surakarta menyuplai RDTR dan 675 halte BST bersama acuan banjir BPBD serta Perwali Nomor 24 Tahun 2024. Demografi usia dan aktivitas malam dilengkapi WorldPop 2025 serta VIIRS 2025, ditambah kurasi *anchor landmarks* untuk membersihkan *geocoding noise* serta 100 sampai 150 *dummy listing* properti.

### Slide 7: Metode Pengembangan *Agile* Iteratif (~45 detik)

Pengembangan menerapkan metode *Agile* iteratif berorientasi pengguna dalam lima fase. Dimulai dari *user discovery* melalui observasi portal eksisting dan wawancara pendatang maupun agen properti, lalu perancangan skema *multi-role*, *prompt* LLM, dan kurasi *anchor*. Pembangunan dijalankan dalam tiga iterasi atau *Sprint*. Iterasi pertama memfinalisasi basis data Solo Raya dan *K-Means*. Iterasi kedua membangun *LLM-to-Spatial Query* dengan Pydantic, *fallback parser*, *constraint relaxation*, dan autentikasi tiga peran. Iterasi ketiga melengkapi UI *Area Insight*, *dummy listing*, dan halaman admin. Seluruhnya diakhiri pengujian terpadu, validasi lapangan, dan pelaporan akhir.

### Slide 8: Arsitektur 4-*Layer* & *Tech Stack* (~55 detik)

Gambar 3.2 menampilkan arsitektur empat *layer* TerasSolo. Di *Layer* 4, *pipeline* ETL Python memproses data spasial *open source*, kurasi *anchor*, dan klasterisasi *K-Means*. Pada *Layer* 3, kami menerapkan *dual-database*: DuckDB Spatial bersifat *read-only* menyimpan data grid H3 dan hasil analitik peta agar pembacaan tetap cepat, sedangkan PostgreSQL 16 dengan Alembic menyimpan data akun *multi-role*, *dummy listing*, *anchor* terkurasi, dan log *lead click*.

Di *Layer* 2, FastAPI menjalankan tiga layanan utama: layanan spasial, *LLM Query Parser* yang divalidasi Pydantic beserta *fallback parser*, dan layanan autentikasi JWT beserta CRUD *multi-role*. Di *Layer* 1, React 19, TypeScript, MapLibre GL, dan Deck.gl menyajikan UI *natural language query*, peta dan *Area Insight*, serta *dashboard* agen dan admin.

### Slide 9: Mekanisme Inti TerasSolo (~1 menit 5 detik)

Ada empat mekanisme inti yang saling terhubung. Pertama, skor kecocokan hunian aditif 0 sampai 100 berbasis lima pilar yaitu akses ke titik tujuan, ketenangan dan lebar jalan, fasilitas harian, keamanan banjir, serta keterjangkauan kawasan. Rumusnya transparan, yaitu 50 ditambah jumlah kontribusi berbobot untuk tiga profil pendatang dan maksimal empat titik tujuan, dilengkapi pencarian alternatif nyaman di bawah 1,5 kilometer.

Kedua, *K-Means* dengan `k = 5` mengelompokkan seluruh sel menjadi lima karakter lingkungan mulai dari Pusat Kota & Komersial sampai Pinggiran Tenang & Hemat. Pada purwarupa awal tercatat indeks *Silhouette* 0,1810 dan *Davies-Bouldin* 1,6762.

Ketiga, *natural language query* memakai LLM hanya untuk mengubah teks bebas menjadi parameter JSON tervalidasi Pydantic. Eksekusi pencarian tetap 100 persen deterministik di DuckDB dan PostgreSQL sehingga mustahil menghasilkan properti fiktif. Bila *exact match* nol, misalnya mencari tanah minimal 300 meter persegi dekat SMA 1, modul *constraint relaxation* otomatis melonggarkan filter secara bertahap dan menjelaskan alasannya.

Keempat, arsitektur *multi-role* memisahkan peran `user`, `agent`, dan `admin` menggunakan JWT agar isolasi data dan moderasi *listing* tetap terjaga.

### Slide 10: Rancangan Evaluasi, Indikator Keberhasilan, & Luaran (~50 detik)

Keberhasilan diukur lewat lima fokus pengujian. Uji *black-box* harus lulus 100 persen skenario pada tiga peran tanpa *critical error*. Uji *grey-box* memakai `pytest` dan `Vitest` untuk memeriksa isolasi JWT, skor aditif, validasi Pydantic, dan *zero hallucinated listing*. Performa lokal ditargetkan di bawah 100 milidetik untuk peta dan *inspect*, serta di bawah 3 detik untuk *endpoint* pencarian LLM.

Untuk evaluasi *natural language query*, kami menyiapkan 30 sampai 50 *prompt* uji dengan target *intent and slot accuracy* minimal 85 persen dan 0 persen halusinasi, dilengkapi verifikasi lapangan 15 sampai 20 titik *anchor* dan sampel kawasan. Terakhir, *usability testing* bersama 10 sampai 20 responden memakai Persamaan 3.1 menargetkan skor rata-rata SUS minimal 68. Empat luaran utamanya adalah aplikasi web TerasSolo *multi-role*, basis data spasial dan *dummy listing*, laporan hasil uji, serta naskah laporan dan panduan pengguna.

### Slide 11: Jadwal Kerja, Etik, & Deklarasi AI (~45 detik)

Pengerjaan dijadwalkan selama enam bulan dari Januari hingga Juni 2027 dengan bimbingan rutin minimal 12 kali. Januari difokuskan pada Seminar Proposal, Februari sampai April untuk perancangan serta tiga *Sprint* pengembangan, April hingga Mei untuk verifikasi lapangan dan uji sistem, lalu Juni untuk pengecekan Turnitin, finalisasi laporan, dan Ujian Tugas Akhir.

Dari aspek etik, survei lapangan dilakukan di area publik secara aman. Seluruh *dummy listing* dibuat tanpa mengambil data pribadi pihak ketiga sesuai Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi. Sesuai Peraturan Rektor UNS Nomor 21 Tahun 2026, kami membedakan tegas peran LLM sebagai fitur fungsional *query parser* di dalam aplikasi dari penggunaan AI secara terbatas untuk *proofreading* bahasa dan asistensi penulisan kode.

### Slide 12: Penutup (~25 detik)

Sebagai penutup, purwarupa awal TerasSolo sudah dapat diakses secara langsung di `terassolo.thearinazs.my.id`. Fokus Tugas Akhir selanjutnya adalah melengkapi *natural language query* deterministik, *dummy listing* *multi-role*, serta pengujian lapangan dan SUS. Demikian paparan yang dapat saya sampaikan, saya sangat mengharapkan masukan dan arahan dari Bapak dan Ibu Tim Penguji. Terima kasih, wassalamualaikum warahmatullahi wabarakatuh.

---

## Bank 10 Pertanyaan Kritis Penguji Sempro & Jawaban Taktis

### 1. Mengapa topik bergeser ke rekomendasi hunian Solo Raya dan bukan kelayakan lokasi kedai kopi?
**Jawaban:** Berdasarkan wawancara dan validasi awal pada 29 Desember 2026 bersama pembimbing dan praktisi kuliner di Surakarta, ruang lingkup usaha kedai kopi dinilai memiliki terlalu banyak variabel internal yang sulit diukur dari data spasial serta cenderung bersifat sekali pakai (*one-off*) bagi pelaku UMKM. Sebaliknya, kebutuhan rekomendasi hunian bagi pendatang memiliki variabel yang lebih fokus, menyentuh kebutuhan masyarakat luas, dan memiliki potensi penggunaan berkelanjutan (*continuous use*) bagi agen properti maupun dinas daerah.

### 2. Mengapa memakai 100–150 *dummy listing* dan bukan mengambil data asli lewat *scraping* Rumah123 atau Lamudi?
**Jawaban:** Pengambilan data massal melalui *scraping* berisiko melanggar ketentuan layanan portal dan berpotensi menyimpan nomor telepon atau data pribadi agen tanpa izin, sehingga bertentangan dengan prinsip UU Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi. Oleh karena itu, tahap Tugas Akhir memakai *dummy listing* terkurasi yang realistis sesuai kelas kawasan Solo Raya, sekaligus membangun arsitektur *multi-role* (`agent`) agar di tahap implementasi nyata mitra agen dapat menginput properti mereka sendiri secara sah.

### 3. Bagaimana menjamin LLM tidak berhalusinasi properti, harga, atau koordinat fiktif?
**Jawaban:** LLM di TerasSolo **tidak pernah** menulis daftar properti ataupun jawaban bebas langsung dari memorinya. Perannya dibatasi secara ketat sebagai penerjemah *prompt* menjadi objek JSON terstruktur (*structured output*) yang langsung divalidasi oleh skema Pydantic. Seluruh penyaringan jarak, luas, harga, dan skor kawasan dijalankan secara 100% deterministik pada basis data DuckDB dan PostgreSQL. Dengan desain ini, seluruh ID *listing* yang tampil dijamin ada di basis data (*0% hallucinated listing*).

### 4. Apa yang terjadi jika tidak ada properti yang memenuhi syarat ketat dari pengguna?
**Jawaban:** Sistem menjalankan modul ***constraint relaxation*** otomatis secara bertahap: misalnya memperluas batas luas minimum (75%, 50%, hingga tanpa batas minimum), memperluas radius pencarian dari titik *anchor*, atau menaikkan batas anggaran. Setiap pelonggaran ditampilkan secara transparan kepada pengguna dalam penjelasan alasan (*relaxation reason*), sehingga pengguna tidak pernah menghadapi halaman kosong tanpa opsi.

### 5. Mengapa cakupan diperluas ke Solo Raya (2.262 sel) padahal RDTR, BST, dan Perwali NSR hanya tersedia di Kota Surakarta (469 sel)?
**Jawaban:** Dalam realitas komuter Solo Raya, batas administratif Kota Surakarta yang sempit (46,51 km²) membuat banyak pekerja dan mahasiswa justru tinggal di Colomadu, Solo Baru, Kartasura, atau Ngemplak. Jika hanya membatasi di 469 sel kota, sistem akan menghilangkan pilihan hunian utama. Asimetri ketersediaan data kami tangani secara jujur di Subbab 1.5 dengan memakai proksi seragam (Overture, OSM, Foursquare, WorldPop, VIIRS) untuk seluruh sel Solo Raya dan menambahkan pengayaan resmi RDTR/BST/Perwali di dalam batas Kota Surakarta.

### 6. Mengapa memakai skor aditif Multi-Kriteria dan *K-Means*, bukan *supervised ML* prediksi harga rumah?
**Jawaban:** Data transaksi riil harga jual-beli rumah di Solo Raya tidak tersedia terbuka sebagai *ground truth* berlabel yang bersih. Selain itu, pendatang baru membutuhkan penjelasan alasan yang mudah dipahami (*"kenapa skor area ini tinggi?"*). Pendekatan GIS-MCDA aditif (`50 + Σkontribusi = skor`) membuat setiap kontribusi faktor transparan dan dapat diubah sesuai profil pendatang, sementara *K-Means* membantu memberi gambaran karakter umum kawasan tanpa label harga.

### 7. Data POI terbuka sering memiliki kesalahan lokasi (*geocoding noise*). Bagaimana mengatasinya?
**Jawaban:** Betul, saat inspeksi awal data mentah memang ditemukan beberapa POI luar kota yang salah koordinat. Mitigasi kami ada dua lapis: pertama, membangun tabel `anchor_landmarks` terkurasi khusus untuk simpul-simpul penting Solo Raya (SMA negeri, kampus, RS rujukan, stasiun, pusat kota) yang dapat dikelola *admin*; kedua, melaksanakan verifikasi lapangan langsung pada 15 hingga 20 titik *anchor* beserta sampel profil kawasan di empat wilayah Solo Raya.

### 8. Mengapa memakai *dual-database* (DuckDB Spatial dan PostgreSQL 16), tidak cukup satu basis data saja?
**Jawaban:** Memisahkan beban baca analitik kolom yang *read-only* (DuckDB Spatial untuk 2.262 sel H3 dan 25.333 POI) dari beban tulis transaksional (PostgreSQL 16 untuk akun *multi-role*, CRUD *dummy listing*, *anchor*, dan *lead click*) membuat kueri peta tetap sangat ringan di bawah 100 ms tanpa membebani server berkapasitas memori kecil (512 MB pada purwarupa aktif).

### 9. Mengapa fitur laporan lingkungan mikro (*toa* masjid, bakar sampah, mati lampu) dan *freemium* tidak dimasukkan ke Tugas Akhir ini?
**Jawaban:** Kedua ide tersebut sangat menarik dari hasil diskusi praktisi, tetapi jika dimasukkan sekarang akan memperluas cakupan ke moderasi komunitas dan *payment gateway* sehingga berisiko menghambat penyelesaian tepat waktu Juni 2027. Sesuai saran pembimbing untuk menjaga *scope* fokus, keduanya kami dokumentasikan secara eksplisit pada Subbab 1.5 sebagai pengembangan lanjutan pasca-TA.

### 10. Bagaimana kepatuhan TerasSolo terhadap Peraturan Rektor UNS Nomor 21 Tahun 2026 tentang penggunaan AI?
**Jawaban:** Kami membedakan secara tegas dua peran AI. Pertama, sebagai **komponen fungsional sistem** (LLM untuk *parsing* kalimat kebutuhan ke JSON terstruktur) yang dibatasi validasi Pydantic dan dilengkapi *fallback parser* deterministik. Kedua, sebagai **alat bantu penyusunan naskah terbatas** (*proofreading* bahasa, pemeriksaan konsistensi sitasi, dan asistensi penulisan kode). Seluruh data, arsitektur, evaluasi, dan kesimpulan diverifikasi serta dipertanggungjawabkan langsung oleh penulis.
