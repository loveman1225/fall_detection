# BSPC calibrated 投稿产物同步与归档检查

检查日期：2026-05-19

## 结论

当前 BSPC calibrated 投稿产物已同步并落地。最新表格、图、BSPC LaTeX 源目录、预览 PDF、源码 zip 和 source trace 均已刷新；另生成独立归档检查目录，保存最终 PDF、源码包、source trace 和 SHA256 manifest。

## 最终取件位置

```text
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

归档检查副本：

```text
runs/submission_archive_check_2026-05-19/bspc_submission_preview_calibrated.pdf
runs/submission_archive_check_2026-05-19/bspc_source_package_calibrated.zip
runs/submission_archive_check_2026-05-19/paper_tables_source_trace.json
runs/submission_archive_check_2026-05-19/archive_manifest.json
```

## 已同步产物

表格已重新生成到 `runs/paper_tables/`，共 8 张：

1. `complete_test_main`
2. `high_missing_robustness`
3. `baseline_comparison`
4. `class_tradeoff`
5. `calibrated_tcn_clean_test`
6. `calibrated_high_missing_robustness`
7. `calibrated_baseline_comparison`
8. `calibrated_class_tradeoff`

图已重新生成到 `runs/paper_figures/`：

```text
runs/paper_figures/macro_f1_missingness_curve.pdf
runs/paper_figures/class_tradeoff_bar.pdf
```

BSPC 源目录已同步：

```text
docs/paper_latex_elsevier_bspc/
```

源码包内容已核验，包含：

```text
main.tex
references.bib
elsarticle.cls
elsarticle-num.bst
complete_test_main.tex
high_missing_robustness.tex
baseline_comparison.tex
class_tradeoff.tex
calibrated_tcn_clean_test.tex
calibrated_high_missing_robustness.tex
calibrated_baseline_comparison.tex
calibrated_class_tradeoff.tex
macro_f1_missingness_curve.pdf
class_tradeoff_bar.pdf
README_SUBMISSION.md
```

## 校验结果

- `paper_tables` 已重新生成 8 张表。
- `paper_figures` 已重新生成 2 张图。
- `python -m compileall src tests` 通过。
- Tectonic 成功编译 `docs/paper_latex_elsevier_bspc/main.tex`，输出 `runs/paper_build_elsevier_bspc/main.pdf`。
- `runs/paper_build_elsevier_bspc/main.pdf`、投稿预览 PDF 和归档 PDF 的 SHA256 一致。
- 投稿源码 zip 与归档源码 zip 的文件清单一致。
- `archive_manifest.json` 记录了关键产物的大小、更新时间和 SHA256。

## 已知剩余项

- Tectonic 仍报告非致命 Fontconfig / Overfull hbox / Underfull hbox warning，不影响 PDF 生成。
- BSPC 投稿元信息仍未补齐，包括作者、单位、通讯作者、Funding、Conflict of Interest、Data Availability 和 CRediT。
- Editorial Manager 当次可能要求 highlights、cover letter、declaration 或 graphical abstract，尚未生成。

