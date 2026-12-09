---
title: Automated Essay Scoring
emoji: 📝
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# Aplikasi AES — S3 Residual LMF

Aplikasi penilaian esai otomatis menggunakan model S3 Residual LMF.

## Sumber model

Model disimpan secara privat di Hugging Face Model Hub: \`Mahasena/AES-LMF\`.

File yang dibutuhkan:
- \`model_final_refit.pt\`
- \`configuration.json\`
- \`complete.json\`

Aplikasi mengunduh checkpoint dan metadata saat pertama kali dijalankan. Encoder dimuat dari revision persis yang ditetapkan di \`configuration.json\`.

## Arsitektur deployment

- Source code utama: GitHub \`MalikHariyanto/Aplikasi-AES\`, branch \`main\`.
- Hosting aplikasi: Hugging Face Spaces (Docker).
- Checkpoint model: Hugging Face Model Hub, repository privat \`Mahasena/AES-LMF\`.
- Sinkronisasi source code dari GitHub ke Space dilakukan melalui GitHub Actions.

## Konfigurasi Hugging Face Space

Tambahkan Secret:
- \`HF_TOKEN\`: token Read yang hanya memiliki akses ke \`Mahasena/AES-LMF\`.

Tambahkan Variable (atau gunakan nilai default aplikasi):
- \`HF_REPO_ID\`: \`Mahasena/AES-LMF\`.

## Input

1. Soal.
2. Kunci jawaban / jawaban acuan.
3. Jawaban siswa.

Rubrik tidak dimasukkan ke encoder; rubrik digunakan sebagai acuan kategori skor.

## Output

Empat prediksi skor kontinu yang dikonversi ke kategori rubrik terdekat setelah clipping:
- Isi: 0–4.
- Organisasi: 0–2.
- Kebahasaan: 0–2.
- Mekanik: 0–2.

Jumlah skor kategori merupakan penjumlahan empat aspek.

## Menjalankan secara lokal

Python 3.11 direkomendasikan.

\`\`\`bash
pip install -r requirements.txt
streamlit run app.py
\`\`\`

Buat \`.streamlit/secrets.toml\` lokal dan jangan commit file tersebut:

\`\`\`toml
HF_REPO_ID = "Mahasena/AES-LMF"
HF_TOKEN = "hf_your_read_token"
\`\`\`

## Catatan validasi

Ini adalah prototipe deployment awal. Kesesuaian numerik hasil prediksi harus diuji terhadap notebook Colab dengan contoh uji yang telah dianonimkan sebelum digunakan untuk penilaian nyata. Aplikasi tidak menyimpan jawaban siswa secara permanen.
