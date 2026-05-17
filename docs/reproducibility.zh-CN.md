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
