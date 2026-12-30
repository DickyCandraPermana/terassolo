<!--
SPESIFIKASI KOMPILASI DOCX (PANDUAN TA SV UNS & TEMPLATE RESMI)
- Ukuran Kertas : A4 (210 x 297 mm), HVS putih >= 80 gram
- Margin Halaman: Atas 4 cm, Kiri 4 cm, Bawah 3 cm, Kanan 3 cm (Panduan §12.1)
- Huruf Utama   : Times New Roman 12 pt, warna hitam, Justify, spasi 1,5, inden awal paragraf 1,25 cm
- Spasi Tunggal : Ringkasan Proposal, kutipan langsung panjang, Daftar Pustaka, caption, isi tabel
- Gaya Sitasi   : Harvard (author-date, alfabetis)
- Penomoran Hal.: Bagian awal Romawi kecil (i, ii, iii, ...); Bagian utama & akhir Arab (1, 2, 3, ...)
- Target Panjang: 15 sampai 25 halaman di luar Lampiran
- Ambang Turnitin: D3 <= 30%, satu sumber tunggal <= 5%
- Basis Dokumen : Template_Proposal_TA_SV_UNS.docx
- Pendekatan    : Anchor-first, LLM-to-Spatial Query, Intelijen Kawasan, & Multi-Role (Solo Raya)
-->

# HALAMAN SAMPUL

**RANCANG BANGUN TERASSOLO: SISTEM REKOMENDASI HUNIAN DAN INTELIJEN KAWASAN BERBASIS *NATURAL LANGUAGE QUERY*, DATA GEOSPASIAL, DAN ARSITEKTUR *MULTI-ROLE* DI WILAYAH SOLO RAYA**

**PROPOSAL TUGAS AKHIR**

*[Sisipkan Logo Universitas Sebelas Maret bawaan Template_Proposal_TA_SV_UNS.docx]*

Diajukan sebagai rencana pelaksanaan Tugas Akhir untuk memenuhi sebagian persyaratan memperoleh gelar Ahli Madya

Disusun oleh  
**Dicky Candra Permana**  
**V3424022**

**PROGRAM STUDI DIPLOMA TIGA TEKNIK INFORMATIKA**  
**SEKOLAH VOKASI**  
**UNIVERSITAS SEBELAS MARET**  
**SURAKARTA**  
**2026**

---

# HALAMAN PERSETUJUAN PROPOSAL

**RANCANG BANGUN TERASSOLO: SISTEM REKOMENDASI HUNIAN DAN INTELIJEN KAWASAN BERBASIS *NATURAL LANGUAGE QUERY*, DATA GEOSPASIAL, DAN ARSITEKTUR *MULTI-ROLE* DI WILAYAH SOLO RAYA**

Oleh  
**Dicky Candra Permana**  
**NIM V3424022**

Proposal Tugas Akhir ini telah disetujui untuk diseminarkan di hadapan Tim Penguji Proposal Tugas Akhir Program Studi Diploma Tiga Teknik Informatika Sekolah Vokasi Universitas Sebelas Maret.

Telah disetujui oleh:

Pembimbing,

*(Tanda tangan / Otorisasi Elektronik)*

**Eko Harry Pratisto, S.T., M.Info.Tech., Ph.D.**  
NIP. 1981112420130201  
Tanggal: Desember 2026

---

# RINGKASAN PROPOSAL

Pendatang baru yang pindah bekerja atau berkuliah di wilayah Solo Raya kerap kesulitan menentukan lokasi hunian sebelum menandatangani kontrak sewa atau membeli rumah. Ketiadaan gambaran wilayah membuat filter nama kecamatan pada portal properti umum kurang membantu. Selain itu, pencari hunian sering melewatkan risiko lokal seperti genangan sungai, perlintasan sebidang kereta api, dan jalan sempit. Tugas Akhir ini merancang dan membangun TerasSolo sebagai aplikasi web rekomendasi hunian dan intelijen kawasan berbasis peta di wilayah Solo Raya.

Pengembangan TerasSolo menerapkan metode *Agile* iteratif yang berorientasi pada pengguna. Sistem memadukan data geospasial *open source* ke dalam grid heksagonal untuk menghitung skor kecocokan hunian secara aditif berdasarkan titik tujuan pengguna serta mengelompokkan karakter kawasan dengan *K-Means*. Aplikasi ini juga dilengkapi *natural language query* berbasis *Large Language Model* (LLM) yang menerjemahkan kalimat kebutuhan ke *query* JSON terstruktur agar penyaringan tetap deterministik dan bebas halusinasi, disertai mekanisme *constraint relaxation* saat *exact match* kosong. Selain itu, dibangun sistem manajemen *listing* properti berarsitektur *multi-role* yang memisahkan pencari hunian, agen properti, dan administrator.

Luaran yang ditargetkan mencakup aplikasi web TerasSolo *multi-role*, basis data spasial dan model analitik kawasan Solo Raya, laporan hasil uji sistem, serta laporan Tugas Akhir dan panduan pengguna. Keberhasilan diukur dari kelulusan seluruh *functional testing* dan respons peta di bawah 100 ms. Selain itu, *parsing* *prompt* LLM ditargetkan mencapai akurasi minimal 85 persen tanpa halusinasi properti, dilengkapi validasi lapangan dan skor rata-rata SUS minimal 68.

**Kata kunci:** arsitektur *multi-role*; data geospasial *open source*; *Large Language Model*; *natural language query*; rekomendasi hunian

---

# DAFTAR ISI

*[Pada dokumen DOCX akhir, perbarui secara otomatis menggunakan Ctrl+A lalu F9 pada field Daftar Isi bawaan template.]*

- Halaman Sampul
- Halaman Persetujuan Proposal
- Ringkasan Proposal
- Daftar Isi
- Daftar Tabel
- Daftar Gambar
- BAB I PENDAHULUAN (1.1 sampai 1.7)
- BAB II TINJAUAN PUSTAKA (2.1 sampai 2.3)
- BAB III METODE PELAKSANAAN TUGAS AKHIR (3.1 sampai 3.7)
- Daftar Pustaka
- Lampiran

# DAFTAR TABEL

*[Perbarui otomatis pada dokumen DOCX akhir menggunakan Ctrl+A lalu F9.]*

- Tabel 2.1 Perbandingan Penelitian dan Platform Terdahulu dengan TerasSolo
- Tabel 3.1 Sumber Data Geospasial *Open Source*, Acuan Wilayah, dan Data Internal TerasSolo
- Tabel 3.2 Spesifikasi Perangkat dan *Tech Stack* Pengembangan TerasSolo
- Tabel 3.3 Matriks Pengujian dan Indikator Keberhasilan Akhir
- Tabel 3.4 Jadwal dan Rencana Kerja Pelaksanaan Tugas Akhir

# DAFTAR GAMBAR

*[Perbarui otomatis pada dokumen DOCX akhir menggunakan Ctrl+A lalu F9.]*

- Gambar 3.1 Diagram Alir Metode Pengembangan Sistem TerasSolo
- Gambar 3.2 Diagram Arsitektur dan Alur Data Sistem TerasSolo

---

# BAB I PENDAHULUAN

## 1.1 Latar Belakang

Mencari rumah, kontrakan, atau kos di kota yang belum dikenal sering menjadi hambatan besar bagi pendatang baru sebelum pindah bekerja maupun berkuliah. Dalam teori migrasi intra-kota, Brown and Moore (1970) menjelaskan bahwa seseorang membutuhkan peta mental wilayah (*awareness space*) sebelum dapat menyaring kandidat tempat tinggal secara rasional. Tanpa peta mental wilayah setempat, proses pencarian biasanya dimulai dari satu atau dua titik tujuan harian (*anchor point*) seperti kantor, kampus, rumah sakit, atau stasiun. Namun, sebagian besar portal iklan properti langsung meminta pengguna memilih nama kecamatan atau kelurahan. Pendekatan tersebut kurang membantu karena nama wilayah administratif belum memberi gambaran jarak tempuh nyata maupun kenyamanan lingkungannya.

