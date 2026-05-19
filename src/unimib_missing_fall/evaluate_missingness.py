"""Evaluate a checkpoint across missingness rates and types."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader

from .data import FallDataset, apply_standardization, load_unimib_mat, synthetic_unimib_like
from .missingness import MissingnessConfig
from .missingness_seeds import missingness_eval_seed
from .models import build_model
from .splits import make_split_indices
from .train import evaluate
from .utils import device_from_arg, save_csv, save_json, set_seed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=Path("runs/missingness_eval"))
    parser.add_argument("--device", type=str)
    parser.add_argument(
        "--missing-seed-base",
        type=int,
        help="Base seed for deterministic missingness masks. Defaults to the checkpoint seed.",
    )
    args = parser.parse_args()

    device = device_from_arg(args.device)
    checkpoint = torch.load(args.checkpoint, map_location=device, weights_only=False)
    config = checkpoint["config"]
    seed = int(config.get("seed", 42))
    set_seed(seed)

    if args.synthetic:
        data = synthetic_unimib_like(seed=seed)
    elif args.data:
        data = load_unimib_mat(args.data)
    else:
        raise SystemExit("provide --data path or use --synthetic")

    _, _, test_idx = make_split_indices(
        data.y,
        data.subjects,
        strategy=config.get("split", {}).get("strategy", "subject_group"),
        test_size=float(config.get("split", {}).get("test_size", 0.2)),
        val_size=float(config.get("split", {}).get("val_size", 0.15)),
        seed=seed,
    )
    x = apply_standardization(data.x, checkpoint["mean"], checkpoint["std"])
    loader = DataLoader(FallDataset(x[test_idx], data.y[test_idx]), batch_size=int(config["train"]["batch_size"]))

    config["model"].setdefault("name", "masked_tcn")
    model = build_model(config).to(device)
    model.load_state_dict(checkpoint["model_state"])

    eval_cfg = config.get("evaluation", {})
    kinds = eval_cfg.get("missing_kinds", ["point", "block", "channel", "mixed"])
    rates = eval_cfg.get("missing_rates", [0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
    missing_seed_base = int(args.missing_seed_base if args.missing_seed_base is not None else seed)
    rows = []
    for kind in kinds:
        for rate in rates:
            missing_cfg = MissingnessConfig(kind=kind, rate=float(rate), **_missingness_kwargs(config))
            missing_seed = missingness_eval_seed(missing_seed_base, kind, float(rate))
            metrics = evaluate(model, loader, missing_cfg, device, missing_seed)
            row = {
                "kind": kind,
                "rate": float(rate),
                "protocol": missing_cfg.protocol,
                "missing_seed_base": missing_seed_base,
                "missing_seed": missing_seed,
                **metrics,
            }
            rows.append(row)
            print(row)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_json(args.output_dir / "missingness_metrics.json", rows)
    save_csv(args.output_dir / "missingness_metrics.csv", rows)


def _missingness_kwargs(config: dict) -> dict[str, int | str]:
    missing = config.get("missingness", {})
    return {
        "block_min": int(missing.get("block_min", 8)),
        "block_max": int(missing.get("block_max", 35)),
        "protocol": str(missing.get("protocol", "legacy")),
    }


if __name__ == "__main__":
    main()
