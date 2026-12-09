import hashlib
import json
import math
import unicodedata
from pathlib import Path

import numpy as np
import torch
from huggingface_hub import hf_hub_download

from model import TRAITS, build_s3_model, load_encoder, load_tokenizer

# This must match CODE_SHA256 in the validated Kode 2 research script.
CODE_SHA256 = "fa7f6245b26e59627a7bd6f0bbf1add77fd4c47fd231709d256f0e4968a88b98"
JOINT_MIN = np.zeros(4, dtype=np.float32)
JOINT_SPAN = np.array([4, 2, 2, 2], dtype=np.float32)


def digest(path):
    checksum = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def clean(text):
    text = unicodedata.normalize("NFC", text).replace("\\r\\n", "\\n").replace("\\r", "\\n")
    return "".join(
        c for c in text if c in "\\n\\t" or unicodedata.category(c) != "Cc"
    )


def pair_content_windows(text, context, tokenizer, maximum=512, overlap=128, cfg=None):
    if cfg is None or cfg.get("input_format") != "single_sequence":
        raise ValueError("The S3 model requires single_sequence input.")
    if not isinstance(context, (tuple, list)) or len(context) != 2:
        raise ValueError("Context must contain the question and reference answer.")

    sections = [
        ("question", "Soal:\\n", context[0]),
        ("reference", "\\nKunci jawaban:\\n", context[1]),
        ("answer", "\\nJawaban siswa:\\n", text),
    ]
    tags = {"question": -11, "reference": -12, "rubric": -13, "answer": -14}
    for name, _, content in sections:
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Required text is empty: " + name)

    pieces, ranges, position = [], [], 0
    for name, prefix, content in sections:
        value = prefix + content
        pieces.append(value)
        ranges.append((position, position + len(value), tags[name]))
        position += len(value)
    combined = "".join(pieces)

    encoded = tokenizer(
        combined,
        add_special_tokens=False,
        truncation=False,
        return_offsets_mapping=True,
    )
    ids = list(encoded["input_ids"])
    offsets = list(encoded["offset_mapping"])
    if not ids or len(ids) != len(offsets):
        raise ValueError("Combined input tokenization is invalid.")

    fields = []
    for start, end in offsets:
        if not 0 <= start <= end <= len(combined):
            raise ValueError("Tokenizer returned an invalid offset.")
        anchor = min(start, len(combined) - 1)
        match = [
            tag
            for lo, hi, tag in ranges
            if anchor < hi and max(end, anchor + 1) > lo
        ]
        if not match:
            raise ValueError("A token could not be mapped to an input section.")
        fields.append(match[-1])

    special_tokens = len(tokenizer.build_inputs_with_special_tokens([]))
    capacity = maximum - special_tokens
    if not 0 <= overlap < capacity:
        raise ValueError("Window overlap must be smaller than window capacity.")

    starts = [0]
    while starts[-1] + capacity < len(ids):
        starts.append(starts[-1] + capacity - overlap)

    chunks, segments, answer_positions, question_positions = [], [], [], []
    covered = np.zeros(len(ids), dtype=bool)
    names = {tag: name for name, tag in tags.items()}

    for start in starts:
        end = min(start + capacity, len(ids))
        values = tokenizer.build_inputs_with_special_tokens(ids[start:end])
        layout = tokenizer.build_inputs_with_special_tokens(fields[start:end])
        content = [i for i, tag in enumerate(layout) if tag in names]
        if len(values) != len(layout) or len(values) > maximum or len(content) != end - start:
            raise ValueError("Tokenizer window construction is inconsistent.")
        if [values[i] for i in content] != ids[start:end]:
            raise ValueError("Token IDs changed while constructing windows.")

        chunks.append({"input_ids": values, "attention_mask": [1] * len(values)})
        segments.append([names.get(tag, "special") for tag in layout])
        answer_positions.append(
            [i for i, tag in enumerate(layout) if tag == tags["answer"]]
        )
        question_positions.append(
            [i for i, tag in enumerate(layout) if tag == tags["question"]]
        )
        covered[start:end] = True

    if not covered.all():
        raise ValueError("Some input tokens were not covered by the windows.")

    detail = {
        "segments": segments,
        "answer_positions": answer_positions,
        "question_positions": question_positions,
        "all_tokens_uncovered": int((~covered).sum()),
    }
    return chunks, detail