Kendala tersebut terasa jelas pada struktur ruang wilayah Solo Raya yang terus meluas melampaui batas administratif Kota Surakarta. Data resmi mencatat luas Kota Surakarta hanya 46,51 km² dengan jumlah penduduk 529.966 jiwa atau kepadatan 11.343 jiwa/km² (Badan Pusat Statistik Kota Surakarta, 2026). Karena lahan hunian di dalam kota terbatas dan relatif mahal, kebutuhan tempat tinggal berkembang ke kawasan sekitar perbatasan Kota Surakarta seperti Colomadu, Solo Baru, Kartasura, dan Ngemplak. Studi Noviani et al. (2024) mengonfirmasi pesatnya pertumbuhan kawasan terbangun di area *peri-urban* sekitar Kota Surakarta dalam beberapa tahun terakhir. Akibatnya, pencari hunian yang hanya memfilter nama Kota Surakarta berisiko melewatkan pilihan hunian yang sebenarnya lebih tenang dan dekat dengan lokasi kerjanya.

Selain persoalan batas wilayah, calon penghuni juga kerap melewatkan risiko lingkungan lokal yang jarang tercantum pada iklan properti. Topografi Kota Surakarta yang berbentuk cekungan dan dilalui Sungai Bengawan Solo serta anak sungainya menimbulkan tingkat kerawanan banjir yang berbeda antarblok (Miladan et al., 2019). Pada saat survei daring, foto interior rumah juga belum menunjukkan lebar jalan masuk bagi mobil maupun potensi antrean harian pada perlintasan sebidang kereta api. Informasi warga lokal mengenai kondisi sekitar memang dapat dicari di media sosial, tetapi isinya sering tercecer, subjektif, dan sulit dibandingkan secara konsisten. 

Di ranah industri, portal properti internasional seperti Domain.com.au sudah memadukan peta dengan zonasi sekolah (*school catchment*) serta ringkasan harga median kawasan. Kendati demikian, layanan serupa untuk wilayah Solo Raya masih belum tersedia bagi masyarakat. Pencari hunian kerap memulai pencarian dari satu patokan tetap, misalnya mencari hunian dekat sekolah atau tempat kerja tertentu tanpa menghafal nama kelurahan di sekitarnya. Oleh karena itu, sistem perlu menerima *natural language query* sehari-hari dan tetap menyajikan profil lingkungan secara objektif. Ekosistem aplikasi juga perlu melibatkan peran agen properti untuk mengelola ketersediaan *listing* properti secara berkelanjutan.

Berdasarkan latar belakang tersebut, Tugas Akhir ini merancang dan membangun TerasSolo sebagai aplikasi web rekomendasi hunian dan intelijen kawasan untuk wilayah Solo Raya. Sistem ini memadukan data geospasial *open source* pada grid heksagonal untuk menyusun model perhitungan skor kecocokan hunian secara aditif berdasarkan titik tujuan pengguna serta mengelompokkan karakter kawasan dengan *K-Means*. Pencarian dipermudah melalui fitur *natural language query* memakai *Large Language Model* (LLM) bervalidasi skema JSON terstruktur dan mekanisme *constraint relaxation* agar hasil tetap deterministik tanpa risiko data fiktif. Selain itu, TerasSolo dilengkapi sistem manajemen *listing* properti berarsitektur *multi-role* yang memisahkan alur pencari hunian, agen properti, dan administrator.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang yang telah diuraikan, rumusan masalah pada Tugas Akhir ini adalah sebagai berikut.

1. Bagaimana memetakan kebutuhan pencarian hunian dan profil kelayakan kawasan di wilayah Solo Raya yang relevan bagi pendatang baru?
2. Bagaimana merancang dan membangun sistem pencarian hunian yang memudahkan pengguna menemukan lokasi sesuai kebutuhan sehari-hari, memahami kondisi lingkungan sekitar, sekaligus mengelola informasi ketersediaan properti bagi berbagai peran pengguna?
3. Bagaimana mengevaluasi kualitas sistem yang dibangun dari sisi keandalan fungsi, kecepatan akses, ketepatan rekomendasi pencarian, kecocokan dengan kondisi lapangan, serta tingkat *usability* oleh pengguna?

## 1.3 Tujuan

Tujuan pelaksanaan Tugas Akhir ini disusun selaras dengan rumusan masalah di atas agar dapat dijawab pada kesimpulan akhir, yaitu:

1. mengidentifikasi kebutuhan pencarian hunian pendatang baru di Solo Raya serta menyusun basis data spasial terpadu dengan titik *anchor* terkurasi;
2. merancang dan mengimplementasikan aplikasi web TerasSolo yang mengintegrasikan *natural language query* berbasis LLM bersama intelijen kawasan berbasis skor aditif dan *K-Means*; selain itu juga mencakup manajemen *listing* properti *multi-role*;
3. mengevaluasi hasil pengembangan TerasSolo melalui *functional testing* dan waktu respons aplikasi, pengujian akurasi *parsing* LLM dengan verifikasi lapangan, serta *usability testing* bersama pengguna.

## 1.4 Manfaat

Pelaksanaan Tugas Akhir ini diharapkan memberikan manfaat praktis bagi beberapa pihak berikut.

- **Pendatang baru dan pencari hunian:** Memperoleh panduan pemilihan lokasi tinggal secara cepat dan terukur tanpa harus melakukan riset wilayah secara manual satu per satu. Pengguna dapat mengetik kriteria secara alami, memeriksa risiko banjir maupun akses jalan, lalu membandingkan kandidat sebelum survei fisik.
- **Agen properti dan pengelola hunian:** Memperoleh sarana pengelolaan *listing* properti yang terstruktur lengkap dengan profil kawasan otomatis di sekitarnya, sehingga informasi hunian lebih transparan bagi calon penyewa maupun pembeli serta mempermudah pembaruan status ketersediaan.
- **Pengembangan bidang terapan dan akademik:** Memberikan contoh penerapan sistem pendukung keputusan spasial berbasis *Large Language Model* (LLM) yang deterministik pada studi kasus perkotaan Indonesia, khususnya bagi pendidikan vokasi Teknik Informatika.

## 1.5 Ruang Lingkup dan Batasan

Agar pengerjaan Tugas Akhir tetap terarah dan realistis dalam satu semester, ruang lingkup dan batasannya ditetapkan sebagai berikut.

1. **Wilayah dan kategori properti:** Cakupan wilayah meliputi aglomerasi Solo Raya yang mencakup Kota Surakarta bersama kabupaten di sekitarnya (Kabupaten Sukoharjo, Kabupaten Karanganyar, dan Kabupaten Boyolali). Jenis properti yang didukung mencakup rumah tapak dan kontrakan maupun tanah kavling dan kos. Data resmi tata ruang RDTR bersama halte BST dan acuan Nilai Sewa Reklame (NSR) hanya tersedia penuh di Kota Surakarta. Di kawasan kabupaten sekitar tersebut, sistem memakai proksi data lingkungan yang tersedia merata.
2. **Data *listing* dan batas layanan *multi-role*:** Sistem manajemen *listing* dibangun penuh dengan arsitektur *multi-role* yang memisahkan peran `user`, `agent`, dan `admin`, sedangkan data properti yang digunakan pada tahap Tugas Akhir berupa 100 hingga 150 data *listing* simulasi (*dummy*) terkurasi tanpa melakukan *scraping* portal pihak ketiga. Interaksi dibatasi hingga kontak langsung menuju profil agen tanpa transaksi jual-beli, perjanjian sewa, maupun *payment gateway*.
3. **Batasan *natural language query* (LLM):** Model LLM hanya berperan menerjemahkan kalimat kebutuhan menjadi parameter pencarian terstruktur dalam format JSON tervalidasi. Model ini tidak pernah menghasilkan daftar properti maupun koordinat secara bebas, karena seluruh penyaringan tetap dieksekusi secara deterministik pada basis data untuk mencegah halusinasi data.
4. **Fitur di luar cakupan pengembangan:** Skema monetisasi *freemium* atau *pay-per-access* dan pelaporan kondisi lingkungan mikro oleh komunitas berada di luar cakupan Tugas Akhir ini. Contoh kondisi mikro tersebut meliputi frekuensi pemadaman listrik maupun kebisingan pengeras suara tempat ibadah serta pembakaran sampah lokal yang dicatat sebagai pengembangan lanjutan.

