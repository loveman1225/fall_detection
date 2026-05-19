# 论文结果复现说明

本文档记录当前论文表格、图和英文 LaTeX 草稿的复现入口。除非明确说明重跑实验，以下命令只读取已有 `runs/` 结果，不覆盖历史训练输出。

## 1. 生成论文表格

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs/paper_tables
```

输出：

- `runs/paper_tables/*.csv`
- `runs/paper_tables/*.md`
- `runs/paper_tables/latex/*.tex`

smoke test：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --synthetic --output-dir runs/smoke_paper_tables
```

## 2. 生成论文图

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_figures --output-dir runs/paper_figures
```

输出：

- `runs/paper_figures/macro_f1_missingness_curve.png`
- `runs/paper_figures/macro_f1_missingness_curve.pdf`
- `runs/paper_figures/class_tradeoff_bar.png`
- `runs/paper_figures/class_tradeoff_bar.pdf`

smoke test：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_figures --synthetic --output-dir runs/smoke_paper_figures
```

## 3. 编译英文 LaTeX 草稿

LaTeX 源文件：

```text
docs/paper_latex/main.tex
docs/paper_latex/references.bib
```

使用 Codex bundled Tectonic 编译：

```powershell
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

输出：

```text
runs/paper_build/main.pdf
```

## 4. 常规验证

```powershell
python -m compileall src tests
```

当前环境未确认安装 `pytest` runner；如未安装，不声明 pytest 通过。

## 5. 当前核心数字

- no-reconstruction 完整测试 macro-F1：`0.6291 ± 0.0129`
- no-reconstruction `block 0.6` macro-F1：`0.4402 ± 0.0431`
- no-reconstruction `mixed 0.6` macro-F1：`0.5701 ± 0.0330`

这些数字来自 `runs/paper_tables/` 自动汇总结果。论文中不要写成“所有类别全面提升”；`falling_obstacle`、`falling_syncope`、`falling_left` 仍需作为 trade-off 单独讨论。

## 6. 最终复现状态

截至 2026-05-16，当前通用 `article` 英文论文包已完成最终复现与归档。

最终复现命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables
python -m unimib_missing_fall.paper_figures --output-dir runs\paper_figures
python -m compileall src tests
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

最终产物：

- 英文 LaTeX 源文件：`docs/paper_latex/main.tex`
- 真实参考文献 BibTeX：`docs/paper_latex/references.bib`
- 论文 PDF：`runs/paper_build/main.pdf`
- 论文表格：`runs/paper_tables/*.csv`、`runs/paper_tables/*.md`、`runs/paper_tables/latex/*.tex`
- 论文图：`runs/paper_figures/macro_f1_missingness_curve.*`、`runs/paper_figures/class_tradeoff_bar.*`

验证结果：

- `paper_tables` 生成 4 张表：`complete_test_main`、`high_missing_robustness`、`baseline_comparison`、`class_tradeoff`。
- `paper_figures` 生成 2 张图：`macro_f1_missingness_curve`、`class_tradeoff_bar`，均包含 `.png` 和 `.pdf`。
- `python -m compileall src tests` 通过。
- Codex bundled Tectonic 成功输出 `runs/paper_build/main.pdf`。
- Tectonic 仍报告非致命 Fontconfig / Underfull hbox warning；当前不影响 PDF 生成。

当前未完成项：

- Elsevier BSPC 第一正式版本已生成：`docs/paper_latex_elsevier_bspc/`。
- BSPC 版本作者姓名、单位和通讯作者信息仍为占位，正式提交前必须补齐。

## 7. Elsevier BSPC 投稿版

当前以 Elsevier `Biomedical Signal Processing and Control` 作为第一正式投稿版本；通用 `article` 版 `docs/paper_latex/main.tex` 作为母版保留。

BSPC 投稿版目录：

```text
docs/paper_latex_elsevier_bspc/
```

目录内包含：

- `main.tex`
- `elsarticle.cls`
- `elsarticle-num.bst`
- `references.bib`
- `complete_test_main.tex`
- `high_missing_robustness.tex`
- `baseline_comparison.tex`
- `class_tradeoff.tex`
- `macro_f1_missingness_curve.pdf`
- `class_tradeoff_bar.pdf`

编译命令：

```powershell
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
```

输出：

```text
runs/paper_build_elsevier_bspc/main.pdf
```

说明：

- BSPC 版使用 Elsevier 官方 `elsarticle` 类和 `elsarticle-num` 参考文献样式。
- BSPC 版 `main.tex` 不引用 `runs/` 或上级目录路径，表格片段和 PDF 图已复制到同一目录，便于后续按 Elsevier Editorial Manager 要求打包源文件。
- 本次编译需要 Tectonic 下载标准 LaTeX 依赖；当前环境已完成下载并编译成功。
- 编译仍有非致命 Fontconfig / hbox warning，不影响 PDF 生成。

## 8. BSPC 投稿源码包

用户已确认投稿元信息先留空。当前已生成 BSPC 投稿源码包和预览 PDF：

```text
runs/paper_submission_elsevier_bspc/bspc_source_package.zip
runs/paper_submission_elsevier_bspc/bspc_submission_preview.pdf
```

源码包内容：

```text
main.tex
references.bib
elsarticle.cls
elsarticle-num.bst
complete_test_main.tex
high_missing_robustness.tex
baseline_comparison.tex
class_tradeoff.tex
macro_f1_missingness_curve.pdf
class_tradeoff_bar.pdf
README_SUBMISSION.md
```

验证命令：

```powershell
tar -tf runs\paper_submission_elsevier_bspc\bspc_source_package.zip
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
```

正式投稿前仍需补齐：

- 作者姓名、单位、通讯作者邮箱
- Funding
- Conflict of Interest
- Data Availability
- CRediT authorship contribution statement
- Elsevier Editorial Manager 当次要求的 highlights、cover letter、graphical abstract 或 declaration 文件
## 2026-05-19 更新：BSPC calibrated 修订包

Elsevier BSPC 版已加入 calibrated sensitivity analysis。通用 `article` 母版仍保留；当前 BSPC 修订产物如下：

```text
docs/paper_latex_elsevier_bspc/main.tex
docs/paper_latex_elsevier_bspc/calibrated_tcn_clean_test.tex
docs/paper_latex_elsevier_bspc/calibrated_high_missing_robustness.tex
docs/paper_latex_elsevier_bspc/calibrated_baseline_comparison.tex
runs/paper_build_elsevier_bspc/main.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

当前可用 Tectonic 路径：

```powershell
C:\Users\16846\.codex\.tmp\bundled-marketplaces\openai-bundled\plugins\latex\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
```

源码包内容核验：

```powershell
tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip
```

该源码包包含 `main.tex`、`references.bib`、`elsarticle.cls`、`elsarticle-num.bst`、4 个 legacy 表片段、3 个 calibrated 表片段、2 个 PDF 图和 `README_SUBMISSION.md`。

说明：

- 旧的 `runs/paper_submission_elsevier_bspc/` 包没有覆盖；该目录中的 zip/PDF 当前被系统占用或锁定。
- Tectonic 编译成功生成 PDF，但仍有非致命 Fontconfig / hbox warning。
- calibrated per-class/confusion 已在后续补齐；当前 BSPC 稿件中对应 trade-off 表尚未切换到 calibrated 版本，仍按 legacy protocol 标注为定性诊断。

## 2026-05-19 更新：calibrated per-class 复现入口

no-reconstruction calibrated 的 `mixed 0.3` 与 `mixed 0.6` 三种子 per-class/confusion 分析已完成。

输出目录：

```text
runs/analysis_no_recon_calibrated_seed35_mixed03/
runs/analysis_no_recon_calibrated_seed42_mixed03/
runs/analysis_no_recon_calibrated_seed118_mixed03/
runs/analysis_no_recon_calibrated_seed35_mixed06/
runs/analysis_no_recon_calibrated_seed42_mixed06/
runs/analysis_no_recon_calibrated_seed118_mixed06/
runs/analysis_no_recon_calibrated_mixed03_3seed_summary/
runs/analysis_no_recon_calibrated_mixed06_3seed_summary/
```

单 seed 目录包含：

```text
metrics.json
per_class_metrics.csv
per_class_metrics.json
confusion_matrix.csv
confusion_matrix.json
```

三种子聚合目录包含：

```text
per_class_mean_std.csv
per_class_mean_std.json
```

复现命令见 `docs/next_steps.zh-CN.md` 的“已完成：calibrated per-class trade-off 分析”小节。当前这些结果尚未接入 `paper_tables.py` 的正式 class trade-off 表。

## 2026-05-19 更新：calibrated class trade-off 表

已将 calibrated per-class 聚合结果接入论文表格脚本，生成紧凑版 calibrated class trade-off 表。该表只展示 6 个代表类，定位为 sensitivity check，不替代主 aggregate robustness 表。

产物：

```text
runs/paper_tables/calibrated_class_tradeoff.csv
runs/paper_tables/calibrated_class_tradeoff.md
runs/paper_tables/latex/calibrated_class_tradeoff.tex
docs/paper_latex_elsevier_bspc/calibrated_class_tradeoff.tex
```

BSPC 修订包已刷新：

```text
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

源码包内容核验：

```powershell
tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip
```

当前源码包包含 `calibrated_class_tradeoff.tex`。

## 2026-05-19 更新：BSPC calibrated 投稿产物归档检查

已完成一次最终同步与归档检查，确保表格、图、BSPC 源码目录、预览 PDF、源码 zip 和 source trace 均已落地。

最终取件路径：

```text
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

归档检查目录：

```text
runs/submission_archive_check_2026-05-19/
```

归档检查目录包含：

```text
bspc_submission_preview_calibrated.pdf
bspc_source_package_calibrated.zip
paper_tables_source_trace.json
archive_manifest.json
```

`archive_manifest.json` 记录关键产物的文件大小、更新时间和 SHA256。`runs/paper_build_elsevier_bspc/main.pdf`、投稿预览 PDF 与归档 PDF 的 SHA256 一致。

详细说明见：

```text
docs/submission_archive_check.zh-CN.md
```
