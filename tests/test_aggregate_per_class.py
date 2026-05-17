from pathlib import Path

from unimib_missing_fall.aggregate_per_class import aggregate_per_class


def test_aggregate_per_class_mean_std(tmp_path):
    first = tmp_path / "seed1.csv"
    second = tmp_path / "seed2.csv"
    _write_per_class(
        first,
        [
            "class_id,class_name,group,precision,recall,f1,support",
            "0,walking,adl,0.5,0.6,0.55,10",
            "9,falling_forward,fall,0.7,0.8,0.75,5",
        ],
    )
    _write_per_class(
        second,
        [
            "class_id,class_name,group,precision,recall,f1,support",
            "0,walking,adl,0.7,0.8,0.75,14",
            "9,falling_forward,fall,0.9,1.0,0.95,7",
        ],
    )

    rows = aggregate_per_class([first, second])

    assert rows[0]["class_id"] == 0
    assert rows[0]["n"] == 2
    assert rows[0]["support_mean"] == 12
    assert rows[0]["precision_mean"] == 0.6
    assert rows[1]["class_id"] == 9
    assert rows[1]["f1_mean"] == 0.85


def _write_per_class(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