## 1.6 Luaran Tugas Akhir

Luaran utama yang dihasilkan pada pelaksanaan Tugas Akhir ini adalah sebagai berikut.

1. **Aplikasi Web TerasSolo (*Multi-Role*):** Aplikasi berbasis web yang dapat diakses melalui *browser* oleh pencari hunian maupun agen properti dan administrator. Aplikasi ini memadukan *natural language query* dengan peta intelijen kawasan dan manajemen *listing* properti.
2. **Basis Data Spasial dan Model Analitik Kawasan Solo Raya:** Basis data geospasial bergrid heksagonal beserta daftar titik *anchor*, model penilaian kecocokan hunian aditif, serta model klasterisasi *K-Means* karakter kawasan yang terintegrasi dengan data *listing* properti lintas Solo Raya.
3. **Laporan Hasil Uji Sistem dan Akurasi LLM:** Dokumen evaluasi yang memuat hasil uji *black-box* dan *grey-box* serta pengukuran waktu respons aplikasi. Laporan ini juga merangkum akurasi penerjemahan *prompt* LLM dan hasil klasterisasi kawasan. Validasi lapangan dan *usability testing* ikut terdokumentasi di dalamnya.
4. **Laporan Tugas Akhir dan Panduan Pengguna:** Naskah laporan akhir sesuai pedoman Sekolah Vokasi UNS disertai panduan ringkas pengoperasian fitur untuk tiap peran pengguna.

## 1.7 Indikator Keberhasilan

Keberhasilan Tugas Akhir ini dinilai berdasarkan hasil pengujian pada tahap akhir pengembangan, yaitu:

1. **Hasil *functional* dan *integration testing*:** Seluruh skenario utama pada tiga peran pengguna lulus uji *black-box* tanpa *critical error*. Seluruh *automated test* *grey-box* juga harus lulus untuk menjamin integrasi modul dan isolasi hak akses antarperan.
2. **Hasil *performance testing*:** Waktu respons *loading* peta heksagonal dan *inspect* detail kawasan berada di bawah 100 ms pada *local environment*. Selain itu, respons *end-to-end* *natural language query* berada di bawah 3 detik, dengan *fallback parser* deterministik yang langsung aktif apabila API LLM tidak tersedia.
3. **Evaluasi *LLM Query Parsing* dan Validasi Lapangan:** Pengujian terhadap 30 hingga 50 *prompt* *natural language* menargetkan *intent and slot accuracy* minimal 85 persen dengan tingkat *hallucinated listing* sebesar 0 persen. Mekanisme *constraint relaxation* juga harus berjalan saat *exact match* kosong. Pengelompokan *K-Means* dievaluasi memakai skor *Silhouette* dan *Davies-Bouldin*. Verifikasi lapangan juga dilakukan pada 15 hingga 20 titik *anchor* beserta sampel profil kawasan di Solo Raya.
4. **Hasil *usability testing*:** Pengujian berbasis skenario *User Acceptance Testing* (UAT) bersama 10 hingga 20 responden yang menjalankan skenario pencari hunian dan simulasi peran agen mencapai skor rata-rata *System Usability Scale* (SUS) minimal 68.

---

# BAB II TINJAUAN PUSTAKA

## 2.1 Landasan Konseptual dan Acuan Profesional

### 2.1.1 Perilaku Pencarian Hunian Pendatang dan Aglomerasi Solo Raya

Teori perpindahan tempat tinggal di dalam kota dari Brown and Moore (1970) menyatakan bahwa pencari hunian membagi prosesnya ke dalam penentuan kebutuhan awal dan pencarian spasial berbasis *awareness space*. Pendatang baru yang belum memiliki peta mental suatu kota cenderung mengandalkan *anchor point* yang pasti dalam rutinitasnya, seperti kantor atau kampus, lalu mengevaluasi area sekitar dengan heuristik sederhana.

Dalam konteks wilayah Solo Raya, keterbatasan lahan Kota Surakarta (Badan Pusat Statistik Kota Surakarta, 2026) mendorong pertumbuhan kawasan hunian ke kawasan kabupaten di sekitar batas kota sebagaimana dianalisis Noviani et al. (2024). Pada saat yang sama, kajian kerentanan penggunaan lahan oleh Miladan et al. (2019) memperlihatkan bahwa kedekatan terhadap aliran Sungai Bengawan Solo dan anak sungainya memengaruhi tingkat risiko banjir di sejumlah kelurahan. Oleh sebab itu, sistem rekomendasi hunian di wilayah ini perlu menembus batas administratif kota sekaligus menyajikan konteks lingkungan dasar secara objektif.

### 2.1.2 Grid Heksagonal Uber H3 dan Fusi Data Geospasial

Analisis kawasan yang hanya memakai batas kelurahan atau kecamatan sering menimbulkan bias karena luas dan bentuk tiap wilayah tidak seragam. Sistem grid global berbentuk heksagonal mengurangi kendala tersebut karena jarak dari titik pusat suatu sel ke enam tetangganya selalu seragam (Tong et al., 2010). Sistem TerasSolo memakai Uber H3 Resolusi 9 yang memiliki luas sekitar 0,105 km² per sel sehingga cukup detail untuk membedakan karakter jalan utama dari lingkungan permukiman di sekitarnya. Seluruh informasi kependudukan, jaringan jalan, tapak bangunan, hingga *point of interest* (POI) dari berbagai sumber digabungkan setelah proses deduplikasi ke dalam unit sel yang sama.

### 2.1.3 Analisis Multi-Kriteria Spasial (GIS-MCDA) dan Penilaian Hunian Aditif

Pengambilan keputusan spasial berbasis multi-kriteria atau *GIS-based Multicriteria Decision Analysis* (GIS-MCDA) memadukan beberapa parameter geografis berbobot ke dalam satu skor komposit yang transparan (Malczewski, 2006). Pada domain pemilihan lokasi hunian di Indonesia, Vitianingsih et al. (2024) membuktikan manfaat integrasi metode pembobotan multi-kriteria ke dalam aplikasi WebGIS. Pendekatan itu membantu evaluasi kesesuaian lahan tempat tinggal secara terstruktur dengan mempertimbangkan faktor aksesibilitas dan fasilitas maupun kendala fisik. TerasSolo mengadaptasi prinsip tersebut memakai model skor aditif linear berbasis lima pilar evaluasi, yaitu akses ke titik tujuan, ketenangan lingkungan dan lebar jalan, kelengkapan fasilitas harian, keamanan banjir, serta keterjangkauan biaya kawasan, sehingga kontribusi setiap faktor terhadap skor akhir dapat ditampilkan langsung secara transparan.

### 2.1.4 Klasterisasi *K-Means* dan Evaluasi Karakter Kawasan

Selain skor kesesuaian yang bergantung pada titik tujuan pengguna, pendatang baru juga terbantu oleh label karakter lingkungan yang bersifat umum, seperti kawasan kampus atau permukiman pinggiran tenang. Pengelompokan tanpa label tersebut dapat dilakukan dengan algoritma *K-Means* yang meminimalkan jarak kuadrat setiap observasi terhadap pusat klaster terdekat (Lloyd, 1982). Kualitas pemisahan klaster dievaluasi memakai indeks *Silhouette* yang mengukur kekompakan internal dibanding jarak ke klaster terdekat (Rousseeuw, 1987). Selain itu, indeks *Davies-Bouldin* menilai rasio sebaran dalam klaster terhadap jarak antarpusat klaster (Davies and Bouldin, 1979).

