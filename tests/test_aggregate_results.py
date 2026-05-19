from pathlib import Path

from unimib_missing_fall.aggregate_results import aggregate_results


def test_aggregate_results_keeps_protocols_separate(tmp_path):
    first = tmp_path / "seed1.csv"
    second = tmp_path / "seed2.csv"
    _write_metrics(
        first,
        [
            "kind,rate,protocol,accuracy,balanced_accuracy,macro_f1,weighted_f1,fall_recall,fall_precision",
            "mixed,0.6,legacy,0.1,0.2,0.3,0.4,0.5,0.6",
            "mixed,0.6,calibrated,0.2,0.3,0.4,0.5,0.6,0.7",
        ],
    )
    _write_metrics(
        second,
        [
            "kind,rate,protocol,accuracy,balanced_accuracy,macro_f1,weighted_f1,fall_recall,fall_precision",
            "mixed,0.6,legacy,0.3,0.4,0.5,0.6,0.7,0.8",
            "mixed,0.6,calibrated,0.4,0.5,0.6,0.7,0.8,0.9",
        ],
    )

    rows = aggregate_results([first, second])

    by_protocol = {row["protocol"]: row for row in rows}
    assert set(by_protocol) == {"legacy", "calibrated"}
    assert by_protocol["legacy"]["macro_f1_mean"] == 0.4
    assert by_protocol["calibrated"]["macro_f1_mean"] == 0.5
    assert by_protocol["legacy"]["n"] == 2


def test_aggregate_results_defaults_missing_protocol_to_legacy(tmp_path):
    path = tmp_path / "legacy.csv"
    _write_metrics(
        path,
        [
            "kind,rate,accuracy,balanced_accuracy,macro_f1,weighted_f1,fall_recall,fall_precision",
            "block,0.6,0.1,0.2,0.3,0.4,0.5,0.6",
        ],
    )

    rows = aggregate_results([path])

    assert rows[0]["protocol"] == "legacy"


def _write_metrics(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
