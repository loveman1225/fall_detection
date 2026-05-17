"""Missing-aware temporal models."""

from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F


class Chomp1d(nn.Module):
    def __init__(self, chomp_size: int) -> None:
        super().__init__()
        self.chomp_size = chomp_size

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.chomp_size == 0:
            return x
        return x[:, :, : -self.chomp_size].contiguous()


class TemporalBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int, kernel_size: int, dilation: int, dropout: float) -> None:
        super().__init__()
        padding = (kernel_size - 1) * dilation
        self.net = nn.Sequential(
            nn.Conv1d(in_channels, out_channels, kernel_size, padding=padding, dilation=dilation),
            Chomp1d(padding),
            nn.BatchNorm1d(out_channels),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Conv1d(out_channels, out_channels, kernel_size, padding=padding, dilation=dilation),
            Chomp1d(padding),
            nn.BatchNorm1d(out_channels),
            nn.ReLU(),
            nn.Dropout(dropout),
        )
        self.downsample = nn.Conv1d(in_channels, out_channels, 1) if in_channels != out_channels else nn.Identity()
        self.activation = nn.ReLU()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.activation(self.net(x) + self.downsample(x))


class MaskedTCNAutoencoderClassifier(nn.Module):
    """TCN encoder with reconstruction and classification heads."""

    def __init__(
        self,
        channels: int = 3,
        num_classes: int = 17,
        hidden_channels: int = 64,
        levels: int = 4,
        kernel_size: int = 5,
        dropout: float = 0.15,
        use_mask: bool = True,
    ) -> None:
        super().__init__()
        self.channels = channels
        self.use_mask = use_mask
        in_channels = channels * (2 if use_mask else 1)
        layers: list[nn.Module] = []
        for level in range(levels):
            layers.append(
                TemporalBlock(
                    in_channels=in_channels if level == 0 else hidden_channels,
                    out_channels=hidden_channels,
                    kernel_size=kernel_size,
                    dilation=2**level,
                    dropout=dropout,
                )
            )
        self.encoder = nn.Sequential(*layers)
        self.reconstruction_head = nn.Conv1d(hidden_channels, channels, kernel_size=1)
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool1d(1),
            nn.Flatten(),
            nn.LayerNorm(hidden_channels),
            nn.Linear(hidden_channels, num_classes),
        )

    def forward(self, x_missing: torch.Tensor, mask: torch.Tensor | None = None) -> dict[str, torch.Tensor]:
        if self.use_mask:
            if mask is None:
                mask = torch.ones_like(x_missing)
            x_in = torch.cat([x_missing, mask], dim=-1)
        else:
            x_in = x_missing
        x_in = x_in.transpose(1, 2)
        features = self.encoder(x_in)
        reconstruction = self.reconstruction_head(features).transpose(1, 2)
        logits = self.classifier(features)
        return {"logits": logits, "reconstruction": reconstruction}


class ConfidenceGuidedTCNClassifier(nn.Module):
    """TCN imputer/classifier with a compact confidence bridge."""

    def __init__(
        self,
        channels: int = 3,
        num_classes: int = 17,
        hidden_channels: int = 64,
        levels: int = 4,
        kernel_size: int = 5,
        dropout: float = 0.15,
        confidence_prior_kernel: int = 9,
        use_confidence_summary: bool = True,
    ) -> None:
        super().__init__()
        self.channels = channels
        self.confidence_prior_kernel = confidence_prior_kernel
        self.use_confidence_summary = use_confidence_summary
        imputer_in_channels = channels * 3
        self.confidence_head = nn.Sequential(
            nn.Conv1d(imputer_in_channels, hidden_channels, kernel_size=1),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Conv1d(hidden_channels, channels, kernel_size=1),
            nn.Sigmoid(),
        )
        self.imputer_encoder = _make_tcn_stack(imputer_in_channels, hidden_channels, levels, kernel_size, dropout)
        self.reconstruction_head = nn.Conv1d(hidden_channels, channels, kernel_size=1)
        self.classifier_encoder = _make_tcn_stack(channels, hidden_channels, levels, kernel_size, dropout)
        summary_dim = channels * 3 if use_confidence_summary else 0
        self.classifier_norm = nn.LayerNorm(hidden_channels + summary_dim)
        self.classifier_head = nn.Linear(hidden_channels + summary_dim, num_classes)

    def forward(self, x_missing: torch.Tensor, mask: torch.Tensor | None = None) -> dict[str, torch.Tensor]:
        if mask is None:
            mask = torch.ones_like(x_missing)
        prior_confidence = local_observation_prior(mask, self.confidence_prior_kernel)
        imputer_input = torch.cat([x_missing, mask, prior_confidence], dim=-1).transpose(1, 2)
        confidence_map = self.confidence_head(imputer_input).transpose(1, 2)
        imputer_features = self.imputer_encoder(imputer_input)
        reconstruction = self.reconstruction_head(imputer_features).transpose(1, 2)
        x_completed = mask * x_missing + (1.0 - mask) * reconstruction
        classifier_features = self.classifier_encoder(x_completed.transpose(1, 2))
        pooled = F.adaptive_avg_pool1d(classifier_features, 1).squeeze(-1)
        if self.use_confidence_summary:
            pooled = torch.cat([pooled, confidence_summary(confidence_map)], dim=1)
        logits = self.classifier_head(self.classifier_norm(pooled))
        return {
            "logits": logits,
            "reconstruction": reconstruction,
            "confidence_map": confidence_map,
            "prior_confidence": prior_confidence,
            "x_completed": x_completed,
        }


