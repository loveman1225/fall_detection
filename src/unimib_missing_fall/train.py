"""Train the missing-aware TCN model."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from .data import FallDataset, apply_standardization, load_unimib_mat, standardize_train_stats, synthetic_unimib_like
from .metrics import classification_metrics
from .missingness import MissingnessConfig, apply_missingness
from .models import build_model, confidence_loss, reconstruction_loss
from .splits import make_split_indices
from .utils import device_from_arg, load_config, save_csv, save_json, set_seed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/unimib_tcn.yaml"))
    parser.add_argument("--data", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--seed", type=int, help="Override the seed from the config.")
    parser.add_argument("--output-dir", type=Path, default=Path("runs/unimib_tcn"))
    parser.add_argument("--device", type=str)
    args = parser.parse_args()

    config = load_config(args.config)
    seed = int(args.seed if args.seed is not None else config.get("seed", 42))
    config["seed"] = seed
    set_seed(seed)
    device = device_from_arg(args.device)

    if args.synthetic:
        data = synthetic_unimib_like(seed=seed)
    elif args.data:
        data = load_unimib_mat(args.data)
    else:
        raise SystemExit("provide --data path or use --synthetic for smoke testing")

    split_cfg = config.get("split", {})
    train_idx, val_idx, test_idx = make_split_indices(
        data.y,
        data.subjects,
        strategy=split_cfg.get("strategy", "subject_group"),
        test_size=float(split_cfg.get("test_size", 0.2)),
        val_size=float(split_cfg.get("val_size", 0.15)),
        seed=seed,
    )
    mean, std = standardize_train_stats(data.x[train_idx])
    x = apply_standardization(data.x, mean, std)

    train_loader = DataLoader(FallDataset(x[train_idx], data.y[train_idx]), batch_size=config["train"]["batch_size"], shuffle=True)
    val_loader = DataLoader(FallDataset(x[val_idx], data.y[val_idx]), batch_size=config["train"]["batch_size"])
    test_loader = DataLoader(FallDataset(x[test_idx], data.y[test_idx]), batch_size=config["train"]["batch_size"])

    model_cfg = config["model"]
    model_cfg.setdefault("name", "masked_tcn")
    model = build_model(config).to(device)

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(config["train"].get("learning_rate", 1e-3)),
        weight_decay=float(config["train"].get("weight_decay", 1e-4)),
    )
    classifier_loss = nn.CrossEntropyLoss()
    missing_cfg = MissingnessConfig(**config.get("missingness", {}))
    recon_weight = float(model_cfg.get("reconstruction_weight", 0.2))
    conf_weight = float(model_cfg.get("confidence_weight", 0.0))
    epochs = int(args.epochs or config["train"].get("epochs", 50))
    patience = int(config["train"].get("patience", 10))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    best_metric = -np.inf
    stale_epochs = 0
    history: list[dict[str, float]] = []
    best_path = args.output_dir / "best.pt"

    for epoch in range(1, epochs + 1):
        train_loss = train_one_epoch(
            model,
            train_loader,
            optimizer,
            classifier_loss,
            missing_cfg,
            recon_weight,
            conf_weight,
            model_cfg,
            device,
            seed + epoch,
        )
        val_metrics = evaluate(model, val_loader, missing_cfg, device, seed + 10_000 + epoch)
        row = {"epoch": epoch, "train_loss": train_loss, **{f"val_{k}": v for k, v in val_metrics.items()}}
        history.append(row)
        print(row)
        if val_metrics["macro_f1"] > best_metric:
            best_metric = val_metrics["macro_f1"]
            stale_epochs = 0
            torch.save(
                {
                    "model_state": model.state_dict(),
                    "config": config,
                    "mean": mean,
                    "std": std,
                    "class_names": data.class_names,
                },
                best_path,
            )
        else:
            stale_epochs += 1
            if stale_epochs >= patience:
                break

    checkpoint = torch.load(best_path, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["model_state"])
    test_metrics = evaluate(model, test_loader, missing_cfg, device, seed + 20_000)
    save_json(args.output_dir / "history.json", history)
    save_csv(args.output_dir / "history.csv", history)
    save_json(args.output_dir / "test_metrics.json", test_metrics)
    print({"test": test_metrics, "checkpoint": str(best_path)})


def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    classifier_loss: nn.Module,
    missing_cfg: MissingnessConfig,
    recon_weight: float,
    conf_weight: float,
    model_cfg: dict,
    device: torch.device,
    seed: int,
) -> float:
    model.train()
    total = 0.0
    count = 0
    for batch_idx, (x, y) in enumerate(loader):
        x_np = x.numpy()
        x_missing, mask = apply_missingness(x_np, missing_cfg, seed=seed + batch_idx)
        x_full = x.to(device)
        x_missing_t = torch.from_numpy(x_missing).to(device)
        mask_t = torch.from_numpy(mask).to(device)
        y = y.to(device)
        optimizer.zero_grad(set_to_none=True)
        outputs = model(x_missing_t, mask_t)
        loss = classifier_loss(outputs["logits"], y)
        if recon_weight > 0:
            loss = loss + recon_weight * reconstruction_loss(outputs["reconstruction"], x_full, mask_t)
        if conf_weight > 0 and "confidence_map" in outputs and "prior_confidence" in outputs:
            loss = loss + conf_weight * confidence_loss(
                outputs["confidence_map"],
                outputs["prior_confidence"],
                mask_t,
                observed_weight=float(model_cfg.get("confidence_observed_weight", 1.0)),
                missing_prior_weight=float(model_cfg.get("confidence_missing_prior_weight", 1.0)),
                missing_mean_weight=float(model_cfg.get("confidence_missing_mean_weight", 0.1)),
                target_missing_conf=float(model_cfg.get("target_missing_conf", 0.8)),
            )
        loss.backward()
        optimizer.step()
        total += float(loss.item()) * len(y)
        count += len(y)
    return total / max(1, count)


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    missing_cfg: MissingnessConfig,
    device: torch.device,
    seed: int,
) -> dict[str, float]:
    model.eval()
    preds: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for batch_idx, (x, y) in enumerate(loader):
        x_missing, mask = apply_missingness(x.numpy(), missing_cfg, seed=seed + batch_idx)
        outputs = model(torch.from_numpy(x_missing).to(device), torch.from_numpy(mask).to(device))
        preds.append(outputs["logits"].argmax(dim=1).cpu().numpy())
        labels.append(y.numpy())
    return classification_metrics(np.concatenate(labels), np.concatenate(preds))


if __name__ == "__main__":
    main()
