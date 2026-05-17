from unimib_missing_fall.paper_tables import build_synthetic_tables, write_tables


def test_build_synthetic_tables_contains_expected_outputs(tmp_path):
    tables = build_synthetic_tables()

    assert set(tables) == {
        "complete_test_main",
        "high_missing_robustness",
        "baseline_comparison",
        "class_tradeoff",
    }
    assert tables["complete_test_main"][1]["macro_f1"] == "0.6300 ± 0.0100"

    write_tables(tmp_path, tables)

    assert (tmp_path / "complete_test_main.csv").exists()
    assert (tmp_path / "complete_test_main.md").exists()
    assert (tmp_path / "latex" / "complete_test_main.tex").exists()
    assert (tmp_path / "manifest.json").exists()
