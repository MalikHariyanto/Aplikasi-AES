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

Pengguna memasukkan:
- Soal.
- Kunci jawaban / jawaban acuan.
- Jawaban siswa.

Sistem menilai satu jawaban menggunakan \`scorer.predict(question, reference, answer)\`.

### 2. Upload file

Pengguna mengunggah:
- Satu file soal.
- Satu file kunci jawaban / jawaban acuan.
- Satu atau beberapa file jawaban siswa.

Format yang didukung:
- PDF digital yang memiliki lapisan teks.
- DOCX.
- TXT.

Batas aplikasi:
- Maksimal 20 MB per file.
- Maksimal 100 MB untuk seluruh file dalam satu batch.

PDF hasil scan/foto belum didukung karena OCR belum disediakan. Dokumen DOCX dibaca dari paragraf dan tabel. Setiap jawaban siswa diproses satu per satu dengan soal dan jawaban acuan yang sama.

## Output

Empat prediksi skor kontinu dikonversi ke kategori rubrik terdekat setelah clipping:
- Isi: 0–4.
- Organisasi: 0–2.
- Kebahasaan: 0–2.
- Mekanik: 0–2.

Jumlah skor kategori maksimum adalah 10.

Hasil dapat diunduh sebagai Excel dengan sheet Ringkasan dan Rincian Skor. Riwayat penilaian di versi ini hanya tersimpan sementara selama sesi aplikasi berjalan, bukan database permanen.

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
