import math
import os

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")
os.environ.setdefault("USE_TORCH", "1")


def configure_text_only_transformers():
    """Match the research notebook's PyTorch-only Transformers setup."""
    from transformers.utils import import_utils

    if not hasattr(import_utils, "_torchvision_available"):
        raise RuntimeError(
            "Transformers version is incompatible with the validated AES setup."
        )
    import_utils._torchvision_available = False


configure_text_only_transformers()

from transformers import AutoModel, AutoTokenizer
from huggingface_hub import hf_hub_download
import torch
from torch import nn

TRAITS = (
    ("isi", "Skor_Isi", 0, 4),
    ("organisasi", "Skor_Organisasi", 0, 2),
    ("kebahasaan", "Skor_Tata_Bahasa", 0, 2),
    ("mekanik", "Skor_Mekanik", 0, 2),
)


class ScalarMix(nn.Module):
    def __init__(self, number_of_layers=4, gamma_initial=1.0):
        super().__init__()
        if type(number_of_layers) is not int or number_of_layers < 1:
            raise ValueError("Scalar Mix layer count must be a positive integer.")
        self.number_of_layers = number_of_layers
        self.logits = nn.Parameter(torch.zeros(number_of_layers))
        self.gamma = nn.Parameter(torch.full((1,), float(gamma_initial)))
        self.capture_stats = False

    def weights(self):
        return torch.softmax(self.logits, dim=0)

    def forward(self, hidden_states, attention_mask=None):
        if hidden_states is None or len(hidden_states) - 1 < self.number_of_layers:
            raise ValueError("Encoder does not expose enough hidden layers for Scalar Mix.")
        selected = hidden_states[-self.number_of_layers :]
        if any(value.shape != selected[0].shape for value in selected):
            raise ValueError("Scalar Mix hidden-state shapes do not match.")
        weights = self.weights().to(dtype=selected[0].dtype)
        mixed = torch.zeros_like(selected[0])
        for weight, value in zip(weights, selected):
            mixed = mixed + weight * value
        return self.gamma.to(dtype=mixed.dtype) * mixed


class LayerTokenPooling(nn.Module):
    """Per-trait ScalarMix and question-conditioned attention pooling."""

    def __init__(self, width, cfg):
        super().__init__()
        self.scalar_mix = nn.ModuleDict(
            {
                name: ScalarMix(
                    cfg["scalar_mix_layers"], cfg["scalar_mix_gamma_initial"]
                )
                for name, *_ in TRAITS
            }
        )
        self.queries = nn.ModuleDict(
            {name: nn.Linear(width, 64, bias=False) for name, *_ in TRAITS}
        )
        self.key = nn.Linear(width, 64, bias=False)

    def forward(self, hidden_states, question_mask, answer_mask, attention_mask):
        cls, contexts = [], []
        has_answer = answer_mask.any(dim=1)
        safe_mask = answer_mask.clone()
        first_valid = attention_mask.long().argmax(dim=1)
        safe_mask[~has_answer, first_valid[~has_answer]] = True

        for name, *_ in TRAITS:
            hidden = self.scalar_mix[name](hidden_states, attention_mask)
            prompt = (hidden * question_mask.unsqueeze(-1)).sum(1) / question_mask.sum(
                1, keepdim=True
            ).clamp_min(1)
            query = self.queries[name](prompt).unsqueeze(1)
            keys = self.key(hidden)
            logits = query.float() @ keys.float().transpose(1, 2) / 8.0
            weights = logits.masked_fill(
                ~safe_mask[:, None, :], float("-inf")
            ).softmax(-1)
            context = (weights.to(hidden.dtype) @ hidden).squeeze(1)
            contexts.append(context * has_answer[:, None].to(context.dtype))
            cls.append(
                hidden[torch.arange(len(hidden), device=hidden.device), first_valid]
            )

        return torch.stack(cls, dim=1), torch.stack(contexts, dim=1)


class ResidualLowRankFusion(nn.Module):
    """Concatenation plus the trained rank-4 residual low-rank interaction."""

    def __init__(self, rank=4, dropout=0.30):
        super().__init__()
        self.bge_factor = nn.Parameter(torch.empty(rank, 257, 1024))
        self.roberta_factor = nn.Parameter(torch.empty(rank, 769, 1024))
        self.rank_weights = nn.Parameter(torch.empty(rank))
        self.bias = nn.Parameter(torch.zeros(1024))
        self.alpha = nn.Parameter(torch.tensor(0.0))
        self.dropout = nn.Dropout(dropout)
        for k in range(rank):
            nn.init.xavier_normal_(self.bge_factor[k])
            nn.init.xavier_normal_(self.roberta_factor[k])
        nn.init.normal_(self.rank_weights, std=rank**-0.5)

    def forward(self, roberta, bge):
        base = torch.cat([roberta, bge], dim=-1)
        ones = torch.ones_like(bge[..., :1])
        b = torch.cat([bge, ones], dim=-1)
        r = torch.cat([roberta, ones], dim=-1)
        with torch.autocast(device_type=base.device.type, enabled=False):
            fb = torch.einsum(
                "...i,kio->...ko", b.float(), self.bge_factor.float()
            )
            fr = torch.einsum(
                "...i,kio->...ko", r.float(), self.roberta_factor.float()
            )
            interaction = (
                (fb * fr) * self.rank_weights.float()[:, None]
            ).sum(dim=-2) + self.bias.float()
            interaction = torch.nn.functional.normalize(
                interaction, dim=-1
            ) * math.sqrt(1024)
        return base + self.alpha * self.dropout(interaction.to(base.dtype))


