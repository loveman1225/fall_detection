import numpy as np

from unimib_missing_fall.inspect_split import _coverage_rows, _missing_classes
from unimib_missing_fall.splits import make_split_indices


def test_subject_split_has_no_subject_leakage():
    y = np.tile(np.arange(17), 6)
    subjects = np.repeat(np.arange(34), 3)[: len(y)]
    train, val, test = make_split_indices(y, subjects=subjects, seed=3)
    assert set(subjects[train]).isdisjoint(set(subjects[test]))
    assert set(subjects[val]).isdisjoint(set(subjects[test]))
    assert len(train) + len(val) + len(test) == len(y)


def test_split_coverage_rows_report_missing_classes():
    y = np.array([0, 0, 1, 1, 2, 2])
    subjects = np.array([0, 1, 0, 1, 0, 1])
    rows = _coverage_rows(
        y,
        subjects,
        ("a", "b", "c"),
        3,
        train_idx=np.array([0, 2, 4]),
        val_idx=np.array([1, 3]),
        test_idx=np.array([5]),
    )
    assert rows[2]["test_count"] == 1
    missing = _missing_classes(rows)
    assert missing["val"] == [2]
    assert missing["test"] == [0, 1]