def pair_batch_windows(texts, contexts, tokenizer, device, maximum, overlap, cfg):
    if len(texts) != len(contexts) or not texts:
        raise ValueError("The number of contexts must match the number of answers.")

    chunks, mapping, details = [], [], []
    for index, (text, context) in enumerate(zip(texts, contexts)):
        values, detail = pair_content_windows(
            text, context, tokenizer, maximum, overlap, cfg
        )
        chunks.extend(values)
        mapping.extend([index] * len(values))
        details.append(detail)

    batch = tokenizer.pad(chunks, padding=True, return_tensors="pt")
    return (
        {key: value.to(device) for key, value in batch.items()},
        torch.tensor(mapping, device=device),
        details,
    )


def student_answer_masks(details, width, padding_side, device):
    questions, answers = [], []
    for detail in details:
        for segment, question, answer in zip(
            detail["segments"],
            detail["question_positions"],
            detail["answer_positions"],
        ):
            offset = width - len(segment) if padding_side == "left" else 0
            question = question or [0]
            questions.append([i - offset in question for i in range(width)])
            answers.append([i - offset in answer for i in range(width)])
    return (
        torch.tensor(questions, dtype=torch.bool, device=device),
        torch.tensor(answers, dtype=torch.bool, device=device),
    )


def mean_by_essay(values, mapping, count):
    sums = values.new_zeros((count, values.shape[-1])).index_add(0, mapping, values)
    counts = values.new_zeros(count).index_add(
        0, mapping, values.new_ones(len(mapping))
    )
    if (counts == 0).any():
        raise ValueError("An essay has no tokenizer window.")
    return sums / counts[:, None]


def category_values(values, low, high):
    values = np.asarray(values, dtype=float)
    categories = np.arange(low, high + 1)
    clipped = np.clip(values, low, high)
    return categories[np.abs(clipped[:, None] - categories).argmin(1)]


class AESInference:
    def __init__(self, model, bge_model, roberta_tokenizer, bge_tokenizer, cfg, device):
        self.model = model.eval()
        self.bge_model = bge_model.eval().requires_grad_(False)
        self.roberta_tokenizer = roberta_tokenizer
        self.bge_tokenizer = bge_tokenizer
        self.cfg = cfg
        self.device = device

    def pooled_role(self, answer, question, reference, role):
        tokenizer = (
            self.roberta_tokenizer if role == "roberta" else self.bge_tokenizer
        )
        maximum = self.cfg[role + "_max_length"]
        overlap = self.cfg[role + "_overlap"]
        windows, mapping, details = pair_batch_windows(
            [answer],
            [(question, reference)],
            tokenizer,
            self.device,
            maximum,
            overlap,
            self.cfg,
        )
        question_mask, answer_mask = student_answer_masks(
            details,
            windows["input_ids"].shape[1],
            tokenizer.padding_side,
            self.device,
        )
        pooling = (
            self.model.roberta_pooling
            if role == "roberta"
            else self.model.bge_pooling
        )
        backbone = self.model.roberta if role == "roberta" else self.bge_model
        batch_size = (
            self.cfg["bge_batch"] if role == "bge" else len(mapping)
        )
        cls_parts, context_parts = [], []

        for start in range(0, len(mapping), batch_size):
            stop = start + batch_size
            chunk = {key: value[start:stop] for key, value in windows.items()}
            with torch.inference_mode():
                encoded = backbone(
                    **chunk, output_hidden_states=True, return_dict=True
                )
                cls, context = pooling(
                    encoded.hidden_states,
                    question_mask[start:stop],
                    answer_mask[start:stop],
                    chunk["attention_mask"],
                )
            cls_parts.append(cls)
            context_parts.append(context)

        cls = torch.cat(cls_parts)
        context = torch.cat(context_parts)
        return tuple(
            torch.stack(
                [
                    mean_by_essay(values[:, i], mapping, 1)
                    for i in range(4)
                ],
                dim=1,
            )
            for values in (cls, context)
        )

    def predict(self, question, reference, answer):
        question, reference, answer = map(clean, (question, reference, answer))
        if not question.strip() or not reference.strip() or not answer.strip():
            raise ValueError("Soal, kunci jawaban, dan jawaban siswa wajib diisi.")

        with torch.inference_mode():
            roberta_parts = self.pooled_role(
                answer, question, reference, "roberta"
            )
            bge_parts = self.pooled_role(
                answer, question, reference, "bge"
            )
            scaled = self.model(
                roberta_parts=roberta_parts,
                bge_parts=bge_parts,
            ).float().cpu().numpy()

        if scaled.shape != (1, 4) or not np.isfinite(scaled).all():
            raise ValueError("The model returned an invalid prediction.")
        continuous = scaled[0] * JOINT_SPAN + JOINT_MIN
        categories = [
            int(category_values([continuous[i]], int(JOINT_MIN[i]), int(JOINT_MIN[i] + JOINT_SPAN[i]))[0])
            for i in range(4)
        ]
        results = []
        for i, (name, _, low, high) in enumerate(TRAITS):
            results.append(
                {
                    "trait": name,
                    "minimum": low,
                    "maximum": high,
                    "continuous_score": float(continuous[i]),
                    "category_score": categories[i],
                }
            )
        return {
            "traits": results,
            "total_category_score": int(sum(categories)),
            "maximum_total": int(JOINT_SPAN.sum()),
        }


