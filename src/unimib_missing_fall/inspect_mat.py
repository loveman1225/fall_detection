"""Inspect MATLAB files before mapping UniMiB-SHAR keys."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from scipy.io import loadmat


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    args = parser.parse_args()

    mat = loadmat(args.path)
    for key, value in sorted(mat.items()):
        if key.startswith("__"):
            continue
        if isinstance(value, np.ndarray):
            print(f"{key}: shape={value.shape}, dtype={value.dtype}")
        else:
            print(f"{key}: type={type(value).__name__}")


if __name__ == "__main__":
    main()
