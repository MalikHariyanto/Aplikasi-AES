# SERAH TERIMA AI — AES Workspace (Aplikasi Streamlit)

**Pembaruan terakhir:** 11 Desember 2026
**Repository aplikasi:** [MalikHariyanto/Aplikasi-AES](https://github.com/MalikHariyanto/Aplikasi-AES)  
**Repository penelitian:** [MalikHariyanto/Automated_Essay_Scoring](https://github.com/MalikHariyanto/Automated_Essay_Scoring)  
**Serah terima penelitian:** [SERAH_TERIMA_AI.md](https://github.com/MalikHariyanto/Automated_Essay_Scoring/blob/codex/aes-learning/SERAH_TERIMA_AI.md)  
**Model Hub:** \`Mahasena/AES-LMF\` (repository privat Hugging Face)

Dokumen ini menjadi catatan operasional untuk aplikasi. Repository Automated_Essay_Scoring tetap menjadi sumber utama riwayat penelitian, eksperimen, audit data, hasil evaluasi, dan keputusan model.

## Satu siswa, sepuluh soal, pembanding guru–model · 11 Desember 2026

Permintaan pengguna mengganti alur upload: bank10soal dan kunci disediakan
aplikasi; cukup satuExcel siswa yang berisi10jawaban serta empat skor guru.
Input manual memilih nomor1–10, soal/kunci terisi otomatis; jawaban tetap diketik.
Layout dua panel, sidebar, warna, donut dan empat rubrik dipertahankan. File
ui_theme.css/dashboard.css/ui_results.py/model.py/inference.py tidak diubah.

Bank data/soal_kunci.json berisi hanya10soal/kunci dan Bank_IDchecksum, tanpa
jawaban/nilai/identitas siswa. Diambil persis dari pasangan soal/kunci siswa
demo pada laporan Kode2; sumber memiliki variasi penulisan soal, sehingga
Bank_ID mengikat template ke teks bank yang sama. Pengguna mengizinkan bank
disediakan di program. Satu siswa uji dengan10jawaban dipilih dan dianonimkan
menjadi SISWA_UJI_001; file demo asli hanya disimpan privat, tidak masukgit.

student_batch.py memvalidasi satuID,10nomorunik1–10,jawaban,skorinteger sesuai
rubrik0–4/0–2 (nol sah),Bank_ID,file20MB dan isiExcel50MB. Skor guru hanya
menjadi metadata pembanding; setiap predict menerima(soalnomoritu,kunci,jawaban).
Tidak memakai prediksi lamaExcel04, training/refit ulang, atau mengubah tokenisasi.
Model tetap checkpoint refitEMA S3LMF lewat loader lama. Kesamaan prediksi
checkpointprivat dengan notebook belum diuji pada tugas ini.

student_ui.py menampilkan satuuploaderXLSX,template,previewsoal/kunci,hasilsoal
terpilih dan tabelguru/model4rubrik+total10. Total siswa100 ditampilkan hanya
jika10inferensi sukses; partialfailure tidak menghasilkan total lengkap.
Pergantian berkas membatalkan hasil batch sebelumnya. Skor kontinu tetap
hanya pada rincian tertutup seperti sebelumnya. Excel menambah Guru dan Model
serta Total Siswa di samping Ringkasan/Rincian Skor. Riwayat sesi mencatat soal
sebagai unitjawaban, bukan10siswa. Demo dari testhistoris bukan evaluasiindependen.

Template dapat diunduh dari aplikasi. Converter tools/prepare_student_demo.py
membaca Excel04privat dan menulis bankpublik + demoanonimprivat. Jangan menambah
demo jawaban asli kegit tanpa izin publikasi data khusus. Source model dan
checkpoint tidak berubah; tidak ada klaimdeployment atau pemuatanmodelberhasil.

26tespytestlulus: validator, nol,nomoracak,cocokbank,duplikat/multisiswa,
formulaskor,partialfailure,spypredict membuktikan labeltidakdiberikan,perbandingan,
totaldanExcel;15tesUIlama tetaplulus. Browser desktop1440 danmobile390:
satuuploader,layouttanpaoverflow; screenshot hasil memakai fixtureteknis terpisah
di/tmp, bukanprediksi modelpenelitian. Smoke testbobotprivat tetap diperlukan.

---



## Pembaruan lintas-chat terbaru · 10 Desember 2026

Catatan ini menyatukan progres dari percakapan lanjutan aplikasi Streamlit (9–10 Desember) dan percakapan skripsi/presentasi ini (10 Desember). Bagian bertanggal sebelumnya tetap dipertahankan sebagai riwayat; bagian ini menjadi status terbaru.

### A. Keputusan revisi skripsi yang harus dipatuhi

- Pengguna memutuskan menghilangkan **perbandingan S3 Residual LMF dengan varian S3 Concat** dari naskah, mulai Bab III dan seterusnya.
- Cakupan revisi yang diminta pengguna: Bab III menghapus narasi eksperimen pembanding dan angka parameter varian S3 Concat yang ditampilkan untuk membandingkan; Bab IV menghapus Subbab 4.2.11 dan Tabel 4.22 beserta narasi/interpretasi yang menyatakan peningkatan terhadap Concat; Bab V menghapus klaim peningkatan S3 LMF dibanding S3 Concat. Perbarui daftar isi, daftar tabel, nomor subbab/tabel, dan rujukan silang setelah penghapusan.
- **Jangan menghapus concatenation sebagai operasi internal arsitektur S3** apabila masih merupakan bagian dari implementasi final (fitur digabung lalu residual LMF diterapkan). Yang dihapus adalah eksperimen/hasil perbandingan Concat-vs-LMF, bukan komponen model final.
- Pengguna sedang merevisi naskahnya sendiri. File hasil revisi AI bernama `Skripsi_Malik_Revisi_Tanpa_Perbandingan_Concat.docx` telah dipindahkan ke Trash Library dan salinan kerja lokal dihapus atas permintaan pengguna. **Jangan gunakan file tersebut sebagai naskah acuan atau lanjutkan edit dari sana.** Tunggu/ikuti file terbaru yang direvisi sendiri oleh pengguna. Naskah asli tidak diubah.
- Istilah metode yang digunakan dalam skripsi/kode adalah **LMF (Residual Low-Rank Multimodal Fusion)**. Jangan membuat skenario eksperimen keempat atau mengembalikan perbandingan Concat sebagai hasil utama.

### B. Presentasi sidang skripsi — Canva

- Draft presentasi diperluas dari 12 menjadi **26 slide** untuk memperbanyak pemaparan hasil penelitian dan mengurangi paragraf panjang.
- Canva design ID: `DAHdTUeyzu8`; transaction ID terakhir: `6249269300400759150`. Link yang digunakan dalam percakapan: https://www.canva.com/d/43yYR7fV4R6-meI
- Materi hasil yang telah ditambahkan mencakup komposisi dataset/partisi, distribusi skor acuan, validasi silang dan refit, pooled OOF, metrik per trait, hasil uji per trait, grafik QWK, ketepatan kategori dan empat trait sekaligus, confusion matrix, baseline/AC2, analisis per soal dan sekolah, serta kalibrasi keluaran/alpha.
- Draft **belum di-commit/final** dan masih perlu ditinjau pengguna. Terdapat halaman berjudul **“Residual LMF dibanding Varian Concat”** (page ID `PBvvcB3lxRHGrlRd`) di draft. Setelah keputusan revisi skripsi terbaru, halaman itu dan semua narasi Concat-vs-LMF harus dihapus atau diganti agar presentasi konsisten dengan naskah. Jangan commit deck sebelum pengguna meninjau dan menyetujuinya.
- Angka presentasi harus dicocokkan lagi dengan naskah final yang telah direvisi pengguna; jangan menjadikan DOCX revisi AI yang telah dihapus sebagai sumber.

### C. Status aplikasi Streamlit dari percakapan sebelumnya

- Repository aplikasi: [MalikHariyanto/Aplikasi-AES](https://github.com/MalikHariyanto/Aplikasi-AES), branch `main`; commit kode aplikasi terakhir sebelum pembaruan dokumen serah terima: `4800cc23e36f7046781f836b3350d5d5433c9a1a` (pembaruan konten Dashboard, sidebar dan halaman lain dipertahankan).
- Repository penelitian: [MalikHariyanto/Automated_Essay_Scoring](https://github.com/MalikHariyanto/Automated_Essay_Scoring), branch `codex/aes-learning`; commit penelitian terakhir sebelum pembaruan dokumen serah terima: `e1509b5b15dbc8892ad8c81e642096ab0069708d`.
- UI aplikasi memiliki Dashboard, Penilaian Esai, Riwayat Penilaian, dan Informasi Model; mendukung input manual, unggah PDF digital/DOCX/TXT, batch, empat skor rubrik, riwayat sesi, dan ekspor Excel. Skor: Isi 0–4; Organisasi, Kebahasaan, dan Mekanik masing-masing 0–2; total maksimum 10.
- Model sasaran inferensi adalah S3 Residual LMF Kode 2; aplikasi tidak melakukan training ulang. Model privat berada di Hugging Face `Mahasena/AES-LMF`. Secrets menggunakan `HF_REPO_ID` dan `HF_TOKEN`; token hanya disimpan pada Secrets dan tidak boleh ditulis ke source/dokumen/chat.
- Perubahan Dashboard terbaru tercatat 15 tes pytest lulus dengan satu warning reload NumPy pada harness AppTest; pemeriksaan browser headless dilakukan pada desktop dan layar 390×844. Bukti ini adalah QA UI, **bukan** bukti pemuatan bobot atau inferensi model.
- Masih belum terverifikasi: akses/pemuatan model privat di runtime, inferensi end-to-end, parity empat skor dengan notebook Kode 2, pengujian upload/batch/Excel menggunakan model aktual, benchmark cold start/RAM/latensi, persetujuan visual final pengguna, serta deployment aktif.
- Cara menjalankan lokal yang tercatat: `streamlit run app.py`. Jangan mengirim atau meminta token HF melalui chat.

### D. Langkah berikutnya

1. Lanjutkan aplikasi dari branch dan commit yang terverifikasi; baca `SERAH_TERIMA_AI.md` ini serta README sebelum mengubah source.
2. Jika melanjutkan naskah, minta/gunakan DOCX terbaru milik pengguna; jangan mengedit ulang file revisi AI yang sudah dihapus.
3. Selaraskan presentasi 26 slide dengan keputusan tanpa perbandingan Concat-vs-LMF; hapus halaman perbandingan di Canva dan cek semua angka terhadap naskah final.
4. Untuk aplikasi, lanjutkan smoke test model privat, parity dengan notebook Kode 2, pengujian input/upload/batch/Excel, benchmark, tinjauan visual pengguna, lalu verifikasi deployment.
5. Jangan mengubah bobot, checkpoint, tokenizer, preprocessing, alpha, hyperparameter, atau hasil eksperimen tanpa permintaan dan evaluasi yang sesuai.

## Isi Dashboard mengikuti preview 06; bar kiri lama tetap · 9 Desember 2026

Pengguna menyetujui preview Dashboard06 lalu menegaskan **hanya isi Dashboard**, bar kiri dan menu lain sudah cocok. Implementasi baru dibatasi ke konten kanan Dashboard. Blok sidebar di app.py byte-identik dengan commit3819877; ui_theme.css, ui_results.py, .streamlit/config.toml, inference.py dan model.py tidak diubah. Dashboard.css hanya dimuat pada cabang Dashboard dan seluruh gaya terikat komponen dashboard atau keberadaan dashboard_shell. Tidak mengganti menu Penilaian/Riwayat/Informasi Model atau tema global.

Isi baru: pilihan Ketik jawaban/Unggah dokumen, ilustrasi SVG lokal, ringkasan hasil sukses terakhir (jumlah kategori/donat/empat bar trait), dialog hasil/Excel, statistik sesi dengan garis warna vertikal, dan tabel lima aktivitas terbaru. Tidak ada angka preview/fallback skor di produksi. Sesi kosong menunjukkan nol dan rata-rata tanda pisah; hasil baru ditampilkan ketika ada prediksi yang tersimpan. Kegagalan terbaru tidak menghapus hasil sukses sebelumnya. Statistik mengikuti riwayat maksimal100 penilaian terakhir (batas yang sudah ada); kegagalan tidak masuk rata-rata, nilai nol tetap sah. Nama berkas/metadata di tabel di-escape.

Callback Dashboard memilih tab manual/upload yang sesuai. Satu tambahan default pada st.tabs mendukung pintasan ini tanpa perubahan tampilan halaman penilaian; minimum Streamlit dinaikkan ke1.51 untuk API default tab. Bobot, tokenisasi, arsitektur, metrik penelitian dan hiperparameter tidak disentuh.

Verifikasi:15tes pytest lulus,1peringatan reloadNumPy dari isolasi modul harness AppTest (bukan error aplikasi). Browser Chromium headless1440×900,1366×768,390×844: empty/fixture,4trait,dialoghasil,tabupload/manual tepat,tidakadaoverflowhorizontal/errorJS; dashboard CSS dilepas setelah meninggalkan halaman. Screenshotlokal diperiksa. Pemeriksaan source membuktikan sidebar dan modul bersama tetap. QA memakai fixture teknis di harness /tmp terpisah, tidak dikirim bersama aplikasi. Ini pengujian antarmuka, bukan uji pemuatan model privat/parity/deployment.

---

## Panel hasil dipadatkan; label kontinu disembunyikan · 9 Desember 2026

Pengguna melaporkan hasil terlalu panjang dan meminta tampilan bersih tanpa scroll, lalu meminta tulisan prediksi kontinu dihilangkan. Panel hasil sekarang satu ringkasan horizontal: donat kecil di kiri, empat baris skor kategori di kanan. Tidak ada angka/label kontinu di ringkasan. Tabel dan angka kontinu tetap tersedia di elemen native `details` berlabel Lihat rincian penilaian, tertutup secara default dan dapat dibuka dengan keyboard. Tombol Excel langsung di bawah. Min-height 790px panel dihapus; tidak memakai scrollbar internal atau menyembunyikan overflow. Mobile tetap mengikuti alur vertikal halaman.

Verifikasi: 9 tes teknis UI lulus. Browser headless pada desktop1366×768,1536×864,1100×700 membuktikan hasil utama dan tombol Excel berada dalam viewport awal. HP390×844 juga diperiksa untuk overflow/toggle rincian. Screenshot desktop diperiksa. Ini fixture teknis, bukan uji bobot privat. Inferensi/model/label/checkpoint tidak berubah. Tampilan pada zoom atau ukuran lain dapat berbeda; halaman input panjang dan rincian yang dibuka tetap dapat memerlukan scroll.

---

## Pembaruan tampilan sesuai referensi pengguna · 9 Desember 2026

Pengguna mengunggah HTML AES Workspace (Demo) dan tiga gambar. Layout mengikuti gambar terang: sidebar mint, menu aktif emerald, header bergaris kuning, dua panel putih membulat, tab manual/upload dan tombol penilaian oranye. Hasil mengikuti susunan contoh HTML/gambar: diagram donat, legenda empat warna, empat kartu aspek dan tabel rincian (aspek/rentang/kontinu/kategori), disesuaikan dengan Emerald Sunset.

- `ui_theme.css`: penyesuaian tampilan dan ukuran layar; sidebar otomatis mengikuti ukuran perangkat.
- `ui_results.py`: markup SVG/HTML murni; donat memakai jumlah kategori dari maksimum 10. Segmen berwarna adalah kontribusi kategori tiap aspek, abu-abu adalah sisa; semua nol tetap cincin kosong. Jumlah kontinu ditampilkan terpisah. Tidak menambahkan head total atau evaluasi baru.
- `app.py`: memakai renderer baru untuk hasil manual maupun setiap dokumen batch. Tombol download Excel dan riwayat sesi dipertahankan.
- `inference.py`, `model.py`, konfigurasi/checkpoint/tokenizer tidak diubah. Tidak menyalin heuristik skor atau kolom evidence demo dari HTML pengguna. Deskripsi aspek dalam tabel bukan penjelasan kausal hasil model.
- Verifikasi: **7 tes teknis pytest lulus** (proporsi/zero/full ring, nilai kontinu tidak diubah, kategori/nonfinite ditolak, validasi formulir/navigasi/render hasil). Browser headless Chromium pada 1536×1024 dan 390×844: empty state dan fixture hasil empat segmen/kartu/baris, tanpa overflow halaman atau error JavaScript. Screenshot diperiksa lokal. Angka fixture hanya untuk QA, bukan hasil model penelitian; tidak ada mode demo dalam aplikasi produksi.
- **Batas tetap:** akses bobot privat, parity notebook, inferensi end-to-end dan deployment belum diuji oleh perubahan tampilan ini. Review akhir desain oleh pengguna masih diperlukan.

---

## 1. Ringkasan status

Aplikasi Streamlit sudah memiliki source code untuk input manual, unggah dokumen, inferensi S3 Residual LMF, tampilan hasil, riwayat sesi, dan ekspor Excel. Pembaruan antarmuka terbaru juga sudah masuk branch \`main\`.

**Status belum boleh disebut selesai produksi:** source code sudah dikomit, tetapi pengujian end-to-end, parity prediksi terhadap notebook penelitian, benchmark memori/latensi, dan deployment aktif belum terverifikasi.

| Komponen | Status per 9 Desember 2026 | Catatan |
|---|---|---|
| Kerangka aplikasi Streamlit | Diimplementasikan | Dashboard, Penilaian Esai, Riwayat Penilaian, Informasi Model |
| Input manual | Diimplementasikan di source | Soal, jawaban acuan, jawaban siswa |
| Upload file dan batch | Diimplementasikan di source | PDF digital, DOCX, TXT; satu soal dan satu acuan untuk beberapa jawaban |
| Modul inferensi S3 Residual LMF | Diimplementasikan di source | Memuat checkpoint EMA dan memvalidasi checksum serta identitas kode |
| Kartu hasil empat aspek | Diimplementasikan di source | Skor kategori, skor kontinu, total maksimum 10 |
| Ekspor Excel | Diimplementasikan di source | Ringkasan dan rincian skor |
| Riwayat penilaian | Diimplementasikan di source | Hanya selama sesi aplikasi, belum memakai database |
| Desain UI terbaru | Sudah dikomit; tinjauan visual menunggu | Mengikuti susunan konsep Claude yang dipilih pengguna, memakai tema Emerald Sunset |
| Akses model privat Hugging Face | Kode integrasi tersedia | Keberhasilan autentikasi dan pemuatan model pada runtime belum dibuktikan |
| Pengujian end-to-end dan parity | Belum terverifikasi | Perlu dibandingkan dengan notebook Kode 2 memakai input identik |
| Deployment aktif | Belum terverifikasi | README menyiapkan Streamlit Community Cloud; Dockerfile menyiapkan runtime Hugging Face Spaces |

## 2. Hubungan kedua repository

- **Automated_Essay_Scoring** adalah repository penelitian: notebook, source eksperimen, data/hasil agregat yang boleh dipublikasikan, audit, dokumentasi metodologi, dan naskah skripsi.
- **Aplikasi-AES** adalah repository implementasi aplikasi: antarmuka Streamlit dan modul inferensi untuk menggunakan model final.
- Aplikasi menggunakan model yang disimpan terpisah di Hugging Face Model Hub privat, yaitu \`Mahasena/AES-LMF\`.
- Aplikasi tidak menjalankan training ulang. Jalur yang dimaksud adalah inferensi memakai checkpoint final S3 Residual LMF dari penelitian.

Jangan mencampur hasil demo atau hasil uji aplikasi dengan hasil eksperimen penelitian. Hasil penelitian tetap merujuk pada audit di repository penelitian.

## 3. Implementasi aplikasi

### 3.1 Halaman dan navigasi

Halaman yang tersedia di source:

1. **Dashboard** — ringkasan aktivitas sesi dan pintasan memulai penilaian.
2. **Penilaian Esai** — tempat memasukkan teks secara manual atau mengunggah dokumen.
3. **Riwayat Penilaian** — daftar hasil yang tercatat pada sesi aplikasi saat ini.
4. **Informasi Model** — ringkasan S3 Residual LMF, encoder, dan rentang rubrik.

Navigasi sidebar menggunakan tombol dengan penanda halaman aktif.

### 3.2 Input manual

Pengguna mengisi tiga teks wajib:

- Soal.
- Kunci jawaban / jawaban acuan.
- Jawaban siswa.

Aplikasi memanggil \`scorer.predict(question, reference, answer)\` untuk satu jawaban. Kolom wajib diperiksa sebelum inferensi dijalankan.

### 3.3 Upload dokumen

Alur upload menerima:

- Satu dokumen soal.
- Satu dokumen kunci jawaban / jawaban acuan.
- Satu atau beberapa dokumen jawaban siswa.

Format yang didukung:

- PDF digital yang memiliki lapisan teks.
- DOCX.
- TXT.

Batas ukuran pada source:

- Maksimal 20 MB per file.
- Maksimal 100 MB untuk total file dalam satu batch.

PDF hasil scan/foto belum didukung karena OCR belum tersedia. DOCX diekstrak dari paragraf dan tabel. Setiap jawaban siswa diproses satu per satu menggunakan soal dan jawaban acuan yang sama. Kegagalan pada dokumen individual dicatat sebagai hasil gagal agar status batch dapat ditampilkan.

### 3.4 Hasil dan ekspor

Untuk setiap esai, aplikasi menampilkan:

- Jumlah skor kategori dari maksimum 10.
- Isi: 0–4.
- Organisasi: 0–2.
- Kebahasaan: 0–2.
- Mekanik: 0–2.
- Prediksi kontinu per aspek dan rentang skor pada rincian.

Prediksi kontinu dibatasi pada rentang rubrik, kemudian dipetakan ke kategori terdekat. Skor kategori empat aspek dijumlahkan menjadi skor total. Hasil batch menampilkan jumlah dokumen, jumlah berhasil, jumlah gagal, rata-rata skor dokumen yang berhasil, dan rincian tiap dokumen.

Laporan Excel disiapkan dengan sheet **Ringkasan** dan **Rincian Skor**. Riwayat di aplikasi saat ini hanya berada di session state; riwayat hilang ketika sesi berakhir atau aplikasi dimulai ulang.

## 4. Integrasi model dan kontrak inferensi

### 4.1 Model final

Model yang digunakan adalah **S3 Residual LMF Kode 2**, bukan model concat Kode 1 dan bukan model demo berbasis heuristik.

Garis besar arsitektur yang dirujuk:

- Indonesian RoBERTa dan BGE-M3.
- BGE-M3 dibekukan dan dimuat terpisah dari checkpoint trainable.
- S3 menggunakan proyeksi representasi BGE dan residual low-rank fusion.
- Rank LMF: 4.
- Empat head keluaran terpisah untuk Isi, Organisasi, Kebahasaan, dan Mekanik.
- Output inferensi berupa empat skor kontinu; kategori ditentukan sesudah inferensi.

### 4.2 Kontrak input

Ketiga teks — soal, jawaban acuan, dan jawaban siswa — disusun sebagai satu urutan masukan untuk masing-masing encoder sesuai konfigurasi Kode 2. Windowing, panjang maksimum, overlap, tokenizer, dan revision encoder mengikuti konfigurasi checkpoint; source penelitian menggunakan window 512/1024 dan overlap 128 sesuai jalur encoder.

Rubrik tidak menjadi teks masukan encoder. Soal, jawaban acuan, dan jawaban siswa harus terisi. Input kosong atau output non-finite ditolak.

### 4.3 Validasi checkpoint

Source \`inference.py\` memuat dan memeriksa artefak berikut dari Model Hub privat:

- \`configuration.json\`
- \`complete.json\`
- \`model_final_refit.pt\`

Sebelum model digunakan, source memeriksa antara lain:

- Skenario harus S3.
- Konfigurasi fusion harus \`concat_plus_residual_lmf\` dan architecture variant 2.
- Bobot inferensi harus EMA.
- SHA-256 checkpoint harus cocok dengan catatan di \`complete.json\`.
- Hash source pada payload checkpoint harus cocok dengan hash Kode 2 yang dipin di source aplikasi: \`fa7f6245b26e59627a7bd6f0bbf1add77fd4c47fd231709d256f0e4968a88b98\`.
- State dict dimuat dengan \`strict=True\`.

BGE-M3 dan tokenizer masing-masing dimuat sesuai checkpoint serta revision pada konfigurasi. Mekanisme tersebut sudah tertulis di source; keberhasilan pemuatan di layanan hosting masih harus diuji pada runtime sebenarnya.

### 4.4 Konversi skor

Rentang skor mentah yang dipakai:

| Aspek | Minimum | Maksimum |
|---|---:|---:|
| Isi | 0 | 4 |
| Organisasi | 0 | 2 |
| Kebahasaan | 0 | 2 |
| Mekanik | 0 | 2 |

Prediksi kontinu dikembalikan ke skala rubrik, dibatasi pada rentang masing-masing aspek, lalu dipetakan ke kategori terdekat. Total kategori maksimum adalah 10. Skor kategori merupakan estimasi model dan tetap perlu ditinjau pendidik.

## 5. Arah desain dan pembaruan UI

**Preferensi pengguna:** gunakan konsep susunan antarmuka Claude yang sebelumnya dipilih sebagai acuan komposisi/layout, lalu sesuaikan dengan tema aplikasi AES. Jangan mengganti konsep tersebut dengan desain yang berbeda hanya karena palet warna.

Tema yang dipakai adalah **Emerald Sunset**:

- Emerald/teal sebagai warna identitas dan elemen navigasi.
- Latar terang bernuansa off-white dan mint.
- Aksen warm orange/peach untuk tindakan utama dan aksen.
- Kartu dengan sudut membulat, border tipis, dan jarak antarelemen yang rapi.

Pembaruan UI terbaru pada \`app.py\` mencakup:

- Navigasi sidebar berbasis tombol dan penanda menu aktif.
- Tab Input Manual dan Upload File dengan gaya segmented.
- Header khusus panel Hasil Penilaian.
- Kartu skor total.
- Grid empat kartu aspek dengan indikator progres.
- Prediksi kontinu dipindahkan ke rincian yang dapat dibuka.
- Tampilan batch dengan statistik dokumen dan rincian per dokumen.
- Empty state ilustratif saat belum ada hasil.

**Status desain:** perubahan source sudah dikomit, tetapi belum dinyatakan disetujui secara visual oleh pengguna. Setelah deployment/refresh, minta screenshot aktual untuk memeriksa proporsi, lebar kolom, keterbacaan, responsivitas, dan apakah komposisinya sudah sesuai konsep Claude yang dimaksud. Jangan menyatakan tampilan produksi sudah final sebelum tinjauan itu.

## 6. Konfigurasi dan deployment

### 6.1 Streamlit Community Cloud

README aplikasi menyiapkan konfigurasi berikut:

- Repository: \`MalikHariyanto/Aplikasi-AES\`
- Branch: \`main\`
- Main file: \`app.py\`
- Python: 3.11 direkomendasikan.

Secrets yang dibutuhkan:

~~~toml
HF_REPO_ID = "Mahasena/AES-LMF"
HF_TOKEN = "hf_your_read_token"
~~~

Gunakan Hugging Face token dengan izin baca ke repository model privat. Nilai token sesungguhnya hanya dimasukkan melalui pengaturan Secrets, bukan ke source code, README, issue, atau commit. Jangan menyalin token yang pernah terekspos ke dokumentasi ini.

### 6.2 Docker / Hugging Face Spaces

Repository juga memiliki Dockerfile untuk menjalankan Streamlit pada port 7860. Dockerfile memakai Python 3.11 dan instalasi PyTorch CPU. Keberadaan Dockerfile berarti konfigurasi runtime telah disiapkan; itu **bukan bukti aplikasi sudah berhasil dideploy**.

### 6.3 Dependensi utama

Daftar dependensi berada di \`requirements.txt\`, termasuk Streamlit, PyTorch, Transformers, Hugging Face Hub, NumPy, Pandas, SciPy, scikit-learn, openpyxl, pypdf, dan python-docx. Versi Transformers dipatok pada 4.48.3.

## 7. Privasi dan keamanan

- Jangan commit Hugging Face token atau secrets.
- File \`.streamlit/secrets.toml\`, \`.env\`, cache, dan bobot lokal masuk daftar ignore.
- Jangan memasukkan nama lengkap, NISN, atau identitas siswa. Gunakan kode anonim.
- README menyatakan file diproses dalam sesi aplikasi dan tidak dijadikan arsip permanen oleh aplikasi. Pastikan perilaku ini tetap benar setelah deployment dan jangan menambahkan penyimpanan permanen tanpa keputusan baru.
- Jangan mempublikasikan teks jawaban siswa, identitas, workbook privat, atau checkpoint privat.
- Jangan mengirim kredensial atau data siswa ke log, pesan error yang dapat diakses publik, atau dokumentasi.

## 8. Pengujian yang masih harus dilakukan

Tidak ada hasil pengujian runtime end-to-end yang terverifikasi dalam catatan repository yang diperiksa untuk serah terima ini. Source code yang sudah dikomit tidak sama dengan aplikasi yang sudah tervalidasi.

Urutan verifikasi yang disarankan:

1. **Konfigurasi akses:** pasang HF_REPO_ID dan HF_TOKEN pada Secrets; pastikan akun dapat membaca repository model privat.
2. **Smoke test model:** muat configuration, complete marker, checkpoint, tokenizer, RoBERTa, dan BGE-M3; pastikan validasi checksum dan strict state-dict berhasil.
3. **Parity inferensi:** gunakan beberapa contoh yang sama persis dengan notebook Kode 2; bandingkan empat skor kontinu dan skor kategori. Catat toleransi numerik, versi library, dan device.
4. **Input manual:** uji input valid, kolom kosong, teks panjang, karakter khusus, dan error pemuatan model.
5. **Upload:** uji PDF digital, DOCX berparagraf/tabel, TXT, banyak jawaban, file rusak, PDF scan, file melebihi batas, dan batch dengan satu dokumen gagal.
6. **Output:** cocokkan total dan empat skor aspek; periksa isi sheet Ringkasan/Rincian Skor pada Excel.
7. **Riwayat dan privasi:** pastikan riwayat hanya berlaku selama sesi dan tidak ada teks/identitas siswa yang tersimpan atau muncul di log tanpa sengaja.
8. **Kinerja:** ukur waktu cold start, waktu inferensi, RAM puncak, ukuran cache model, dan stabilitas pemrosesan batch pada CPU/runtime target.
9. **Tinjauan UI:** ambil screenshot halaman Dashboard, Input Manual, Upload File, hasil satu esai, hasil batch, dan layar sempit. Bandingkan dengan konsep Claude dan tema Emerald Sunset.

Jangan menyatakan pengujian lulus sebelum bukti aktual dicatat. Jika hasil inferensi berbeda dari notebook, hentikan rilis dan telusuri tokenizer, revision encoder, konfigurasi window, checkpoint EMA, device/dtype, serta transformasi kategori. Jangan mengubah bobot atau hyperparameter hanya untuk menyesuaikan hasil aplikasi.

## 9. Urutan tindak lanjut

- [ ] Pastikan Secrets Hugging Face sudah benar pada lingkungan deployment.
- [ ] Jalankan aplikasi dan pastikan model privat berhasil dimuat.
- [ ] Lakukan parity test dengan notebook Kode 2.
- [ ] Uji seluruh alur manual, upload, batch, dan ekspor Excel.
- [ ] Ukur kebutuhan RAM, latensi, dan cold start.
- [ ] Tinjau screenshot UI terbaru bersama pengguna dan lakukan revisi jika diperlukan.
- [ ] Verifikasi deployment aktif dan catat URL serta tanggalnya setelah benar-benar tersedia.
- [ ] Setelah semua tes selesai, perbarui dokumen ini dengan hasil aktual, bukan rencana.

## 10. Jejak perubahan penting

Commit utama pada repository aplikasi:

| Commit | Perubahan |
|---|---|
| \`472bf6ee\` | Implementasi UI Emerald Sunset dengan input manual dan upload file |
| \`83c7f2b5\` | Dependensi ekstraksi PDF dan DOCX |
| \`1c8526fc\` | Pembacaan Hugging Face Secrets dari environment |
| \`f0ff497f\` | Docker runtime untuk Hugging Face Spaces |
| \`f3e77839\` | Tema Streamlit Emerald Sunset |
| \`3bd16e1d\` | Perbaikan navigasi Dashboard ke Penilaian Esai |
| \`dd1ffeea\` | Penyesuaian palet Emerald Sunset dan aksen tombol warm orange |
| \`322ffa2e\` | Redesain navigasi dan kartu hasil agar mendekati referensi UI |

Commit UI Dashboard terbaru sebelum pembaruan dokumen serah terima: [4800cc23e36f7046781f836b3350d5d5433c9a1a](https://github.com/MalikHariyanto/Aplikasi-AES/commit/4800cc23e36f7046781f836b3350d5d5433c9a1a).\n\nCommit pembaruan dokumen serah terima: [3a36614c23fbf229e5bf3b739aa27fc6cdca19c0](https://github.com/MalikHariyanto/Aplikasi-AES/commit/3a36614c23fbf229e5bf3b739aa27fc6cdca19c0).

## 11. File sumber utama

- \`app.py\` — halaman, state sesi, input manual/upload, hasil, riwayat, ekspor.
- \`inference.py\` — pemuatan artefak, validasi checkpoint, preprocessing, windowing, inferensi, konversi skor.
- \`model.py\` — arsitektur S3 Residual LMF untuk inferensi.
- \`requirements.txt\` — dependensi Python.
- \`.streamlit/config.toml\` — tema dan batas upload Streamlit.
- \`Dockerfile\` — runtime container port 7860.
- \`README.md\` — cara menjalankan dan konfigurasi hosting.

**Prinsip serah terima:** pertahankan model final Kode 2 dan kontrak inferensinya. Perubahan UI boleh dilanjutkan tanpa mengubah arsitektur, checkpoint, tokenizer, atau preprocessing penelitian. Setiap perubahan pada inferensi harus dibandingkan kembali dengan notebook penelitian dan dicatat di kedua repository.