class CommonAttentionModel(nn.Module):
    """The S3 architecture used by the final Kode 2 checkpoint."""

    def __init__(self, roberta, cfg):
        super().__init__()
        self.roberta = roberta
        self.scenario = cfg["scenario"]
        width = 768 if self.scenario == "S1" else 1024

        if self.scenario != "S2":
            self.roberta_pooling = LayerTokenPooling(768, cfg)
            self.roberta_norm = nn.LayerNorm(768)
        if self.scenario != "S1":
            self.bge_pooling = LayerTokenPooling(1024, cfg)
        if self.scenario == "S2":
            self.bge_norm = nn.LayerNorm(1024)
        if self.scenario == "S3":
            self.projection = nn.Sequential(
                nn.Linear(1024, 256), nn.LayerNorm(256)
            )

        self.trait_heads = nn.ModuleDict(
            {
                name: nn.Sequential(
                    nn.Linear(width, 256),
                    nn.GELU(),
                    nn.Dropout(cfg["simple_dropout"]),
                    nn.Linear(256, 1),
                )
                for name, *_ in TRAITS
            }
        )
        self.prompt_residual = nn.Linear(width, 256, bias=False)
        self.trait_residual = nn.Linear(256, 256, bias=False)
        nn.init.zeros_(self.prompt_residual.weight)
        nn.init.zeros_(self.trait_residual.weight)

        if self.scenario == "S3" and int(cfg["architecture_variant"]) == 2:
            with torch.random.fork_rng(devices=[]):
                self.fusion = ResidualLowRankFusion(
                    cfg["lmf_rank"], cfg["lmf_dropout"]
                )

    def forward(self, roberta_parts=None, bge_parts=None):
        if self.scenario == "S1":
            cls, context = roberta_parts
            features = self.roberta_norm(cls)
        elif self.scenario == "S2":
            cls, context = bge_parts
            features = self.bge_norm(torch.nn.functional.normalize(cls, dim=-1))
        else:
            rcls, rcontext = roberta_parts
            bcls, bcontext = bge_parts
            r = self.roberta_norm(rcls)
            b = self.projection(torch.nn.functional.normalize(bcls, dim=-1))
            bc = self.projection(bcontext)
            if hasattr(self, "fusion"):
                features = self.fusion(r, b)
                context = self.fusion(rcontext, bc)
            else:
                features = torch.cat([r, b], dim=-1)
                context = torch.cat([rcontext, bc], dim=-1)

        states = []
        for i, (name, *_) in enumerate(TRAITS):
            linear, activation, dropout, _ = self.trait_heads[name]
            states.append(
                dropout(
                    activation(
                        linear(features[:, i])
                        + self.prompt_residual(context[:, i])
                    )
                )
            )

        hidden = torch.stack(states, dim=1)
        logits = hidden.float() @ hidden.float().transpose(1, 2) / math.sqrt(256)
        diagonal = torch.eye(4, dtype=torch.bool, device=hidden.device)
        weights = logits.masked_fill(diagonal, float("-inf")).softmax(-1)
        updated = hidden + self.trait_residual(weights.to(hidden.dtype) @ hidden)

        return torch.cat(
            [
                self.trait_heads[name][3](updated[:, i])
                for i, (name, *_) in enumerate(TRAITS)
            ],
            dim=1,
        )


def load_encoder(cfg, role):
    spec = cfg[role]
    result = AutoModel.from_pretrained(
        spec["checkpoint"],
        revision=spec["revision"],
        add_pooling_layer=False,
    )
    expected = 768 if role == "roberta" else 1024
    if result.config.hidden_size != expected:
        raise ValueError(
            f"{role}: expected hidden size {expected}, got {result.config.hidden_size}."
        )
    result.requires_grad_(role == "roberta")
    return result


def load_tokenizer(cfg, role):
    options = {}
    if role == "bge":
        options = {
            "tokenizer_file": hf_hub_download(
                cfg[role]["checkpoint"],
                "tokenizer.json",
                revision=cfg[role]["revision"],
            ),
            "from_slow": False,
        }
    result = AutoTokenizer.from_pretrained(
        cfg[role]["checkpoint"],
        revision=cfg[role]["revision"],
        use_fast=True,
        **options,
    )
    if not result.is_fast:
        raise ValueError("AES inference requires a fast tokenizer with offsets.")
    return result


def build_s3_model(cfg):
    if cfg.get("scenario") != "S3":
        raise ValueError("This application only supports scenario S3.")
    if cfg.get("s3_fusion") != "concat_plus_residual_lmf":
        raise ValueError("Unexpected S3 fusion configuration.")
    if int(cfg.get("architecture_variant", -1)) != 2:
        raise ValueError("Unexpected S3 architecture variant.")
    roberta = load_encoder(cfg, "roberta")
    return CommonAttentionModel(roberta, cfg)
