import hashlib
import io
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from docx import Document
from pypdf import PdfReader

from inference import load_aes_inference


# ---------------------------------------------------------------------
# Page configuration and visual system
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="AES Workspace | Penilaian Esai",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_BATCH_BYTES = 100 * 1024 * 1024
SUPPORTED_TYPES = ["pdf", "docx", "txt"]
TRAIT_LABELS = {
    "isi": "Isi",
    "organisasi": "Organisasi",
    "kebahasaan": "Kebahasaan",
    "mekanik": "Mekanik",
}

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1480px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    :root {
        --aes-ink: #173B37;
        --aes-muted: #667873;
        --aes-emerald: #087F73;
        --aes-emerald-dark: #075B55;
        --aes-mint: #E6F4EF;
        --aes-orange: #F59E0B;
        --aes-peach: #FFF0DD;
        --aes-lavender: #EEE8F7;
        --aes-border: #E4EAE5;
        --aes-paper: #FFFEFB;
    }

    html, body, [class*="css"] {
        font-family: Inter, ui-sans-serif, system-ui, -apple-system,
                     BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        color: var(--aes-ink);
        background:
            radial-gradient(ellipse at 92% 0%, rgba(255, 190, 128, .20), transparent 25%),
            radial-gradient(ellipse at 0% 82%, rgba(108, 205, 180, .15), transparent 28%),
            #FBFAF6;
    }

    [data-testid="stHeader"] {
        background: rgba(251, 250, 246, .82);
    }

    section[data-testid="stSidebar"] {
        width: 258px !important;
        min-width: 258px !important;
        background: linear-gradient(180deg, #F0F7F2 0%, #F7F5ED 100%);
        border-right: 1px solid #E3EBE5;
    }

    section[data-testid="stSidebar"] > div {
        width: 258px !important;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.1rem;
    }

    .aes-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 7px 5px 19px 5px;
    }

    .aes-brand-mark {
        width: 43px;
        height: 43px;
        display: grid;
        place-items: center;
        color: white;
        font-size: 21px;
        font-weight: 800;
        border-radius: 13px;
        background: linear-gradient(145deg, #087F73, #12A897);
        box-shadow: 0 7px 18px rgba(8, 127, 115, .18);
    }

    .aes-brand-name {
        color: #173B37;
        font-size: 1.15rem;
        font-weight: 800;
        line-height: 1.1;
    }

    .aes-brand-sub {
        color: #71817B;
        font-size: .72rem;
        margin-top: 3px;
    }

    .aes-eyebrow {
        color: #9A6B2C;
        font-size: .72rem;
        font-weight: 750;
        letter-spacing: .13em;
        text-transform: uppercase;
        margin-bottom: .35rem;
    }

    .aes-subtitle {
        color: #687873;
        line-height: 1.55;
        margin-top: -.3rem;
        max-width: 760px;
    }

    .aes-model-badge {
        border: 1px solid #DCEBE3;
        border-radius: 14px;
        padding: 12px 15px;
        background: rgba(255, 255, 255, .86);
        box-shadow: 0 7px 22px rgba(33, 75, 65, .05);
    }

    .aes-model-title {
        color: #075B55;
        font-weight: 750;
        font-size: .95rem;
    }

    .aes-model-caption {
        color: #71817B;
        font-size: .76rem;
        margin-top: 3px;
    }

    .aes-section-title {
        color: #173B37;
        font-size: 1.12rem;
        font-weight: 750;
        margin-bottom: .1rem;
    }

    .aes-section-caption {
        color: #71817B;
        font-size: .84rem;
        line-height: 1.5;
    }

    .aes-drop-note {
        border: 1px dashed #B7D8CD;
        border-radius: 12px;
        padding: 11px 13px;
        color: #60766F;
        background: #F5FAF7;
        font-size: .82rem;
    }

    .aes-empty {
        min-height: 390px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 25px;
        color: #71817B;
    }

    .aes-empty-icon {
        width: 86px;
        height: 86px;
        border-radius: 25px;
        display: grid;
        place-items: center;
        font-size: 39px;
        color: #087F73;
        background: linear-gradient(145deg, #E2F4ED, #FFF1DC);
        margin-bottom: 18px;
    }

    .aes-empty-title {
        color: #173B37;
        font-size: 1.05rem;
        font-weight: 750;
        margin-bottom: 6px;
    }

    .aes-empty-copy {
        color: #71817B;
        font-size: .86rem;
        line-height: 1.55;
        max-width: 310px;
    }

    .aes-empty-art {
        position: relative;
        width: 190px;
        height: 165px;
        margin: 0 auto 17px;
        display: grid;
        place-items: center;
    }

    .aes-empty-halo {
        position: absolute;
        width: 160px;
        height: 120px;
        border-radius: 50%;
        background: #E7F5EF;
        transform: rotate(-12deg);
    }

    .aes-empty-document {
        position: relative;
        width: 88px;
        height: 112px;
        border: 4px solid #12A897;
        border-radius: 13px;
        background: #FFFFFF;
        padding: 22px 12px 10px;
        box-shadow: 0 12px 24px rgba(8, 127, 115, .10);
    }

    .aes-empty-document span {
        display: block;
        height: 5px;
        border-radius: 6px;
        background: #78CFC0;
        margin-bottom: 11px;
    }

    .aes-empty-document span:nth-child(2) { width: 80%; }
    .aes-empty-document span:nth-child(3) { width: 92%; }
    .aes-empty-document span:nth-child(4) { width: 62%; }

    .aes-empty-chart {
        position: absolute;
        right: 23px;
        bottom: 10px;
        width: 57px;
        height: 57px;
        display: grid;
        place-items: center;
        border-radius: 15px;
        color: #FFFFFF;
        font-size: 27px;
        font-weight: 800;
        background: linear-gradient(145deg, #FFB12B, #F28C28);
        box-shadow: 0 9px 18px rgba(242, 140, 40, .22);
    }

    .aes-result-heading {
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 2px 0 16px;
        border-bottom: 1px solid #EDF1EC;
        margin-bottom: 16px;
    }

    .aes-result-heading-icon {
        width: 48px;
        height: 48px;
        display: grid;
        place-items: center;
        flex: 0 0 48px;
        border-radius: 14px;
        color: #087F73;
        font-size: 25px;
        background: linear-gradient(145deg, #E2F5EE, #F2F8EF);
    }

    .aes-result-heading-title {
        color: #173B37;
        font-size: 1.16rem;
        line-height: 1.2;
        font-weight: 800;
    }

    .aes-result-heading-subtitle {
        color: #71817B;
        font-size: .78rem;
        margin-top: 4px;
    }

    .aes-total-card {
        padding: 19px 20px;
        border: 1px solid #DDEDE4;
        border-radius: 16px;
        background: linear-gradient(115deg, #E8F5EF 0%, #F7FAF5 72%, #FFF1DE 100%);
        margin: 2px 0 14px;
    }

    .aes-total-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
    }

    .aes-total-label {
        color: #52736A;
        font-size: .78rem;
        font-weight: 750;
        letter-spacing: .06em;
        text-transform: uppercase;
    }

    .aes-total-note {
        color: #789088;
        font-size: .76rem;
        margin-top: 5px;
    }

    .aes-total-score {
        color: #075B55;
        font-size: 2.55rem;
        line-height: 1;
        font-weight: 800;
        white-space: nowrap;
        letter-spacing: -.04em;
    }

    .aes-total-score small {
        color: #789088;
        font-size: 1rem;
        font-weight: 650;
        letter-spacing: 0;
    }

    .aes-score-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 11px;
        margin: 0 0 14px;
    }

    .aes-score-card {
        min-width: 0;
        padding: 14px 14px 12px;
        border: 1px solid #E4EEE7;
        border-radius: 14px;
        background: #FFFFFF;
    }

    .aes-score-card-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 7px;
    }

    .aes-score-label {
        color: #54736B;
        font-size: .82rem;
        font-weight: 650;
        overflow-wrap: anywhere;
    }

    .aes-score-value {
        color: #173B37;
        font-size: 1.75rem;
        line-height: 1.2;
        font-weight: 750;
        margin-top: 9px;
        letter-spacing: -.03em;
    }

    .aes-score-value small {
        color: #81938C;
        font-size: .9rem;
        font-weight: 600;
        letter-spacing: 0;
    }

    .aes-score-track {
        height: 6px;
        overflow: hidden;
        border-radius: 99px;
        background: #EDF4EF;
        margin-top: 12px;
    }

    .aes-score-track span {
        display: block;
        height: 100%;
        border-radius: inherit;
        background: linear-gradient(90deg, #087F73, #55BFA9);
    }

    .aes-score-foot {
        display: flex;
        justify-content: space-between;
        gap: 5px;
        margin-top: 8px;
        color: #82938D;
        font-size: .68rem;
    }

    .aes-detail-table {
        width: 100%;
        border-collapse: collapse;
        font-size: .78rem;
        color: #36564F;
        margin: 3px 0 7px;
    }

    .aes-detail-table th {
        padding: 9px 8px;
        text-align: left;
        color: #607B73;
        font-weight: 700;
        background: #F3F8F4;
        border-bottom: 1px solid #E3ECE5;
    }

    .aes-detail-table td {
        padding: 9px 8px;
        border-bottom: 1px solid #EDF1ED;
    }

    .aes-detail-table td:nth-child(n+2),
    .aes-detail-table th:nth-child(n+2) {
        text-align: right;
    }

    .aes-batch-stats {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
        margin: 2px 0 15px;
    }

    .aes-batch-stat {
        min-width: 0;
        padding: 12px 10px;
        border: 1px solid #E5EEE8;
        border-radius: 12px;
        background: #F8FBF8;
    }

    .aes-batch-stat-label {
        color: #71817B;
        font-size: .7rem;
        line-height: 1.3;
    }

    .aes-batch-stat-value {
        color: #173B37;
        font-size: 1.35rem;
        font-weight: 800;
        margin-top: 5px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--aes-border);
        border-radius: 16px;
        background: rgba(255, 255, 255, .91);
        box-shadow: 0 8px 26px rgba(36, 70, 60, .045);
    }

    div[data-testid="stFileUploader"] section {
        border: 1px dashed #B9D9CE;
        border-radius: 11px;
        background: #F7FBF8;
    }

    div[data-testid="stFileUploader"] section:hover {
        border-color: #087F73;
        background: #F0F8F4;
    }

    div[data-testid="stTextArea"] textarea {
        border-radius: 10px;
        border-color: #DCE6E0;
        background: #FFFEFC;
    }

    div[data-testid="stTextArea"] textarea:focus {
        border-color: #0B8B7D;
        box-shadow: 0 0 0 1px #0B8B7D;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 9px;
        min-height: 2.65rem;
        font-weight: 650;
        transition: all .15s ease;
    }

    div.stButton > button[kind="primary"] {
        color: #FFFFFF;
        background: #F28C28;
        border: 1px solid #F28C28;
    }

    div.stButton > button[kind="primary"]:hover {
        color: #FFFFFF;
        background: #D97718;
        border-color: #D97718;
        box-shadow: 0 5px 14px rgba(217, 119, 24, .18);
    }

    div.stButton > button[kind="secondary"],
    div.stDownloadButton > button {
        color: #087F73;
        border: 1px solid #B8D9CF;
        background: #FFFFFF;
    }

    div.stButton > button[kind="secondary"]:hover,
    div.stDownloadButton > button:hover {
        color: #075B55;
        border-color: #087F73;
        background: #F3FAF6;
    }

    div[data-testid="stMetric"] {
        background: #F8FBF8;
        border: 1px solid #E5EEE8;
        border-radius: 12px;
        padding: 12px 13px;
    }

    div[data-testid="stMetricLabel"] {
        color: #667873;
        font-weight: 650;
    }

    div[data-testid="stMetricValue"] {
        color: #173B37;
    }

    div[data-testid="stProgressBar"] > div > div {
        background: #0B8B7D;
    }

    .stTabs [data-baseweb="tab-list"] {
        display: flex;
        gap: 5px;
        padding: 5px;
        border-radius: 13px;
        background: #E7F3ED;
        border-bottom: 0;
    }

    .stTabs button[data-baseweb="tab"] {
        flex: 1;
        justify-content: center;
        min-height: 43px;
        padding: 8px 12px;
        border: 0;
        border-radius: 10px;
        color: #476A61;
        font-weight: 700;
        background: transparent;
    }

    .stTabs button[data-baseweb="tab"][aria-selected="true"] {
        color: #FFFFFF;
        background: linear-gradient(115deg, #087F73, #075B55);
        box-shadow: 0 4px 10px rgba(8, 127, 115, .14);
    }

    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }

    div[class*="st-key-nav_"] button {
        justify-content: flex-start;
        text-align: left;
        padding-left: 16px;
        min-height: 43px;
        border-radius: 10px;
    }

    div[class*="st-key-nav_"] button[kind="primary"] {
        color: #FFFFFF;
        background: linear-gradient(110deg, #0A9A89, #087F73);
        border: 1px solid #087F73;
        box-shadow: 0 6px 15px rgba(8, 127, 115, .14);
    }

    div[class*="st-key-nav_"] button[kind="secondary"] {
        color: #365A52;
        background: transparent;
        border: 1px solid transparent;
    }

    div[class*="st-key-nav_"] button[kind="secondary"]:hover {
        color: #075B55;
        background: #E7F3ED;
        border-color: #D9EAE1;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #E4EAE5;
        border-radius: 10px;
        overflow: hidden;
    }

    .aes-footnote {
        color: #7A8983;
        font-size: .77rem;
        line-height: 1.5;
    }

    @media (max-width: 850px) {
        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] > div {
            width: 235px !important;
            min-width: 235px !important;
        }
        .aes-model-badge { margin-top: 10px; }
        .aes-empty { min-height: 220px; }
        .aes-score-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }

    @media (max-width: 560px) {
        .aes-score-grid { grid-template-columns: 1fr 1fr; gap: 7px; }
        .aes-score-card { padding: 11px 10px; }
        .aes-score-value { font-size: 1.45rem; }
        .aes-total-score { font-size: 2.1rem; }
        .aes-batch-stats { gap: 5px; }
        .aes-batch-stat { padding: 10px 7px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# Configuration, model loading, and document extraction
# ---------------------------------------------------------------------
def get_setting(name, default=""):
    value = os.environ.get(name)
    if value:
        return value
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


@st.cache_resource(show_spinner="Memuat model S3 dan encoder bahasa…")
def get_scorer(repo_id, token):
    return load_aes_inference(repo_id, token)


def extract_document(uploaded_file):
    """Extract readable text from PDF, DOCX, or TXT uploads."""
    filename = uploaded_file.name
    extension = Path(filename).suffix.lower()
    raw = uploaded_file.getvalue()

    if not raw:
        raise ValueError("File kosong.")

    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("Ukuran file melebihi batas 20 MB.")

    if extension == ".pdf":
        try:
            reader = PdfReader(io.BytesIO(raw), strict=False)
            if reader.is_encrypted:
                decrypted = reader.decrypt("")
                if not decrypted:
                    raise ValueError("PDF dilindungi kata sandi.")
            pages = []
            for page_number, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                if page_text.strip():
                    pages.append(page_text)
            text = "\n\n".join(pages)
        except Exception as exc:
            if isinstance(exc, ValueError):
                raise
            raise ValueError(f"PDF tidak dapat dibaca: {exc}") from exc

        if not text.strip():
            raise ValueError(
                "Tidak ditemukan teks pada PDF. Jika dokumen berupa scan/foto, "
                "OCR belum tersedia pada versi ini."
            )

    elif extension == ".docx":
        try:
            document = Document(io.BytesIO(raw))
            parts = [
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            ]
            for table in document.tables:
                for row in table.rows:
                    cells = [cell.text.strip() for cell in row.cells]
                    if any(cells):
                        parts.append(" | ".join(cells))
            text = "\n".join(parts)
        except Exception as exc:
            raise ValueError(f"DOCX tidak dapat dibaca: {exc}") from exc

        if not text.strip():
            raise ValueError("Dokumen DOCX tidak berisi teks yang dapat dibaca.")

    elif extension == ".txt":
        text = None
        for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
            try:
                text = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        if text is None or not text.strip():
            raise ValueError("File TXT kosong atau tidak dapat dibaca.")

    else:
        raise ValueError("Format tidak didukung. Gunakan PDF, DOCX, atau TXT.")

    text = text.replace("\x00", "").replace("\ufeff", "").strip()
    if not text:
        raise ValueError("Tidak ditemukan teks yang dapat diproses.")
    return text


# ---------------------------------------------------------------------
# Results, history, and export
# ---------------------------------------------------------------------
def init_session():
    st.session_state.setdefault("aes_history", [])
    st.session_state.setdefault("aes_latest", None)
    st.session_state.setdefault("manual_question", "")
    st.session_state.setdefault("manual_reference", "")
    st.session_state.setdefault("manual_answer", "")


def clear_manual_fields():
    st.session_state["manual_question"] = ""
    st.session_state["manual_reference"] = ""
    st.session_state["manual_answer"] = ""


def make_result_record(file_name, prediction, characters, mode, error=""):
    return {
        "file_name": file_name,
        "status": "Berhasil" if prediction is not None else "Gagal",
        "prediction": prediction,
        "characters": characters,
        "mode": mode,
        "error": error,
    }


def add_history(records):
    timestamp = datetime.now().strftime("%d-%m-%Y %H:%M")
    for record in records:
        prediction = record.get("prediction")
        st.session_state["aes_history"].insert(
            0,
            {
                "Waktu": timestamp,
                "Metode": record.get("mode", "-"),
                "Dokumen": record.get("file_name", "-"),
                "Status": record.get("status", "-"),
                "Skor": (
                    prediction["total_category_score"]
                    if prediction is not None
                    else None
                ),
            },
        )
    st.session_state["aes_history"] = st.session_state["aes_history"][:100]


def result_summary_dataframe(records):
    rows = []
    for record in records:
        prediction = record.get("prediction")
        row = {
            "Dokumen": record["file_name"],
            "Status": record["status"],
            "Isi": None,
            "Organisasi": None,
            "Kebahasaan": None,
            "Mekanik": None,
            "Total skor": None,
            "Maksimum": 10,
        }
        if prediction:
            for trait in prediction["traits"]:
                label = TRAIT_LABELS.get(trait["trait"], trait["trait"].capitalize())
                row[label] = trait["category_score"]
            row["Total skor"] = prediction["total_category_score"]
        rows.append(row)
    return pd.DataFrame(rows)


def build_excel_report(records):
    summary_rows = []
    detail_rows = []

    for record in records:
        prediction = record.get("prediction")
        summary = {
            "Nama file": record["file_name"],
            "Metode": record.get("mode", "-"),
            "Status": record["status"],
            "Jumlah karakter": record.get("characters"),
            "Skor isi": None,
            "Skor organisasi": None,
            "Skor kebahasaan": None,
            "Skor mekanik": None,
            "Jumlah skor": None,
            "Skor maksimum": 10,
            "Keterangan": record.get("error", ""),
        }

        if prediction:
            for trait in prediction["traits"]:
                key = {
                    "isi": "Skor isi",
                    "organisasi": "Skor organisasi",
                    "kebahasaan": "Skor kebahasaan",
                    "mekanik": "Skor mekanik",
                }.get(trait["trait"])
                if key:
                    summary[key] = trait["category_score"]

                detail_rows.append(
                    {
                        "Nama file": record["file_name"],
                        "Aspek": TRAIT_LABELS.get(
                            trait["trait"], trait["trait"].capitalize()
                        ),
                        "Prediksi kontinu": round(trait["continuous_score"], 4),
                        "Skor kategori": trait["category_score"],
                        "Skor minimum": trait["minimum"],
                        "Skor maksimum": trait["maximum"],
                    }
                )

            summary["Jumlah skor"] = prediction["total_category_score"]

        summary_rows.append(summary)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame(summary_rows).to_excel(
            writer, index=False, sheet_name="Ringkasan"
        )
        pd.DataFrame(
            detail_rows,
            columns=[
                "Nama file",
                "Aspek",
                "Prediksi kontinu",
                "Skor kategori",
                "Skor minimum",
                "Skor maksimum",
            ],
        ).to_excel(writer, index=False, sheet_name="Rincian Skor")
    output.seek(0)
    return output.getvalue()


def score_uploaded_batch(scorer, question_text, reference_text, student_files):
    records = []
    total = len(student_files)
    progress = st.progress(0, text="Menyiapkan dokumen…")
    status_line = st.empty()

    for index, uploaded in enumerate(student_files, start=1):
        status_line.write(f"Memproses {index} dari {total}: **{uploaded.name}**")
        try:
            answer_text = extract_document(uploaded)
            prediction = scorer.predict(
                question_text, reference_text, answer_text
            )
            records.append(
                make_result_record(
                    uploaded.name,
                    prediction,
                    len(answer_text),
                    "Upload file",
                )
            )
        except Exception as exc:
            records.append(
                make_result_record(
                    uploaded.name,
                    None,
                    None,
                    "Upload file",
                    error=str(exc),
                )
            )
        progress.progress(index / total, text=f"Selesai {index} dari {total}")

    progress.empty()
    status_line.empty()
    return records


def render_single_result(record):
    prediction = record["prediction"]
    if not prediction:
        st.error(record.get("error", "Penilaian gagal."))
        return

    total_score = prediction["total_category_score"]
    maximum_total = prediction["maximum_total"]
    st.markdown(
        f"""
        <div class="aes-total-card">
            <div class="aes-total-top">
                <div>
                    <div class="aes-total-label">Jumlah skor</div>
                    <div class="aes-total-note">Hasil prediksi model S3 Residual LMF</div>
                </div>
                <div class="aes-total-score">{total_score}<small> / {maximum_total}</small></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    icon_map = {
        "isi": "✦",
        "organisasi": "▤",
        "kebahasaan": "Aa",
        "mekanik": "✓",
    }
    cards = []
    detail_rows = []

    for trait in prediction["traits"]:
        trait_key = trait["trait"].lower()
        label = TRAIT_LABELS.get(trait_key, trait["trait"].capitalize())
        category_score = float(trait["category_score"])
        maximum = max(1.0, float(trait["maximum"]))
        minimum = float(trait["minimum"])
        continuous = float(trait["continuous_score"])
        percentage = min(100.0, max(0.0, category_score / maximum * 100.0))
        icon = icon_map.get(trait_key, "•")

        cards.append(
            f"""
            <div class="aes-score-card">
                <div class="aes-score-card-top">
                    <span class="aes-score-label">{label}</span>
                    <span class="aes-score-label">{icon}</span>
                </div>
                <div class="aes-score-value">
                    {trait["category_score"]}<small> / {trait["maximum"]}</small>
                </div>
                <div class="aes-score-track">
                    <span style="width: {percentage:.1f}%"></span>
                </div>
                <div class="aes-score-foot">
                    <span>Prediksi kontinu</span>
                    <span>{continuous:.4f}</span>
                </div>
            </div>
            """
        )
        detail_rows.append(
            f"""
            <tr>
                <td>{label}</td>
                <td>{continuous:.4f}</td>
                <td>{trait["minimum"]}–{trait["maximum"]}</td>
            </tr>
            """
        )

    st.markdown(
        '<div class="aes-score-grid">' + "".join(cards) + "</div>",
        unsafe_allow_html=True,
    )

    with st.expander("Lihat rincian prediksi model"):
        st.markdown(
            """
            <table class="aes-detail-table">
                <thead>
                    <tr>
                        <th>Aspek</th>
                        <th>Prediksi kontinu</th>
                        <th>Rentang</th>
                    </tr>
                </thead>
                <tbody>
            """
            + "".join(detail_rows)
            + """
                </tbody>
            </table>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "Skor kategori dipilih dari kategori rubrik terdekat setelah "
            "prediksi kontinu dibatasi pada rentang setiap aspek."
        )


def render_results_panel():
    with st.container(border=True):
        st.markdown(
            """
            <div class="aes-result-heading">
                <div class="aes-result-heading-icon">▥</div>
                <div>
                    <div class="aes-result-heading-title">Hasil Penilaian</div>
                    <div class="aes-result-heading-subtitle">
                        Ringkasan hasil dari model S3 Residual LMF
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        latest = st.session_state.get("aes_latest")
        if not latest:
            st.markdown(
                """
                <div class="aes-empty">
                    <div class="aes-empty-art">
                        <div class="aes-empty-halo"></div>
                        <div class="aes-empty-document">
                            <span></span><span></span><span></span><span></span>
                        </div>
                        <div class="aes-empty-chart">▥</div>
                    </div>
                    <div class="aes-empty-title">Belum ada hasil penilaian</div>
                    <div class="aes-empty-copy">
                        Masukkan soal, jawaban acuan, dan jawaban siswa di panel
                        sebelah kiri. Hasil penilaian akan muncul di sini.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        records = latest["records"]
        successful = [record for record in records if record["prediction"] is not None]
        failed = len(records) - len(successful)

        if latest["mode"] == "Input manual":
            if successful:
                st.caption("INPUT MANUAL · 1 JAWABAN")
                render_single_result(successful[0])
            else:
                st.error(records[0].get("error", "Penilaian gagal."))
        else:
            scores = [
                record["prediction"]["total_category_score"]
                for record in successful
            ]
            average_score = sum(scores) / len(scores) if scores else 0
            success_rate = len(successful) / len(records) * 100 if records else 0

            st.markdown(
                f"""
                <div class="aes-batch-stats">
                    <div class="aes-batch-stat">
                        <div class="aes-batch-stat-label">Dokumen</div>
                        <div class="aes-batch-stat-value">{len(records)}</div>
                    </div>
                    <div class="aes-batch-stat">
                        <div class="aes-batch-stat-label">Berhasil</div>
                        <div class="aes-batch-stat-value">{len(successful)}</div>
                    </div>
                    <div class="aes-batch-stat">
                        <div class="aes-batch-stat-label">Gagal</div>
                        <div class="aes-batch-stat-value">{failed}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if successful:
                st.metric("Rata-rata skor", f"{average_score:.2f} / 10")
                st.caption(f"Tingkat keberhasilan pemrosesan: {success_rate:.0f}%")

            st.markdown("**Hasil per dokumen**")
            for index, record in enumerate(records, start=1):
                prediction = record["prediction"]
                if prediction:
                    expander_label = (
                        f'{index}. {record["file_name"]}  ·  '
                        f'{prediction["total_category_score"]}/10'
                    )
                else:
                    expander_label = f'{index}. {record["file_name"]}  ·  Gagal'

                with st.expander(expander_label):
                    if prediction:
                        render_single_result(record)
                    else:
                        st.error(record.get("error", "Dokumen gagal diproses."))

        excel_data = build_excel_report(records)
        st.download_button(
            "Unduh hasil penilaian (Excel)",
            data=excel_data,
            file_name="hasil_penilaian_AES.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key="download_latest_results",
        )


# ---------------------------------------------------------------------
# Sidebar and navigation
# ---------------------------------------------------------------------
init_session()


def go_to_assessment():
    st.session_state["aes_page"] = "Penilaian Esai"


def set_page(target):
    st.session_state["aes_page"] = target


st.session_state.setdefault("aes_page", "Penilaian Esai")

with st.sidebar:
    st.markdown(
        """
        <div class="aes-brand">
            <div class="aes-brand-mark">AES</div>
            <div>
                <div class="aes-brand-name">AES Workspace</div>
                <div class="aes-brand-sub">Automated Essay Scoring</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown(
        '<div style="color:#71817B;font-size:.72rem;font-weight:750;'
        'letter-spacing:.1em;margin:5px 0 9px;">MENU</div>',
        unsafe_allow_html=True,
    )
    page = st.session_state["aes_page"]
    nav_items = [
        ("Dashboard", "⌂", "nav_dashboard"),
        ("Penilaian Esai", "✎", "nav_assessment"),
        ("Riwayat Penilaian", "◷", "nav_history"),
        ("Informasi Model", "⬡", "nav_model"),
    ]
    for label, symbol, key in nav_items:
        st.button(
            f"{symbol}   {label}",
            key=key,
            type="primary" if page == label else "secondary",
            use_container_width=True,
            on_click=set_page,
            args=(label,),
        )
    page = st.session_state["aes_page"]
    st.divider()
    st.markdown("**Model yang digunakan**")
    st.markdown("S3 Residual LMF")
    st.caption("Indonesian RoBERTa · BGE-M3")
    st.divider()
    st.caption(
        "Gunakan kode atau nama file anonim. Hindari memasukkan nama lengkap, "
        "NISN, atau identitas pribadi siswa."
    )


# ---------------------------------------------------------------------
# Shared page header
# ---------------------------------------------------------------------
def render_page_header(title, subtitle):
    left, right = st.columns([4.2, 1.8], vertical_alignment="center")
    with left:
        st.markdown(
            '<div class="aes-eyebrow">AES WORKSPACE</div>',
            unsafe_allow_html=True,
        )
        st.title(title)
        st.markdown(
            f'<div class="aes-subtitle">{subtitle}</div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="aes-model-badge">
                <div class="aes-model-title">⬡ &nbsp; S3 Residual LMF</div>
                <div class="aes-model-caption">
                    Indonesian RoBERTa &nbsp;·&nbsp; BGE-M3
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.write("")


# ---------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------
if page == "Dashboard":
    render_page_header(
        "Dashboard",
        "Ruang kerja penilaian esai otomatis untuk membantu proses evaluasi secara konsisten.",
    )

    history = st.session_state["aes_history"]
    successful_scores = [
        item["Skor"]
        for item in history
        if item["Status"] == "Berhasil" and item["Skor"] is not None
    ]

    metric_cols = st.columns(3)
    metric_cols[0].metric("Penilaian dalam sesi ini", len(history))
    metric_cols[1].metric("Berhasil dinilai", len(successful_scores))
    metric_cols[2].metric(
        "Rata-rata skor",
        f"{sum(successful_scores) / len(successful_scores):.2f} / 10"
        if successful_scores
        else "—",
    )

    st.write("")
    st.markdown("### Mulai penilaian")
    card_cols = st.columns(2)
    with card_cols[0]:
        with st.container(border=True):
            st.markdown("#### ✍️ Input manual")
            st.caption(
                "Masukkan soal, jawaban acuan, dan jawaban siswa secara langsung."
            )
            st.button(
                "Buka input manual",
                type="primary",
                use_container_width=True,
                key="dashboard_manual",
                on_click=go_to_assessment,
            )
    with card_cols[1]:
        with st.container(border=True):
            st.markdown("#### 📄 Upload file")
            st.caption(
                "Unggah dokumen soal, jawaban acuan, dan beberapa jawaban siswa."
            )
            st.button(
                "Buka upload file",
                use_container_width=True,
                key="dashboard_upload",
                on_click=go_to_assessment,
            )

    if history:
        st.write("")
        st.markdown("### Aktivitas terbaru")
        st.dataframe(
            pd.DataFrame(history[:8]),
            hide_index=True,
            use_container_width=True,
        )


# ---------------------------------------------------------------------
# Essay assessment: manual and file upload modes
# ---------------------------------------------------------------------
elif page == "Penilaian Esai":
    render_page_header(
        "Penilaian Esai",
        "Pilih cara memasukkan jawaban. Gunakan input manual untuk satu esai atau upload file untuk menilai beberapa dokumen sekaligus.",
    )

    input_col, result_col = st.columns([1.08, 0.92], gap="large")

    with input_col:
        with st.container(border=True):
            st.markdown(
                '<div class="aes-section-title">Input Penilaian</div>'
                '<div class="aes-section-caption">Pilih metode input dan masukkan data penilaian.</div>',
                unsafe_allow_html=True,
            )
            st.write("")
            manual_tab, upload_tab = st.tabs(
                ["✍️ Input Manual", "⇧ Upload File"]
            )

            with manual_tab:
                st.write("")
                question = st.text_area(
                    "Soal",
                    height=105,
                    placeholder="Masukkan pertanyaan atau instruksi soal…",
                    key="manual_question",
                )
                reference = st.text_area(
                    "Kunci jawaban / jawaban acuan",
                    height=125,
                    placeholder="Masukkan jawaban acuan yang digunakan untuk soal ini…",
                    key="manual_reference",
                )
                answer = st.text_area(
                    "Jawaban siswa",
                    height=165,
                    placeholder="Masukkan jawaban siswa yang akan dinilai…",
                    key="manual_answer",
                )

                clear_col, submit_col = st.columns([1, 1.5])
                with clear_col:
                    st.button(
                        "Bersihkan",
                        type="secondary",
                        use_container_width=True,
                        on_click=clear_manual_fields,
                        key="clear_manual",
                    )
                with submit_col:
                    manual_submit = st.button(
                        "Nilai jawaban",
                        type="primary",
                        use_container_width=True,
                        key="score_manual",
                    )

                if manual_submit:
                    if not all(
                        value.strip()
                        for value in (question, reference, answer)
                    ):
                        st.warning(
                            "Soal, kunci jawaban, dan jawaban siswa wajib diisi."
                        )
                    else:
                        hf_repo_id = get_setting(
                            "HF_REPO_ID", "Mahasena/AES-LMF"
                        )
                        hf_token = get_setting("HF_TOKEN")
                        if not hf_token:
                            st.error(
                                "HF_TOKEN belum diatur pada App settings → Secrets."
                            )
                        else:
                            try:
                                with st.spinner(
                                    "Memuat model dan menilai jawaban…"
                                ):
                                    scorer = get_scorer(hf_repo_id, hf_token)
                                    prediction = scorer.predict(
                                        question, reference, answer
                                    )
                                record = make_result_record(
                                    "Input manual",
                                    prediction,
                                    len(answer),
                                    "Input manual",
                                )
                                st.session_state["aes_latest"] = {
                                    "mode": "Input manual",
                                    "records": [record],
                                }
                                add_history([record])
                                st.success("Penilaian berhasil diselesaikan.")
                            except Exception as exc:
                                st.error("Penilaian gagal dijalankan.")
                                with st.expander("Detail teknis"):
                                    st.code(str(exc))

            with upload_tab:
                st.write("")
                st.markdown("**1. Dokumen soal dan jawaban acuan**")
                question_file_col, reference_file_col = st.columns(2)

                with question_file_col:
                    question_file = st.file_uploader(
                        "File soal",
                        type=SUPPORTED_TYPES,
                        accept_multiple_files=False,
                        help="Satu file PDF, DOCX, atau TXT. Maksimal 20 MB.",
                        key="question_document",
                    )
                    if question_file:
                        st.caption(
                            f"✓ {question_file.name} · {question_file.size / 1024:.0f} KB"
                        )

                with reference_file_col:
                    reference_file = st.file_uploader(
                        "File kunci jawaban",
                        type=SUPPORTED_TYPES,
                        accept_multiple_files=False,
                        help="Satu file PDF, DOCX, atau TXT. Maksimal 20 MB.",
                        key="reference_document",
                    )
                    if reference_file:
                        st.caption(
                            f"✓ {reference_file.name} · {reference_file.size / 1024:.0f} KB"
                        )

                st.write("")
                st.markdown("**2. Dokumen jawaban siswa**")
                student_files = st.file_uploader(
                    "Unggah satu atau beberapa file jawaban",
                    type=SUPPORTED_TYPES,
                    accept_multiple_files=True,
                    help=(
                        "Pilih beberapa dokumen sekaligus. Maksimal 20 MB per file "
                        "dan 100 MB untuk seluruh dokumen."
                    ),
                    key="student_documents",
                )

                if student_files:
                    student_total = sum(f.size for f in student_files)
                    st.caption(
                        f"{len(student_files)} dokumen dipilih · "
                        f"{student_total / (1024 * 1024):.2f} MB"
                    )
                    with st.expander("Lihat daftar dokumen", expanded=True):
                        for number, uploaded in enumerate(
                            student_files, start=1
                        ):
                            st.write(
                                f"{number}. {uploaded.name} "
                                f"({uploaded.size / 1024:.0f} KB)"
                            )

                all_files = [
                    f
                    for f in [
                        question_file,
                        reference_file,
                        *(student_files or []),
                    ]
                    if f is not None
                ]
                oversized = [
                    f.name for f in all_files if f.size > MAX_FILE_BYTES
                ]
                total_size = sum(f.size for f in all_files)
                too_large_total = total_size > MAX_BATCH_BYTES

                if oversized:
                    st.error(
                        "File melebihi batas 20 MB: "
                        + ", ".join(oversized)
                    )
                if too_large_total:
                    st.error("Total ukuran dokumen melebihi batas 100 MB.")

                can_process = (
                    question_file is not None
                    and reference_file is not None
                    and bool(student_files)
                    and not oversized
                    and not too_large_total
                )

                st.markdown(
                    '<div class="aes-drop-note">Format: PDF digital, DOCX, TXT. '
                    'PDF hasil scan/foto belum didukung karena OCR belum tersedia.</div>',
                    unsafe_allow_html=True,
                )
                st.write("")
                process_files = st.button(
                    "Proses seluruh dokumen",
                    type="primary",
                    use_container_width=True,
                    disabled=not can_process,
                    key="process_uploaded_files",
                )

                if process_files:
                    hf_repo_id = get_setting(
                        "HF_REPO_ID", "Mahasena/AES-LMF"
                    )
                    hf_token = get_setting("HF_TOKEN")
                    if not hf_token:
                        st.error(
                            "HF_TOKEN belum diatur pada App settings → Secrets."
                        )
                    else:
                        try:
                            with st.spinner(
                                "Membaca dokumen soal dan jawaban acuan…"
                            ):
                                question_text = extract_document(question_file)
                                reference_text = extract_document(reference_file)

                            if len(question_text.strip()) < 5:
                                raise ValueError(
                                    "Teks soal terlalu pendek atau tidak terbaca."
                                )
                            if len(reference_text.strip()) < 5:
                                raise ValueError(
                                    "Teks jawaban acuan terlalu pendek atau tidak terbaca."
                                )

                            scorer = get_scorer(hf_repo_id, hf_token)
                            records = score_uploaded_batch(
                                scorer,
                                question_text,
                                reference_text,
                                student_files,
                            )
                            st.session_state["aes_latest"] = {
                                "mode": "Upload file",
                                "records": records,
                            }
                            add_history(records)
                            good = sum(
                                r["prediction"] is not None for r in records
                            )
                            st.success(
                                f"Pemrosesan selesai: {good} dari {len(records)} "
                                "dokumen berhasil dinilai."
                            )
                        except Exception as exc:
                            st.error(
                                "Dokumen soal atau jawaban acuan gagal diproses."
                            )
                            with st.expander("Detail teknis"):
                                st.code(str(exc))

    with result_col:
        render_results_panel()

    st.write("")
    st.markdown(
        '<div class="aes-footnote">Hasil merupakan estimasi model dan perlu '
        'ditinjau pendidik. Gunakan identitas anonim. File diproses dalam sesi '
        'aplikasi dan tidak disimpan sebagai arsip permanen oleh aplikasi.</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# Assessment history (current session only)
# ---------------------------------------------------------------------
elif page == "Riwayat Penilaian":
    render_page_header(
        "Riwayat Penilaian",
        "Daftar hasil penilaian yang tercatat selama sesi aplikasi ini.",
    )
    history = st.session_state["aes_history"]
    if history:
        st.dataframe(
            pd.DataFrame(history),
            hide_index=True,
            use_container_width=True,
        )
        history_buffer = io.BytesIO()
        with pd.ExcelWriter(history_buffer, engine="openpyxl") as writer:
            pd.DataFrame(history).to_excel(
                writer, index=False, sheet_name="Riwayat"
            )
        history_buffer.seek(0)
        st.download_button(
            "Unduh riwayat (Excel)",
            data=history_buffer.getvalue(),
            file_name="riwayat_penilaian_AES.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        st.caption(
            "Catatan riwayat ini hanya tersimpan sementara di sesi aplikasi. "
            "Riwayat akan hilang ketika sesi berakhir atau aplikasi dimulai ulang."
        )
    else:
        st.info("Belum ada penilaian pada sesi ini.")


# ---------------------------------------------------------------------
# Model information
# ---------------------------------------------------------------------
elif page == "Informasi Model":
    render_page_header(
        "Informasi Model",
        "Ringkasan model, encoder, dan rubrik yang digunakan oleh aplikasi.",
    )

    with st.container(border=True):
        st.markdown("### S3 Residual LMF")
        st.write(
            "Model penilaian esai otomatis yang menggabungkan representasi "
            "Indonesian RoBERTa dan BGE-M3 melalui arsitektur residual low-rank fusion."
        )
        info_cols = st.columns(2)
        info_cols[0].metric("Encoder pertama", "Indonesian RoBERTa")
        info_cols[1].metric("Encoder kedua", "BGE-M3")

    st.write("")
    st.markdown("### Rubrik penilaian")
    rubric = pd.DataFrame(
        [
            {"Aspek": "Isi", "Skor minimum": 0, "Skor maksimum": 4},
            {"Aspek": "Organisasi", "Skor minimum": 0, "Skor maksimum": 2},
            {"Aspek": "Kebahasaan", "Skor minimum": 0, "Skor maksimum": 2},
            {"Aspek": "Mekanik", "Skor minimum": 0, "Skor maksimum": 2},
        ]
    )
    st.dataframe(rubric, hide_index=True, use_container_width=True)
    st.info(
        "Skor akhir merupakan penjumlahan empat skor kategori dengan nilai "
        "maksimum 10. Hasil prediksi tetap perlu ditinjau oleh pendidik."
    )
