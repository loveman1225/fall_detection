"""Metrics for multi-class fall detection."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

from .data import FALL_CLASS_IDS


def classification_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    fall_true = np.isin(y_true, list(FALL_CLASS_IDS)).astype(int)
    fall_pred = np.isin(y_pred, list(FALL_CLASS_IDS)).astype(int)
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "fall_recall": float(recall_score(fall_true, fall_pred, zero_division=0)),
        "fall_precision": float(precision_score(fall_true, fall_pred, zero_division=0)),
    }


def confusion_matrix_list(y_true: np.ndarray, y_pred: np.ndarray, num_classes: int) -> list[list[int]]:
    return confusion_matrix(y_true, y_pred, labels=list(range(num_classes))).astype(int).tolist()
