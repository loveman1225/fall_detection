from pathlib import Path

from unimib_missing_fall.paper_tables import build_source_trace, build_synthetic_tables, write_tables


def test_build_synthetic_tables_contains_expected_outputs(tmp_path):
    tables = build_synthetic_tables()

    assert set(tables) == {
        "complete_test_main",
        "high_missing_robustness",
        "baseline_comparison",
        "class_tradeoff",
        "calibrated_tcn_clean_test",
        "calibrated_high_missing_robustness",
        "calibrated_baseline_comparison",
        "calibrated_class_tradeoff",
    }
    assert tables["complete_test_main"][1]["macro_f1"] == "0.6300 ± 0.0100"
    assert tables["calibrated_baseline_comparison"][0]["mixed_0.6_linear_macro_f1"] == "0.3888"
    assert tables["calibrated_class_tradeoff"][0]["class_name"] == "falling_left"

    write_tables(tmp_path, tables)

    assert (tmp_path / "complete_test_main.csv").exists()
    assert (tmp_path / "complete_test_main.md").exists()
    assert (tmp_path / "latex" / "complete_test_main.tex").exists()
    assert (tmp_path / "manifest.json").exists()


def test_build_source_trace_lists_paper_table_inputs():
    trace = build_source_trace(Path("runs"))

    assert "complete_test_main" in trace
    assert "high_missing_robustness" in trace
    assert "baseline_comparison" in trace
    assert "class_tradeoff" in trace
    assert len(trace["complete_test_main"]["tcn_clean_test_metrics"]) == 18
    assert trace["complete_test_main"]["baseline_metrics"][0]["note"].startswith("single split")
    assert len(trace["class_tradeoff"]["per_class_summaries"]) == 2
    assert len(trace["calibrated_tcn_clean_test"]["tcn_clean_test_metrics"]) == 9
    assert trace["calibrated_baseline_comparison"]["baseline_metrics"][0]["protocol"] == "calibrated"
    assert trace["calibrated_class_tradeoff"]["protocol"] == "calibrated"
    assert len(trace["calibrated_class_tradeoff"]["per_class_summaries"]) == 2
