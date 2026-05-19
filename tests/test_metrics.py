import numpy as np

from unimib_missing_fall.data import FALL_CLASS_IDS
from unimib_missing_fall.metrics import classification_metrics


def test_fall_class_ids_cover_unimib_fall_labels():
    assert FALL_CLASS_IDS == set(range(9, 17))


def test_fall_precision_and_recall_use_binary_fall_group():
    y_true = np.array([0, 9, 10, 1, 2])
    y_pred = np.array([0, 9, 2, 10, 2])

    metrics = classification_metrics(y_true, y_pred)

    assert metrics["fall_recall"] == 0.5
    assert metrics["fall_precision"] == 0.5
