# Aplikasi AES — S3 Residual LMF

Streamlit app for the S3-only Automated Essay Scoring model.

## Model source

Private Hugging Face repository: \`Mahasena/AES-LMF\`.

Required files in the model repository:
- \`model_final_refit.pt\`
- \`configuration.json\`
- \`complete.json\`

The app downloads the checkpoint and metadata at runtime. Encoder weights are loaded from the exact Hugging Face model revisions pinned in \`configuration.json\`.

## Run locally

Python 3.10–3.12 is recommended.

\`\`\`bash
pip install -r requirements.txt
streamlit run app.py
\`\`\`

Create \`.streamlit/secrets.toml\` locally (do not commit it):

\`\`\`toml
HF_REPO_ID = "Mahasena/AES-LMF"
HF_TOKEN = "hf_your_read_token"
\`\`\`

On Streamlit Community Cloud, add the same values under App settings → Secrets.

## Inputs

1. Question
2. Reference answer
3. Student answer

The rubric descriptions are retained in model configuration as display/evaluation context; rubric text is not passed as an encoder input.

## Outputs

Four independent continuous model predictions, converted to the nearest valid rubric category after clipping to the valid range:
- Isi: 0–4
- Organisasi: 0–2
- Kebahasaan: 0–2
- Mekanik: 0–2

The total is the sum of the four category scores.

## Important

This is an initial deployment prototype. Validate numerical parity against the original Colab notebook using approved, anonymized test cases before using it for real assessment. The app does not persist student submissions.
