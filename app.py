import os
import streamlit as st
import pandas as pd

from inference import load_aes_inference

st.set_page_config(
    page_title="AES — Automated Essay Scoring",
    page_icon="📝",
    layout="wide",
)

st.title("Automated Essay Scoring")
st.caption("Penilaian esai otomatis menggunakan model S3 Residual LMF.")

with st.sidebar:
    st.header("Tentang model")
    st.markdown(
        """
        **Model:** S3 Residual LMF

        **Encoder:**
        - Indonesian RoBERTa
        - BGE-M3

        **Aspek penilaian:**
        - Isi: 0–4
        - Organisasi: 0–2
        - Kebahasaan: 0–2
        - Mekanik: 0–2

        Skor akhir merupakan jumlah empat skor kategori.
        """
    )
    st.warning(
        "Hasil merupakan prediksi model dan perlu ditinjau guru. "
        "Jangan masukkan data pribadi atau identitas siswa."
    )

@st.cache_resource(show_spinner="Memuat model S3 dan encoder bahasa…")
def get_scorer(repo_id, token):
    return load_aes_inference(repo_id, token)


def get_setting(name, default=""):
    # Docker Spaces expose configured secrets as environment variables.
    # Streamlit's own secrets.toml remains supported for local development.
    value = os.environ.get(name)
    if value:
        return value
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


hf_repo_id = get_setting("HF_REPO_ID", "Mahasena/AES-LMF")
hf_token = get_setting("HF_TOKEN")

if not hf_token:
    st.error(
        "Token baca model belum dikonfigurasi. Tambahkan HF_TOKEN pada "
        "Settings → Secrets di Hugging Face Space."
    )
    st.code('HF_REPO_ID = "Mahasena/AES-LMF"\nHF_TOKEN = "hf_xxxxxxxxxxxxxxxxx"')
    st.stop()

try:
    scorer = get_scorer(hf_repo_id, hf_token)
except Exception as exc:
    st.error("Model belum berhasil dimuat.")
    st.exception(exc)
    st.stop()

st.success(f"Model S3 berhasil dimuat pada perangkat: {scorer.device}")

st.subheader("Masukkan jawaban")
with st.form("aes_scoring_form"):
    question = st.text_area(
        "Soal",
        height=110,
        placeholder="Masukkan pertanyaan atau instruksi soal…",
    )
    reference = st.text_area(
        "Kunci jawaban / jawaban acuan",
        height=150,
        placeholder="Masukkan jawaban acuan yang digunakan untuk soal ini…",
    )
    answer = st.text_area(
        "Jawaban siswa",
        height=220,
        placeholder="Masukkan jawaban yang akan dinilai…",
    )
    submitted = st.form_submit_button(
        "Nilai jawaban",
        type="primary",
        use_container_width=True,
    )

if submitted:
    if not all(value.strip() for value in (question, reference, answer)):
        st.warning("Soal, kunci jawaban, dan jawaban siswa wajib diisi.")
    else:
        try:
            with st.spinner("Model sedang menilai jawaban…"):
                result = scorer.predict(question, reference, answer)
            st.subheader("Hasil penilaian")
            columns = st.columns(4)
            for column, trait in zip(columns, result["traits"]):
                with column:
                    st.metric(
                        trait["trait"].capitalize(),
                        f'{trait["category_score"]} / {trait["maximum"]}',
                        help=(
                            "Prediksi kontinu: "
                            f'{trait["continuous_score"]:.4f}'
                        ),
                    )
            st.metric(
                "Jumlah skor",
                f'{result["total_category_score"]} / {result["maximum_total"]}',
            )
            detail = pd.DataFrame(
                [
                    {
                        "Aspek": trait["trait"].capitalize(),
                        "Prediksi kontinu": round(trait["continuous_score"], 4),
                        "Skor kategori": trait["category_score"],
                        "Rentang": f'{trait["minimum"]}–{trait["maximum"]}',
                    }
                    for trait in result["traits"]
                ]
            )
            st.dataframe(detail, hide_index=True, use_container_width=True)
            st.info(
                "Skor kategori dipilih dari kategori rubrik terdekat setelah "
                "prediksi kontinu dibatasi pada rentang aspek. Jumlah skor "
                "adalah penjumlahan empat skor kategori."
            )
        except Exception as exc:
            st.error("Penilaian gagal dijalankan.")
            st.exception(exc)

st.divider()
st.caption(
    "Prototipe penelitian. Model menghasilkan estimasi skor; keputusan penilaian "
    "akhir tetap memerlukan pertimbangan pendidik."
)
