"""Audit empirical missingness rates for configured corruption protocols."""

from __future__ import annotations

import argparse
from pathlib import Path
from statistics import mean, stdev
from typing import Any

import numpy as np

from .data import load_unimib_mat, synthetic_unimib_like
from .missingness import MissingnessConfig, apply_missingness
from .utils import save_csv, save_json


DEFAULT_KINDS = ("point", "block", "channel", "mixed")
DEFAULT_RATES = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6)
DEFAULT_SEEDS = (35, 42, 118)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, help="Optional real data path; only the signal shape is used.")
    parser.add_argument("--synthetic", action="store_true", help="Use synthetic UniMiB-like signals for smoke testing.")
    parser.add_argument("--samples", type=int, default=2048)
    parser.add_argument("--sequence-length", type=int, default=151)
    parser.add_argument("--channels", type=int, default=3)
    parser.add_argument("--rates", nargs="+", type=float, default=list(DEFAULT_RATES))
    parser.add_argument("--kinds", nargs="+", default=list(DEFAULT_KINDS))
    parser.add_argument("--seeds", nargs="+", type=int, default=list(DEFAULT_SEEDS))
    parser.add_argument("--block-min", type=int, default=8)
    parser.add_argument("--block-max", type=int, default=35)
    parser.add_argument("--protocol", choices=["legacy", "calibrated"], default="legacy")
    parser.add_argument("--tolerance", type=float, default=0.03)
    parser.add_argument("--output-dir", type=Path, default=Path("runs/missingness_audit"))
    args = parser.parse_args()

    x = _audit_array(args)
    aggregate_rows, seed_rows = audit_missingness(
        x,
        kinds=tuple(args.kinds),
        rates=tuple(args.rates),
        seeds=tuple(args.seeds),
        block_min=args.block_min,
        block_max=args.block_max,
        protocol=args.protocol,
        tolerance=args.tolerance,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "missingness_audit.csv", aggregate_rows)
    save_csv(args.output_dir / "missingness_audit_by_seed.csv", seed_rows)
    save_json(
        args.output_dir / "manifest.json",
        {
            "data": str(args.data) if args.data else None,
            "synthetic": bool(args.synthetic),
            "shape": list(x.shape),
            "kinds": list(args.kinds),
            "rates": [float(rate) for rate in args.rates],
            "seeds": [int(seed) for seed in args.seeds],
            "block_min": int(args.block_min),
            "block_max": int(args.block_max),
            "protocol": args.protocol,
            "tolerance": float(args.tolerance),
            "outputs": {
                "aggregate_csv": str(args.output_dir / "missingness_audit.csv"),
                "by_seed_csv": str(args.output_dir / "missingness_audit_by_seed.csv"),
            },
        },
    )
    for row in aggregate_rows:
        print(row)


def audit_missingness(
    x: np.ndarray,
    kinds: tuple[str, ...] = DEFAULT_KINDS,
    rates: tuple[float, ...] = DEFAULT_RATES,
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    block_min: int = 8,
    block_max: int = 35,
    protocol: str = "legacy",
    tolerance: float = 0.03,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return aggregate and per-seed empirical missing-rate audit rows."""

    aggregate_rows: list[dict[str, Any]] = []
    seed_rows: list[dict[str, Any]] = []
    for kind in kinds:
        for rate in rates:
            missing_values: list[float] = []
            for seed in seeds:
                config = MissingnessConfig(
                    kind=kind,
                    rate=float(rate),
                    block_min=block_min,
                    block_max=block_max,
                    protocol=protocol,
                )
                _, mask = apply_missingness(x, config, seed=int(seed))
                empirical_missing = float(1.0 - mask.mean())
                missing_values.append(empirical_missing)
                seed_rows.append(
                    {
                        "kind": kind,
                        "rate": float(rate),
                        "protocol": protocol,
                        "seed": int(seed),
                        "samples": int(x.shape[0]),
                        "sequence_length": int(x.shape[1]),
                        "channels": int(x.shape[2]),
                        "empirical_missing": empirical_missing,
                        "abs_error": abs(empirical_missing - float(rate)),
                    }
                )
            missing_mean = mean(missing_values)
            abs_error_mean = abs(missing_mean - float(rate))
            aggregate_rows.append(
                {
                    "kind": kind,
                    "rate": float(rate),
                    "protocol": protocol,
                    "n_seeds": len(seeds),
                    "samples": int(x.shape[0]),
                    "sequence_length": int(x.shape[1]),
                    "channels": int(x.shape[2]),
                    "missing_mean": missing_mean,
                    "missing_std": stdev(missing_values) if len(missing_values) > 1 else 0.0,
                    "missing_min": min(missing_values),
                    "missing_max": max(missing_values),
                    "abs_error_mean": abs_error_mean,
                    "exceeds_tolerance": abs_error_mean > tolerance,
                }
            )
    return aggregate_rows, seed_rows


def _audit_array(args: argparse.Namespace) -> np.ndarray:
    if args.synthetic:
        return synthetic_unimib_like(
            n_samples=args.samples,
            sequence_length=args.sequence_length,
            channels=args.channels,
            seed=args.seeds[0],
        ).x
    if args.data:
        return load_unimib_mat(args.data).x
    return np.ones((args.samples, args.sequence_length, args.channels), dtype=np.float32)


if __name__ == "__main__":
    main()