### 2.1.5 Penerjemahan *Natural Language* ke *Query* Spasial Berbasis LLM

Pendatang yang tidak hafal wilayah biasanya menyampaikan kebutuhan tempat tinggal dalam kalimat bebas seperti *"cari rumah dekat SMA Negeri 1 Surakarta"*. Sejumlah kajian mutakhir mulai memanfaatkan LLM untuk menghubungkan *natural language* dengan basis data spasial. Jiang and Yang (2024) mengevaluasi kemampuan LLM dalam menerjemahkan *prompt* pengguna menjadi *query* SQL spasial dan menunjukkan pentingnya batasan skema agar hasil tetap valid. Mansourian and Oucheikh (2024) merancang kerangka ChatGeoAI untuk memudahkan masyarakat mengakses analisis geospasial lewat percakapan interaktif. Di sisi lain, Li et al. (2024) menyoroti bahwa keluaran LLM berformat terstruktur (*structured output* JSON) meningkatkan konsistensi sintaks serta mempermudah validasi sebelum dipakai sistem geospasial. Mengacu pada temuan tersebut, TerasSolo membatasi peran LLM sebagai penerjemah parameter terstruktur yang divalidasi oleh Pydantic, sementara eksekusi pencarian tetap dilakukan secara deterministik di basis data.

### 2.1.6 Pengembangan *Agile*, Arsitektur *Multi-Role*, dan Evaluasi Perangkat Lunak

Rekayasa perangkat lunak iteratif dengan metode *Agile* memungkinkan fitur dibangun bertahap sehingga perubahan kebutuhan pengguna dapat diakomodasi dengan cepat (Sommerville, 2016). Pada aplikasi yang melibatkan lebih dari satu kelompok pengguna, pemisahan hak akses berbasis peran (*multi-role*) menjaga keamanan pengelolaan data. Peran tersebut membedakan pencari hunian dari agen properti maupun administrator. Untuk verifikasi sistem, uji *black-box* memeriksa fungsi dari sisi pengguna, sedangkan uji *grey-box* memanfaatkan pemahaman skema basis data dan kontrak API guna memverifikasi integrasi antarmodul. Evaluasi *usability* diukur secara standar melalui instrumen SUS yang berisi sepuluh pernyataan berskala Likert 1 hingga 5 (Brooke, 1996), dengan skor minimal 68 sebagai ambang kategori *acceptable* (Bangor et al., 2008).

### 2.1.7 Acuan Regulasi Lokal, Pelindungan Data, dan Etika AI

Acuan kelas kawasan di Kota Surakarta merujuk pada Peraturan Wali Kota Surakarta Nomor 24 Tahun 2024 tentang Nilai Sewa Reklame (Pemerintah Kota Surakarta, 2024) dan *layer* pola ruang serta halte transportasi dari geoportal resmi pemerintah kota (Pemerintah Kota Surakarta, 2026). Pengelolaan akun pengguna *multi-role* serta larangan penyimpanan kontak pribadi pihak ketiga mengikuti Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi (Republik Indonesia, 2022). Sementara itu, pemanfaatan AI baik sebagai fitur penerjemah *query* maupun alat bantu penyusunan naskah mengacu pada Peraturan Rektor Universitas Sebelas Maret Nomor 21 Tahun 2026 (Universitas Sebelas Maret, 2026).

## 2.2 Penelitian, Karya, dan Praktik Terdahulu

Tinjauan terdahulu berikut merangkum penelitian akademik terkait analisis spasial dan LLM, serta pembandingan langsung terhadap layanan peta dan portal properti digital yang umum digunakan saat ini.

Pada ranah akademik, Vitianingsih et al. (2024) mengembangkan WebGIS berbasis *multi-criteria spatial analysis* untuk memetakan kesesuaian lahan hunian secara statis, tetapi belum mengakomodasi *natural language query* berbasis titik tujuan pengguna maupun manajemen *listing*. Penelitian Jiang and Yang (2024) serta Mansourian and Oucheikh (2024) telah membuktikan potensi LLM dalam menerjemahkan instruksi *natural language* menjadi operasi geospasial, namun keduanya masih berfokus pada analisis GIS umum tanpa UI perbandingan properti *multi-role*. Sementara itu, Li et al. (2024) menyediakan tolok ukur *structured output* geospasial untuk meningkatkan konsistensi JSON dari LLM, tetapi belum diterapkan pada skenario pencarian hunian dengan mekanisme *constraint relaxation* saat *exact match* kosong. Pada konteks lokal, Miladan et al. (2019) memetakan kerentanan banjir di Kota Surakarta dan Noviani et al. (2024) mengkaji ekspansi kawasan *peri-urban* Surakarta tanpa mengintegrasikan keduanya ke dalam aplikasi rekomendasi tempat tinggal interaktif.

Pada ranah praktik industri, hasil observasi langsung penulis pada Domain.com.au (diakses pada 29 Desember 2026) memperlihatkan kekuatan integrasi peta dengan zonasi sekolah (*school catchment*) serta ringkasan harga median kawasan. Namun, layanan tersebut dirancang khusus untuk pasar Australia dan tetap bertumpu pada pemilihan nama sub-wilayah. Selanjutnya, observasi langsung pada portal Rumah123 dan Lamudi (diakses pada 29 Desember 2026) menunjukkan kelengkapan katalog iklan properti beserta foto dan harga di Indonesia. Kendati demikian, kedua portal tersebut belum menyediakan skor kecocokan berbasis titik tujuan harian, indikator risiko banjir maupun perlintasan kereta api, atau *natural language query*. Adapun observasi pada Google Maps (diakses pada 29 Desember 2026) menunjukkan keunggulan data POI dan rute, tetapi belum menawarkan penilaian komposit hunian maupun pengelolaan *listing* agen. Perbandingan menyeluruh disajikan pada Tabel 2.1.

**Tabel 2.1** Perbandingan Penelitian dan Platform Terdahulu dengan TerasSolo

