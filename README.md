# AES Workspace — S3 Residual LMF

## Serah terima dan status proyek

Baca [SERAH_TERIMA_AI.md](SERAH_TERIMA_AI.md) untuk status implementasi, integrasi model privat, UI terbaru, konfigurasi, batasan, pengujian yang belum terverifikasi, dan langkah berikutnya.

Repository penelitian dan riwayat eksperimen: [Automated_Essay_Scoring](https://github.com/MalikHariyanto/Automated_Essay_Scoring). Catatan penelitian lengkap: [SERAH_TERIMA_AI.md](https://github.com/MalikHariyanto/Automated_Essay_Scoring/blob/codex/aes-learning/SERAH_TERIMA_AI.md).

Aplikasi Streamlit untuk penilaian esai otomatis menggunakan model S3 Residual LMF.

## Arsitektur

- Source code: GitHub \`MalikHariyanto/Aplikasi-AES\`, branch \`main\`.
- Hosting aplikasi: Streamlit Community Cloud.
- Model privat: Hugging Face Model Hub, repository \`Mahasena/AES-LMF\`.
- Inferensi: \`inference.py\` dan \`model.py\`. Logika inferensi dan checkpoint penelitian tidak diubah oleh pembaruan UI ini.

## Dua metode input

### 1. Input manual

Pilih nomor soal 1–10; soal dan kunci terisi otomatis dari bank aktif. Pengguna
mengetik jawaban siswa. Susunan tiga teks inferensi tetap mengikuti model refit.

Sistem menilai satu jawaban menggunakan \`scorer.predict(question, reference, answer)\`.

### 2. Upload file

Unggah **satu Excel .xlsx untuk satu siswa**, berisi tepat sepuluh jawaban soal
1–10 dan empat skor guru per soal. Soal/kunci sudah tersedia di `data/soal_kunci.json`.
Unduh template dari aplikasi, isi sheet `Jawaban Siswa`, dan pertahankan sheet
`Identitas Bank`. Batas file20MB; identitas bank, ID siswa tunggal, nomor unik
1–10, jawaban dan skor rubrik divalidasi sebelum model dimuat.

Kolom: `ID_Siswa`, `Nomor_Soal`, `Jawaban`, `Skor_Isi`, `Skor_Organisasi`,
`Skor_Kebahasaan`, `Skor_Mekanik`. Kategori nol sah. Skor guru adalah pembanding;
tidak diberikan ke `scorer.predict`. Setiap jawaban dipasangkan dengan soal/kunci
nomornya, kemudian diprediksi memakai checkpoint refit. Tidak ada training ulang.

File demo asli dari satu siswa test disiapkan privat untuk pengguna, bukan
disertakan dalam repo. Converter `tools/prepare_student_demo.py` dapat membuat
demo anonim dari laporan privat Excel04. Mengganti bank soal mengharuskan
template/file siswa memiliki Bank_ID baru agar tidak tertukar.

## Output

Empat prediksi skor kontinu dikonversi ke kategori rubrik terdekat setelah clipping:
- Isi: 0–4.
- Organisasi: 0–2.
- Kebahasaan: 0–2.
- Mekanik: 0–2.

Jumlah skor kategori maksimum10per soal dan100untuk10soal. Hasil menampilkan
skor guru versus model untuk setiap rubrik, total per soal, dan total siswa.
Jika ada inferensi gagal, total siswa ditandai belum lengkap.

Excel memuat Ringkasan, Rincian Skor, serta Guru dan Model dan Total Siswa untuk
mode satu siswa. Riwayat tetap tersimpan sementara dalam sesi. Perbandingan pada
siswa test yang pernah dipakai bukan pengujian independen baru.

## Konfigurasi Streamlit Community Cloud

Hubungkan repository ini ke Streamlit Community Cloud:
- Repository: \`MalikHariyanto/Aplikasi-AES\`
- Branch: \`main\`
- Main file: \`app.py\`
- Python: 3.11 direkomendasikan.

Tambahkan pada App settings → Secrets:

\`\`\`toml
HF_REPO_ID = "Mahasena/AES-LMF"
HF_TOKEN = "hf_your_read_token"
\`\`\`

Gunakan token Hugging Face Read yang memiliki akses ke repository model privat. Jangan commit token ke GitHub.

## Menjalankan secara lokal

\`\`\`bash
pip install -r requirements.txt
streamlit run app.py
\`\`\`

Untuk lokal, buat \`.streamlit/secrets.toml\` dan jangan commit file tersebut.

## Validasi

Pembaruan ini menambahkan UI, ekstraksi dokumen, dan alur batch. Logika model pada \`inference.py\` dan \`model.py\` tidak diubah. Sebelum digunakan untuk penilaian nyata, bandingkan hasil aplikasi dengan notebook penelitian menggunakan input yang sama. Hasil model merupakan estimasi dan perlu ditinjau pendidik.

## Tampilan hasil

Panel hasil menggunakan donat kecil dan empat baris skor aspek. Angka kontinu
dan tabel tersedia di **Lihat rincian penilaian**, tertutup secara default.
Tombol Excel langsung terlihat di bawah ringkasan.
Warna yang sama menghubungkan aspek pada diagram, kartu, dan tabel. Diagram
menggunakan kategori: Isi maksimal 4, tiga aspek lain maksimal 2; abu-abu
menandai sisa dari maksimum 10. Angka kontinu hanya ditampilkan saat rincian dibuka. Skor total
adalah penjumlahan empat aspek, bukan keluaran head tambahan.

Tema berada di `ui_theme.css`, markup hasil di `ui_results.py`. Pengujian UI:
`python -m pip install pytest` lalu `python -m pytest -q tests`.
Tes memakai fixture teknis, tidak memvalidasi model privat atau parity Colab.

## Dashboard

Isi Dashboard mengikuti desain yang disetujui: dua pintasan input, hasil terakhir,
statistik dengan aksen garis, dan aktivitas sesi. Bar kiri serta halaman lain tetap.
Angka diambil dari state sesi; tidak ada data contoh di aplikasi. Statistik memakai
riwayat maksimal 100 penilaian terakhir. Kegagalan tidak masuk rata-rata, sedangkan
skor nol tetap dihitung. Dialog hasil membuka empat skor dan ekspor Excel.

`dashboard.css` hanya dimuat saat Dashboard tampil. `dashboard_view.py` merender
data sesi dan `assets/dashboard-paper.svg` menyediakan ilustrasi lokal. Streamlit
minimal 1.51 diperlukan untuk pemilihan tab dari pintasan Dashboard. Jalankan
`python -m pytest -q tests` setelah memasang pytest dan dependensi aplikasi.
