import numpy as np

from unimib_missing_fall.inspect_split import _coverage_rows, _group_distribution_rows, _missing_classes, _subject_summary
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


def test_subject_summary_reports_all_pairwise_overlaps():
    subjects = np.array([1, 2, 2, 3, 4, 4])

    summary = _subject_summary(subjects, train_idx=np.array([0, 1]), val_idx=np.array([2, 3]), test_idx=np.array([4, 5]))

    assert summary["has_subject_leakage"] is True
    assert summary["overlaps"]["train_val"] == [2]
    assert summary["overlaps"]["train_test"] == []
    assert summary["overlaps"]["val_test"] == []


def test_group_distribution_counts_adl_and_fall_classes():
    y = np.array([0, 1, 9, 10, 16])

    rows = _group_distribution_rows(y, train_idx=np.array([0, 2]), val_idx=np.array([1]), test_idx=np.array([3, 4]))

    assert rows[0]["split"] == "train"
    assert rows[0]["adl_count"] == 1
    assert rows[0]["fall_count"] == 1
    assert rows[2]["fall_count"] == 2