| Referensi / Platform | Fokus Utama | Kelebihan Utama | Keterbatasan |
| :--- | :--- | :--- | :--- |
| Vitianingsih et al. (2024) | WebGIS kesesuaian lahan hunian berbasis MCDA | Pemetaan multi-kriteria transparan dan terukur | Bersifat statis tanpa *natural language query* maupun manajemen *listing* |
| Jiang and Yang (2024); Mansourian and Oucheikh (2024) | Penerjemahan *natural language* ke SQL/analisis GIS via LLM | Memudahkan pengguna awam mengakses analisis spasial | Fokus pada analisis GIS umum tanpa alur komparasi hunian *multi-role* |
| Li et al. (2024) | Kerangka *structured output* geospasial berbasis LLM | Menekan kesalahan format pada keluaran JSON spasial | Belum mencakup *constraint relaxation* untuk pencarian hunian |
| Domain.com.au *(observasi penulis, diakses 29 Desember 2026)* | Portal properti peta dengan profil kawasan Australia | Menyajikan *school catchment* dan median harga kawasan | Khusus pasar Australia serta tidak mendukung *prompt* bebas pendatang |
| Rumah123 / Lamudi *(observasi penulis, diakses 29 Desember 2026)* | Portal iklan jual-beli dan sewa properti Indonesia | Katalog fisik properti lengkap beserta kontak agen | Bergantung filter kecamatan tanpa skor lingkungan atau risiko banjir |
| Google Maps *(observasi penulis, diakses 29 Desember 2026)* | Layanan peta umum, POI, dan navigasi rute | Basis lokasi luas dan akurat untuk cek jarak manual | Tidak memiliki skor komposit hunian maupun perbandingan *listing* |
| **TerasSolo (Rancangan TA)** | WebGIS rekomendasi hunian, *LLM query*, dan *multi-role* Solo Raya | Memadukan *anchor-first*, profil kawasan H3/*K-Means*, pencarian LLM deterministik, dan manajemen *listing* *multi-role* | Cakupan satu aglomerasi kota dengan data *listing* simulasi (*dummy*) tanpa pembayaran |

Tabel 2.1 menunjukkan celah praktis yang melatarbelakangi perancangan TerasSolo. Portal iklan properti belum menggabungkan skor kecocokan kawasan dengan pencarian berbasis titik tujuan harian, sedangkan studi LLM geospasial belum dikemas ke dalam aplikasi rekomendasi hunian *multi-role* yang siap digunakan pendatang baru di kota menengah Indonesia.

## 2.3 Sintesis Tinjauan dan Posisi Tugas Akhir

TerasSolo diposisikan sebagai aplikasi terapan jenjang Diploma Tiga yang memadukan orientasi *anchor-first*, pemetaan intelijen kawasan berbasis GIS-MCDA dan *K-Means*, serta *natural language query* berbasis LLM dalam satu arsitektur web *multi-role*. Sesuai karakter pendidikan vokasi, Tugas Akhir ini tidak mengklaim penemuan algoritma baru. Kontribusi utamanya terletak pada integrasi rekayasa perangkat lunak yang menghubungkan metode teruji dengan data spasial lokal Solo Raya, sekaligus menjamin akurasi hasil pencarian melalui validasi skema JSON deterministik.

---

# BAB III METODE PELAKSANAAN TUGAS AKHIR

## 3.1 Objek, Lokasi, dan Pengguna Sasaran

Tugas Akhir ini berbentuk pengembangan produk aplikasi web berbasis sistem informasi geografis dan *Natural Language Processing* (NLP) dengan studi kasus pencarian hunian di wilayah aglomerasi Solo Raya. Area analisis terdiri atas 2.262 sel H3 yang terbagi menjadi 469 sel di Kota Surakarta (luas 46,51 km²) dan 1.793 sel di kabupaten sekitar Kota Surakarta, yaitu Kabupaten Sukoharjo sebanyak 1.059 sel, Kabupaten Karanganyar sebanyak 506 sel, serta Kabupaten Boyolali sebanyak 228 sel. Data lingkungan mencakup sebaran fasilitas pendidikan, kesehatan, kuliner, ritel, ibadah, transportasi publik, serta kawasan kos dan jaringan sungai utama.

Pengguna sasaran sistem dikelompokkan ke dalam tiga peran pada arsitektur *multi-role*. Peran pertama adalah pencari hunian atau pendatang baru (`user`) yang membutuhkan saran kawasan dan *listing* sesuai titik tujuan harian. Peran kedua adalah agen properti (`agent`) yang bertugas mengelola ketersediaan *listing* properti dan memperbarui status terjual atau tersewa. Peran ketiga adalah administrator (`admin`) yang melakukan moderasi *listing* serta kurasi titik *anchor* penting agar pencarian lokasi tetap akurat.

## 3.2 Metode Pengembangan Sistem

Pengembangan TerasSolo menggunakan metode ***Agile* iteratif yang berorientasi pada pengguna** (Sommerville, 2016). Metode ini dipilih agar perubahan kebutuhan pencari hunian dan agen properti dapat diakomodasi secara bertahap. Alur kerja pengembangan ditunjukkan pada Gambar 3.1.

**Gambar 3.1** Diagram Alir Metode Pengembangan Sistem TerasSolo

Tahapan pelaksanaan pada Gambar 3.1 terbagi atas lima fase berurutan dengan *feedback* iteratif pada tahap pembangunan:

1. **Identifikasi Kebutuhan (*User Discovery*):** Melakukan observasi alur pencarian pada portal properti eksisting dan wawancara kebutuhan awal bersama perwakilan pendatang baru di Solo Raya, sementara kebutuhan pengelolaan *listing* peran agen dirumuskan dari observasi portal properti eksisting. Hasilnya disusun menjadi *backlog* fitur prioritas sesuai kebutuhan pola pencarian *anchor-first* dan *Area Insight*.
2. **Perancangan Sistem dan Kurasi Data:** Merancang arsitektur *multi-role* serta skema JSON untuk penerjemah LLM. Desain UI *Area Insight* disiapkan bersamaan dengan kurasi titik *anchor* guna meminimalkan *geocoding noise*.
3. **Pengembangan Iteratif (*Sprint* 1 sampai 3):** Iterasi pertama membangun basis data spasial Solo Raya beserta model skor kecocokan aditif dan klasterisasi *K-Means*. Iterasi kedua membangun layanan *LLM-to-Spatial Query* memakai Pydantic dengan *fallback parser* dan mekanisme *constraint relaxation*, dilengkapi autentikasi *multi-role*. Iterasi ketiga melengkapi UI *Area Insight* beserta manajemen *listing* properti dan halaman admin.
4. **Pengujian Sistem dan Validasi Lapangan:** Menjalankan uji *black-box* dan *grey-box* serta pengujian performa aplikasi. Tahap ini juga mengevaluasi *prompt* LLM, memverifikasi titik *anchor* di lapangan, dan menjalankan *usability testing* bersama responden.
5. **Evaluasi Akhir dan Pelaporan:** Merangkum seluruh temuan evaluasi dalam laporan hasil uji sistem dan panduan pengguna sebelum pemeriksaan Turnitin, deklarasi AI, dan Ujian Tugas Akhir.

## 3.3 Arsitektur Sistem serta Kebutuhan Data dan Perangkat

Arsitektur TerasSolo memisahkan data spasial analitik yang bersifat *read-only* pada DuckDB Spatial dari data transaksional *multi-role* pada PostgreSQL. Pemisahan tersebut menjaga waktu respons peta tetap ringan sekaligus menjamin konsistensi operasi CRUD *listing* properti. Rancangan empat *layer* arsitektur ditunjukkan pada Gambar 3.2.

**Gambar 3.2** Diagram Arsitektur dan Alur Data Sistem TerasSolo

Pada Gambar 3.2, *Layer* 4 mengolah sumber data geospasial dan data *listing* properti melalui *pipeline* ETL dengan deduplikasi POI. Hasil olahan itu lalu diagregasikan ke grid H3 dan dikelompokkan memakai *K-Means*. Pada *Layer* 3, data analitik spasial dimuat ke DuckDB Spatial. Sementara itu, data akun pengguna *multi-role* dan *listing* properti disimpan di PostgreSQL bersama titik *anchor* dan catatan *lead click*. Pada *Layer* 2, *back-end* FastAPI menjalankan layanan skor hunian dan *Area Insight*. Layanan *LLM Query Parser* berbasis validasi Pydantic juga dijalankan dengan *fallback parser* deterministik, dilengkapi autentikasi JWT untuk operasi CRUD *multi-role*. Seluruh layanan dipertukarkan melalui HTTPS berformat JSON menuju *Layer* 1. Di *Layer* tersebut, *browser* menampilkan UI pencari hunian maupun *dashboard* agen properti dan panel moderasi admin.

Rincian sumber data yang digunakan selama pengembangan disajikan pada Tabel 3.1.

**Tabel 3.1** Sumber Data Geospasial *Open Source*, Acuan Wilayah, dan Data Internal TerasSolo

| Sumber Data | Cakupan Data | Peran dalam Sistem |
| :--- | :--- | :--- |
| Overture Maps (`2026-11-18.0`) | 22.743 *places*, 65.666 segmen jalan, dan 406.764 bangunan | Basis jaringan jalan, tapak bangunan, dan sebaran POI Solo Raya |
| Foursquare OS (`2026-11-17`) | 13.128 titik POI aktif | Memperkaya sebaran sekolah, fasilitas kesehatan, ritel, dan kuliner |
| OpenStreetMap Overpass | 1.874 POI dan 2.441 titik sungai utama | Melengkapi POI lokal serta jarak sel terhadap sungai rawan luapan |
| Geoportal WFS Surakarta & BPBD | 8.938 poligon RDTR (5.016 permukiman), 675 halte BST, dan zona banjir | Identitas tata ruang resmi, akses angkutan umum, dan status banjir |
| Perwali Surakarta No. 24 Tahun 2024 | Daftar ruas jalan dan kelas Zona A hingga D | Acuan indikasi biaya kawasan berdasarkan Nilai Sewa Reklame (NSR) |
| WorldPop 2025 & VIIRS NTL 2025 | Demografi struktur usia dan *nighttime lights* | Profil penduduk sekitar serta indikator keramaian malam kawasan |
| *Anchor* & Data *Listing* | Titik sekolah/kampus/RS/stasiun dan sampel properti simulasi | Basis pencarian bebas *geocoding noise* dan pengujian *multi-role* |

Spesifikasi perangkat keras, *library*, dan *tech stack* yang digunakan dalam pembangunan aplikasi dirangkum pada Tabel 3.2.

**Tabel 3.2** Spesifikasi Perangkat dan *Tech Stack* Pengembangan TerasSolo

| *Layer* | *Tech Stack* | Fungsi dalam Aplikasi |
| :--- | :--- | :--- |
| Lingkungan Kerja & *Deployment* | Komputer lokal, Docker Compose, dan server VPS | Pengolahan data, pengujian lokal, dan *deployment* aplikasi web |
| *Back-end* & REST API | Python 3.12, FastAPI, dan Pydantic | Layanan spasial, validasi skema JSON LLM, autentikasi JWT, dan CRUD |
| Basis Data | DuckDB Spatial dan PostgreSQL 16 (Alembic) | Memisahkan penyimpanan analitik spasial *read-only* dari data *multi-role* |
| Layanan LLM | API LLM berdukungan *structured JSON output* | Menerjemahkan *prompt* *natural language* ke filter pencarian deterministik |
| *Front-end* & Peta Interaktif | React 19, TypeScript, Tailwind CSS, MapLibre GL, dan Deck.gl | Peta heksagonal, pin *listing*, panel *Area Insight*, dan *dashboard* peran |
| Pengujian & Otomasi | pytest, Vitest, dan GitHub Actions | *Automated testing* layanan *back-end*, komponen UI, dan alur integrasi |

## 3.4 Pengumpulan Data dan Pengolahan Analitik

### 3.4.1 Pengumpulan Data

Pengumpulan data dilakukan melalui tiga jalur:

1. **Observasi dan validasi kebutuhan awal:** Mengobservasi alur pencarian maupun pengelolaan *listing* pada portal properti eksisting, sekaligus melaksanakan wawancara semi-terstruktur bersama perwakilan pendatang baru di wilayah Solo Raya guna memetakan pola pencarian *anchor-first* serta kebutuhan profil kawasan.
2. **Ekstraksi data spasial *open source*:** Mengambil dan menggabungkan *places*, jalan, serta tapak bangunan dari Overture Maps Foundation (2026), Foursquare (2026), dan OpenStreetMap contributors (2026). Data demografi dan aktivitas malam diperoleh dari WorldPop (2025) serta VIIRS *Nighttime Lights* 2025 (Earth Observation Group, 2025). Sementara itu, *layer* tata ruang dan regulasi lokal bersumber dari Geoportal WFS pemerintah kota (Pemerintah Kota Surakarta, 2026) dan Perwali Nomor 24 Tahun 2024 (Pemerintah Kota Surakarta, 2024). Hasil deduplikasi menghasilkan 25.333 titik POI lintas delapan kelompok fasilitas.
3. **Kurasi *anchor*, penyusunan data *listing* simulasi, dan verifikasi lapangan:** Karena sebagian data POI mentah dapat mengalami *geocoding noise*, dilakukan kurasi tabel *anchor* terverifikasi yang mencakup sekolah negeri favorit dan kampus maupun rumah sakit rujukan serta stasiun dan simpul kota utama. Bersamaan dengan itu, disusun 100 hingga 150 data *listing* simulasi (*dummy*) realistis di empat wilayah Solo Raya untuk tipe rumah tapak dan kontrakan maupun tanah kavling dan kos. Tiap data dilengkapi luas bersama harga simulasi serta atribut dasar. Sebanyak 15 hingga 20 titik *anchor* dan sampel profil kawasan diverifikasi langsung ke lapangan untuk memastikan ketepatan koordinat dan akses jalannya.

### 3.4.2 Pengolahan Analitik dan Pencarian Berbasis LLM

Pada tahap pengolahan analitik, TerasSolo menghitung skor kecocokan hunian (rentang 0 hingga 100) secara aditif memakai lima pilar evaluasi. Pilar itu meliputi akses ke titik tujuan (*commute*), ketenangan serta lebar jalan (*tranquility*), kelengkapan fasilitas harian (*amenity*), keamanan banjir (*flood safety*), dan keterjangkauan biaya kawasan (*affordability*). Skor akhir dihitung dari nilai dasar 50 yang ditambahkan dengan kontribusi berbobot tiap pilar sesuai tiga profil pendatang (`keluarga_muda`, `pekerja_muda`, dan `perantau_awal`) sebagaimana dirumuskan pada Persamaan (3.1).

$$S = 50 + \sum_{k=1}^{5} w_k (s_k - 50) \qquad (3.1)$$

Pada Persamaan (3.1), $S$ adalah skor kecocokan hunian, $w_k$ adalah bobot pilar ke-$k$ sesuai profil pendatang dengan total bobot bernilai 1, dan $s_k$ adalah subskor pilar evaluasi ke-$k$ pada rentang 0 hingga 100. Selain perhitungan skor, sistem mendeteksi tujuh simpul rawan kemacetan dan perlintasan sebidang kereta api utama di Solo Raya (seperti Perlintasan KA Pasar Nongko, Simpang Tugu Kartasura, dan Flyover Palur) untuk memberi peringatan hambatan rute harian, serta menyajikan alternatif kawasan yang lebih nyaman dalam radius 1,5 km. Klasterisasi *K-Means* (`k = 5`) membagi wilayah menjadi lima karakter lingkungan, yaitu *Pusat Kota & Komersial*, *Koridor Kampus & Perantau*, *Permukiman Inti Kota*, *Suburban Nyaman & Lega*, dan *Pinggiran Tenang & Hemat*. Kualitas pemisahan lima klaster tersebut dievaluasi menggunakan indeks *Silhouette* dan *Davies-Bouldin*.

Untuk fitur *natural language query*, kalimat bebas pengguna dikirim ke *LLM Query Parser* dengan instruksi skema terstruktur. Keluaran JSON tersebut memuat tipe properti dan luas minimum beserta rentang anggaran. Nama *anchor*, preferensi radius, dan bobot profil ikut disertakan di dalamnya. Objek JSON itu divalidasi oleh Pydantic sebelum diterjemahkan menjadi *query* deterministik ke DuckDB dan PostgreSQL. Apabila API LLM mengalami gangguan atau *timeout*, sistem otomatis beralih ke *fallback parser* berbasis aturan kata kunci agar pencarian tetap berjalan. Ketika kombinasi filter *exact match* menghasilkan nol kandidat, modul *constraint relaxation* melonggarkan parameter secara bertahap (misalnya memperluas radius atau menurunkan batas luas minimum). Sistem lalu menampilkan alasan perubahan syarat tersebut secara transparan kepada pengguna.

## 3.5 Pengujian, Validasi, dan Indikator Keberhasilan

Evaluasi akhir TerasSolo mencakup lima fokus pengujian berikut:

1. **Pengujian *Black-Box*:** Memeriksa kesesuaian *input* dan *output* pada seluruh skenario *end user* untuk tiga peran (`user`, `agent`, dan `admin`). Skenario ini mencakup *natural language query* dan inspeksi *Area Insight* beserta komparasi kandidat. Operasi CRUD *listing* maupun moderasi admin ikut diperiksa.
2. **Pengujian *Grey-Box* dan Otomatis:** Memakai `pytest` dan `Vitest` untuk memverifikasi isolasi hak akses berbasis JWT antarperan dan konsistensi kontrak API JSON. Pengujian ini juga memastikan kebenaran penjumlahan skor aditif pada Persamaan (3.1) dan validasi skema Pydantic beserta *fallback parser* guna menjamin *zero hallucinated listing*.
3. **Pengujian Performa Aplikasi:** Mengukur waktu respons *loading* peta heksagonal dan *inspect* detail kawasan pada *local environment* serta durasi *end-to-end* *endpoint* *natural language query*.
4. **Evaluasi *LLM Query Parsing* dan Validasi Lapangan:** Menguji seluruh *prompt* uji *natural language* yang bervariasi (satu syarat, multi-syarat, hingga kasus hasil kosong untuk menguji *constraint relaxation*) guna mengukur *intent and slot accuracy*. Evaluasi *K-Means* dicatat melalui indeks *Silhouette* dan *Davies-Bouldin*, sedangkan ketepatan data spasial diperiksa melalui survei lapangan pada titik *anchor* dan sampel kawasan terpilih.
5. ***Usability Testing*:** Pada akhir pengembangan, responden menjalankan skenario UAT mulai dari *natural language query* hingga perbandingan kandidat, lalu mengisi kuesioner SUS secara anonim yang berisi sepuluh pernyataan berskala Likert 1 hingga 5. Skor SUS tiap responden dihitung memakai Persamaan (3.2) (Brooke, 1996).

$$\mathrm{SUS} = 2,5 \cdot \left[\sum_{m \in \mathrm{ganjil}}(r_m - 1) + \sum_{m \in \mathrm{genap}}(5 - r_m)\right] \qquad (3.2)$$

Pada Persamaan (3.2), $r_m$ adalah skor jawaban responden (1 sampai 5) pada butir pernyataan kuesioner SUS ke-$m$. Nilai rata-rata seluruh responden dibandingkan terhadap ambang batas 68 untuk kategori *acceptable* (Bangor et al., 2008). Ringkasan kriteria keberhasilan operasional disajikan pada Tabel 3.3.

**Tabel 3.3** Matriks Pengujian dan Indikator Keberhasilan Akhir

| Fokus Pengujian | Metrik Evaluasi | Target Keberhasilan | Instrumen dan Verifikasi |
| :--- | :--- | :--- | :--- |
| Pengujian *Black-Box* | Kesesuaian fungsi pada skenario tiga peran | 100 persen skenario utama lulus tanpa *critical error* | Lembar uji skenario *black-box* lintas peran |
| Pengujian *Grey-Box* & Otomatis | Isolasi JWT *multi-role*, konsistensi skor aditif, dan validasi Pydantic | Seluruh *automated test* lulus tanpa celah akses maupun *listing* fiktif | Skrip `pytest`, `Vitest`, dan log GitHub Actions CI |
| Pengujian Performa | Latensi peta, *inspect*, dan pencarian LLM | Peta & *inspect* < 100 ms lokal; LLM *end-to-end* < 3 detik | Skrip *benchmark* API lokal dan log waktu respons |
| Evaluasi LLM, *Clustering*, & Lapangan | *Intent/slot accuracy*, halusinasi, *Silhouette*/*Davies-Bouldin*, & audit lapangan | Akurasi *parsing* ≥ 85% (30 sampai 50 *prompt*), 0% halusinasi, audit terlaksana | Dataset *prompt* uji, skrip evaluasi klaster, dan lembar survei |
| *Usability Testing* | Skor rata-rata SUS | Skor rata-rata SUS ≥ 68 dari 10 hingga 20 responden | Skenario UAT, kuesioner 10 butir, dan Persamaan (3.2) |