def load_aes_inference(repo_id, token):
    if not repo_id or not token:
        raise ValueError("HF_REPO_ID and HF_TOKEN must be configured in Streamlit Secrets.")

    config_path = hf_hub_download(
        repo_id=repo_id, filename="configuration.json", token=token
    )
    marker_path = hf_hub_download(
        repo_id=repo_id, filename="complete.json", token=token
    )
    checkpoint_path = hf_hub_download(
        repo_id=repo_id, filename="model_final_refit.pt", token=token
    )

    with open(config_path, encoding="utf-8") as stream:
        cfg = json.load(stream)
    with open(marker_path, encoding="utf-8") as stream:
        marker = json.load(stream)

    if cfg.get("scenario") != "S3":
        raise ValueError("The Hugging Face repository does not contain S3 config.")
    if cfg.get("inference_weights") != "ema":
        raise ValueError("The config does not specify EMA inference weights.")
    expected_hash = marker.get("files", {}).get("model_final_refit.pt")
    if not expected_hash:
        raise ValueError("complete.json does not contain the checkpoint checksum.")
    actual_hash = digest(checkpoint_path)
    if actual_hash != expected_hash:
        raise ValueError("Checkpoint SHA-256 does not match complete.json.")

    device_setting = cfg.get("device", "auto")
    if device_setting == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("The config requests CUDA, but no CUDA device is available.")
    device = (
        "cuda" if torch.cuda.is_available() else "cpu"
    ) if device_setting == "auto" else device_setting

    payload = torch.load(
        checkpoint_path, map_location="cpu", weights_only=True
    )
    if payload.get("code") != CODE_SHA256:
        raise ValueError("Checkpoint code hash does not match the Kode 2 source.")
    if payload.get("inference_weights") != "ema":
        raise ValueError("Checkpoint is not marked for EMA inference.")

    model = build_s3_model(cfg)
    model.load_state_dict(payload["state_dict"], strict=True)
    model = model.to(device).eval()

    # BGE-M3 is frozen and is intentionally loaded separately from the checkpoint.
    bge_model = load_encoder(cfg, "bge").to(device).eval().requires_grad_(False)
    roberta_tokenizer = load_tokenizer(cfg, "roberta")
    bge_tokenizer = load_tokenizer(cfg, "bge")

    return AESInference(
        model,
        bge_model,
        roberta_tokenizer,
        bge_tokenizer,
        cfg,
        device,
    )
