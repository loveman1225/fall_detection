from unimib_missing_fall.paper_figures import plot_class_tradeoff_bar, plot_missingness_curve, synthetic_figure_data


def test_synthetic_paper_figures_write_png_and_pdf(tmp_path):
    curve_data, class_data = synthetic_figure_data()

    curve_outputs = plot_missingness_curve(curve_data, tmp_path)
    bar_outputs = plot_class_tradeoff_bar(class_data, tmp_path)

    assert {path.split(".")[-1] for path in curve_outputs} == {"png", "pdf"}
    assert {path.split(".")[-1] for path in bar_outputs} == {"png", "pdf"}
    for path in curve_outputs + bar_outputs:
        assert (tmp_path / path.split("\\")[-1].split("/")[-1]).exists()