## 3.6 Etika Penelitian, Pelindungan Data, dan Deklarasi AI

Seluruh sesi wawancara dan pengujian pengguna diawali dengan *informed consent* agar partisipasi responden bersifat sukarela. Identitas pribadi narasumber disamarkan, sedangkan seluruh data *listing* simulasi (*dummy*) dibuat tanpa mengambil nama, nomor telepon, maupun foto properti pribadi pihak ketiga sesuai prinsip Undang-Undang Nomor 27 Tahun 2022 (Republik Indonesia, 2022). Seluruh dataset spasial yang dipakai berasal dari sumber *open source* atau publikasi resmi pemerintah sesuai ketentuan lisensi masing-masing.

Dari aspek keselamatan kerja (K3L), verifikasi lapangan titik *anchor* dan kondisi jalan dilakukan di area publik pada siang hari dengan memperhatikan keselamatan lalu lintas. Hak kekayaan intelektual atas rancangan aplikasi dan *source code* maupun laporan Tugas Akhir ini berada pada penulis di bawah bimbingan Universitas Sebelas Maret, sambil menghormati lisensi *library* yang dipakai.

Sesuai Peraturan Rektor Universitas Sebelas Maret Nomor 21 Tahun 2026 tentang Penggunaan *Artificial Intelligence* dalam Tri Dharma Perguruan Tinggi, penggunaan AI dibedakan menjadi dua fungsi. Pertama, LLM menjadi komponen fungsional di dalam aplikasi TerasSolo yang dibatasi khusus untuk menerjemahkan teks kebutuhan ke parameter JSON terstruktur. Kedua, selama penyusunan naskah proposal, alat bantu AI dipakai secara terbatas untuk *proofreading* bahasa dan pemeriksaan konsistensi sitasi. Asistensi penulisan kode juga dilakukan dalam batas wajar. Seluruh data, metode, hasil uji, dan kesimpulan tetap diverifikasi langsung oleh penulis.