def _make_tcn_stack(
    in_channels: int,
    hidden_channels: int,
    levels: int,
    kernel_size: int,
    dropout: float,
) -> nn.Sequential:
    layers: list[nn.Module] = []
    for level in range(levels):
        layers.append(
            TemporalBlock(
                in_channels=in_channels if level == 0 else hidden_channels,
                out_channels=hidden_channels,
                kernel_size=kernel_size,
                dilation=2**level,
                dropout=dropout,
            )
        )
    return nn.Sequential(*layers)


def build_model(config: dict) -> nn.Module:
    model_cfg = config["model"]
    name = str(model_cfg.get("name", "masked_tcn"))
    common = {
        "channels": int(config.get("channels", 3)),
        "num_classes": int(config.get("num_classes", 17)),
        "hidden_channels": int(model_cfg.get("hidden_channels", 64)),
        "levels": int(model_cfg.get("levels", 4)),
        "kernel_size": int(model_cfg.get("kernel_size", 5)),
        "dropout": float(model_cfg.get("dropout", 0.15)),
    }
    if name == "masked_tcn":
        return MaskedTCNAutoencoderClassifier(
            **common,
            use_mask=bool(model_cfg.get("use_mask", True)),
        )
    if name == "confidence_tcn":
        return ConfidenceGuidedTCNClassifier(
            **common,
            confidence_prior_kernel=int(model_cfg.get("confidence_prior_kernel", 9)),
            use_confidence_summary=bool(model_cfg.get("use_confidence_summary", True)),
        )
    raise ValueError(f"unknown model.name: {name}")


def local_observation_prior(mask: torch.Tensor, kernel_size: int = 9) -> torch.Tensor:
    if kernel_size <= 1:
        return mask
    if kernel_size % 2 == 0:
        raise ValueError("confidence_prior_kernel must be odd")
    pad = kernel_size // 2
    mask_t = mask.transpose(1, 2)
    padded = F.pad(mask_t, (pad, pad), mode="replicate")
    return F.avg_pool1d(padded, kernel_size=kernel_size, stride=1).transpose(1, 2)


def confidence_summary(confidence_map: torch.Tensor) -> torch.Tensor:
    mean = confidence_map.mean(dim=1)
    max_values = confidence_map.max(dim=1).values
    std = confidence_map.std(dim=1, unbiased=False)
    return torch.cat([mean, max_values, std], dim=1)


def reconstruction_loss(
    reconstruction: torch.Tensor,
    target: torch.Tensor,
    mask: torch.Tensor,
) -> torch.Tensor:
    missing = 1.0 - mask
    denom = missing.sum().clamp_min(1.0)
    return (((reconstruction - target) ** 2) * missing).sum() / denom


def confidence_loss(
    confidence_map: torch.Tensor,
    prior_confidence: torch.Tensor,
    mask: torch.Tensor,
    observed_weight: float = 1.0,
    missing_prior_weight: float = 1.0,
    missing_mean_weight: float = 0.1,
    target_missing_conf: float = 0.8,
) -> torch.Tensor:
    observed = mask
    missing = 1.0 - mask
    observed_denom = observed.sum().clamp_min(1.0)
    missing_denom = missing.sum().clamp_min(1.0)
    observed_term = (((1.0 - confidence_map) ** 2) * observed).sum() / observed_denom
    prior_term = (((confidence_map - prior_confidence) ** 2) * missing).sum() / missing_denom
    missing_mean = (confidence_map * missing).sum() / missing_denom
    mean_term = F.relu(missing_mean - target_missing_conf)
    return observed_weight * observed_term + missing_prior_weight * prior_term + missing_mean_weight * mean_term