## 3.7 Jadwal dan Rencana Kerja

Pelaksanaan Tugas Akhir direncanakan selama enam bulan sejak Januari 2027 hingga Juni 2027 dengan target bimbingan rutin minimal 12 kali. Jadwal tersebut disusun mengikuti kalender akademik Sekolah Vokasi UNS serta fase metode *Agile* iteratif. Rincian pembagian jadwal disajikan pada Tabel 3.4.

**Tabel 3.4** Jadwal dan Rencana Kerja Pelaksanaan Tugas Akhir

| No | Tahap / Kegiatan | Jan | Feb | Mar | Apr | Mei | Jun |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | Finalisasi proposal revisi dan Seminar Proposal (Sempro) | [T] | | | | | |
| 2 | Perancangan skema *multi-role*, *prompt* LLM, dan kurasi *anchor* | | [T] | | | | |
| 3 | Pengembangan iteratif (*Sprint* 1: Data Solo Raya, Skoring, & *K-Means*) | | [S] | [S] | | | |
| 4 | Pengembangan iteratif (*Sprint* 2: *LLM Query* & *Multi-Role* API) | | | [S] | [S] | | |
| 5 | Pengembangan iteratif (*Sprint* 3: UI *Area Insight* & Manajemen *Listing*) | | | | [S] | | |
| 6 | Verifikasi lapangan *anchor* dan sampel kawasan Solo Raya | | | | [T] | [T] | |
| 7 | Uji sistem, evaluasi LLM, *usability testing*, dan Semhas | | | | | [T] | [T] |
| 8 | Turnitin, deklarasi AI, finalisasi laporan, dan Ujian TA | | | | | | [T] |
| 9 | Bimbingan rutin pembimbing (≥ 12 kali) | [B] | [B] | [B] | [B] | [B] | [B] |

Agar rencana kerja pada Tabel 3.4 berjalan sesuai jadwal, kebutuhan sumber daya dan langkah mitigasi risiko pelaksanaan ditetapkan sebagai berikut:

- **Kebutuhan Sumber Daya:** Perangkat pengembangan lokal, server VPS, akses API LLM, dataset geospasial Solo Raya, serta keterlibatan responden untuk sesi UAT.
- **Mitigasi Risiko Pelaksanaan:** Jika layanan WFS pemerintah kota mengalami gangguan saat pembaruan data, sistem mengambil salinan *cache* lokal yang sudah tersimpan. Apabila koneksi atau kuota API LLM bermasalah saat pengujian maupun demo ujian, *fallback parser* deterministik memastikan alur pencarian tetap berfungsi. Selain itu, skenario UAT dirancang ringkas sekitar 15 menit agar nyaman diselesaikan oleh tiap responden.

---

# DAFTAR PUSTAKA

Badan Pusat Statistik Kota Surakarta (2026) *Kota Surakarta Dalam Angka 2026* (Vol. 50, Katalog 1102001.3372, No. Publikasi 33720.26006, ISSN 0215-6164). Surakarta: BPS Kota Surakarta. Available at: https://surakartakota.bps.go.id/id/publication/2026/02/27/9ce1ff737508b0cc12ddb7b1/kota-surakarta-dalam-angka-2026.html (Accessed: 21 December 2026).

Bangor, A., Kortum, P.T. and Miller, J.T. (2008) ‘An empirical evaluation of the System Usability Scale’, *International Journal of Human-Computer Interaction*, 24(6), pp. 574–594. https://doi.org/10.1080/10447310802205776

Brooke, J. (1996) ‘SUS: A “quick and dirty” usability scale’, in Jordan, P.W., Thomas, B., Weerdmeester, B.A. and McClelland, I.L. (eds.) *Usability Evaluation in Industry*. London: Taylor & Francis, pp. 189–194.

Brown, L.A. and Moore, E.G. (1970) ‘The intra-urban migration process: A perspective’, *Geografiska Annaler: Series B, Human Geography*, 52(1), pp. 1–13. https://doi.org/10.1080/04353684.1970.11879340

Davies, D.L. and Bouldin, D.W. (1979) ‘A cluster separation measure’, *IEEE Transactions on Pattern Analysis and Machine Intelligence*, PAMI-1(2), pp. 224–227. https://doi.org/10.1109/TPAMI.1979.4766909

Earth Observation Group (2025) *Annual VIIRS Nighttime Lights (VNL) 2025 via CARTO Data Observatory* [Dataset]. Golden, CO: Payne Institute for Public Policy, Colorado School of Mines. Available at: https://eogdata.mines.edu/products/vnl/ (Accessed: 28 December 2026).

Foursquare (2026) *Foursquare Open Source Places* (Release 2026-11-17) [Dataset]. Hugging Face. Available at: https://huggingface.co/datasets/foursquare/fsq-os-places (Accessed: 20 December 2026).

Jiang, Y. and Yang, C. (2024) ‘Is ChatGPT a good geospatial data analyst? Exploring the integration of natural language into structured query language within a spatial database’, *ISPRS International Journal of Geo-Information*, 13(1), 26. https://doi.org/10.3390/ijgi13010026

Li, D., Zhao, Y., Wang, Z., Jung, C. and Zhang, Z. (2024) ‘Large language model-driven structured output: A comprehensive benchmark and spatial data generation framework’, *ISPRS International Journal of Geo-Information*, 13(11), 405. https://doi.org/10.3390/ijgi13110405

Lloyd, S.P. (1982) ‘Least squares quantization in PCM’, *IEEE Transactions on Information Theory*, 28(2), pp. 129–137. https://doi.org/10.1109/TIT.1982.1056489

Malczewski, J. (2006) ‘GIS-based multicriteria decision analysis: A survey of the literature’, *International Journal of Geographical Information Science*, 20(7), pp. 703–726. https://doi.org/10.1080/13658810600661508

Mansourian, A. and Oucheikh, R. (2024) ‘ChatGeoAI: Enabling geospatial analysis for public through natural language, with large language models’, *ISPRS International Journal of Geo-Information*, 13(10), 348. https://doi.org/10.3390/ijgi13100348

Miladan, N., Ariani, F., Pertiwi, S.N.I., Setiawan, R. and Handayani, K.N. (2019) ‘Land use vulnerability towards the flood risk in Surakarta City’, *MATEC Web of Conferences*, 280, 01011. https://doi.org/10.1051/matecconf/201928001011

Noviani, R., Marfuah, I.N. and Saputra, A.E. (2024) ‘Urbanization analysis of land surface temperature modeling in the peri-urban of Surakarta’, *Jurnal Geografi*, 16(2), pp. 273–289. https://doi.org/10.24114/jg.v16i2.53136

OpenStreetMap contributors (2026) *OpenStreetMap Data via Overpass API* [Dataset]. Available at: https://www.openstreetmap.org (Accessed: 20 December 2026).

Overture Maps Foundation (2026) *Overture Maps Open Geospatial Data: Places, Buildings, Transportation, and Divisions* (Release 2026-11-18.0) [Dataset]. Available at: https://overturemaps.org (Accessed: 28 December 2026).

Pemerintah Kota Surakarta (2024) *Peraturan Wali Kota Surakarta Nomor 24 Tahun 2024 tentang Ketentuan Umum dan Tata Cara Pemungutan Pajak Reklame dan Retribusi Pemanfaatan Aset untuk Pemasangan Reklame*. Surakarta: JDIH Kota Surakarta.

Pemerintah Kota Surakarta (2026) *Geoportal Web Feature Service (WFS) Kota Surakarta* [Dataset]. Surakarta: Pemerintah Kota Surakarta. Available at: https://geoportal.surakarta.go.id/geoserver/ows (Accessed: 28 December 2026).

Republik Indonesia (2022) *Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*. Jakarta: Sekretariat Negara Republik Indonesia.

Rousseeuw, P.J. (1987) ‘Silhouettes: A graphical aid to the interpretation and validation of cluster analysis’, *Journal of Computational and Applied Mathematics*, 20, pp. 53–65. https://doi.org/10.1016/0377-0427(87)90125-7

Sommerville, I. (2016) *Software Engineering*. 10th edn. Harlow: Pearson Education.

Tong, X., Ben, J. and Wang, Y. (2010) ‘A new effective hexagonal discrete global grid system: Hexagonal quad balanced structure’, *2010 18th International Conference on Geoinformatics*, pp. 1–6. https://doi.org/10.1109/geoinformatics.2010.5567908

Universitas Sebelas Maret (2026) *Peraturan Rektor Universitas Sebelas Maret Nomor 21 Tahun 2026 tentang Penggunaan Artificial Intelligence dalam Tri Dharma Perguruan Tinggi*. Surakarta: Universitas Sebelas Maret.

Vitianingsih, A.V., Ullum, C., Maukar, A.L., Yasin, V. and Wati, S.F.A. (2024) ‘Mapping residential land suitability using a WEB-GIS-based multi-criteria spatial analysis approach: Integration of AHP and WPM methods’, *Jurnal RESTI (Rekayasa Sistem dan Teknologi Informasi)*, 8(2), pp. 208–215. https://doi.org/10.29207/resti.v8i2.4520

WorldPop (2025) *WorldPop Global High Resolution Population Denominators Project (100m Age and Sex Structures, 2025)* [Dataset]. Available at: https://www.worldpop.org (Accessed: 20 December 2026).

---

# LAMPIRAN

- **Lampiran A (Instrumen Evaluasi *Prompt* LLM, Skenario UAT, Kuesioner SUS, dan Lembar Verifikasi Lapangan):** Memuat contoh skenario *prompt* *natural language* beserta target JSON keluarannya, skenario UAT lintas peran, sepuluh butir pernyataan SUS berbahasa Indonesia, dan lembar verifikasi *anchor* maupun kondisi kawasan Solo Raya.
- **Lampiran B (Skema Data *Listing* Simulasi dan Matriks Hak Akses *Multi-Role*):** Merangkum atribut simulasi properti (tipe, luas tanah/bangunan, harga, koordinat, status) serta matriks izin operasi untuk peran `user`, `agent`, dan `admin`.
- **Lampiran C (Rancangan Basis Data dan Daftar *Endpoint* REST API TerasSolo):** Menyajikan ringkasan tabel analitik DuckDB Spatial, skema transaksional PostgreSQL, serta daftar *endpoint* utama API *natural language query* dan manajemen *listing*.
- **Lampiran D (Bukti Persetujuan Pembimbing SINTAK):** Salinan dokumen elektronik persetujuan pembimbingan Tugas Akhir pada sistem SINTAK Sekolah Vokasi UNS (`BPP-FB683BC591A0`).
