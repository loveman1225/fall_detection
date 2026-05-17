# 下一步执行规划

本文件只保留当前路线下的可执行步骤。完整实验已经证明 v2 confidence full 未超过
v1/no-reconstruction；当前主线继续围绕
`configs/unimib_tcn_no_reconstruction.yaml` 补齐论文证据链。

论文收尾的长期任务看板见 `docs/long_term_plan.zh-CN.md`。后续执行顺序、任务删改和完成记录以该文件为准；本文档只保留短期命令入口和当前最近步骤。

## 已完成：主模型 per-class 证据

已完成 no-reconstruction 在 seed 35、42、118 下的 `mixed 0.3` 和 `mixed 0.6`
细粒度分析，并新增 per-class 三种子聚合脚本：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.aggregate_per_class --synthetic --output-dir runs/smoke_aggregate_per_class
```

真实分析结果位置：

- `runs/analysis_no_recon_seed35_mixed03`
- `runs/analysis_no_recon_seed42_mixed03`
- `runs/analysis_no_recon_seed118_mixed03`
- `runs/analysis_no_recon_seed35_mixed06`
- `runs/analysis_no_recon_seed42_mixed06`
- `runs/analysis_no_recon_seed118_mixed06`
- `runs/analysis_no_recon_mixed03_3seed_summary`
- `runs/analysis_no_recon_mixed06_3seed_summary`

聚合命令如下，后续如需重跑应写入新的清晰目录，或明确说明是在复现同一结果：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.aggregate_per_class runs/analysis_no_recon_seed35_mixed03/per_class_metrics.csv runs/analysis_no_recon_seed42_mixed03/per_class_metrics.csv runs/analysis_no_recon_seed118_mixed03/per_class_metrics.csv --output-dir runs/analysis_no_recon_mixed03_3seed_summary
python -m unimib_missing_fall.aggregate_per_class runs/analysis_no_recon_seed35_mixed06/per_class_metrics.csv runs/analysis_no_recon_seed42_mixed06/per_class_metrics.csv runs/analysis_no_recon_seed118_mixed06/per_class_metrics.csv --output-dir runs/analysis_no_recon_mixed06_3seed_summary
```

## 已完成：论文主表

已新增 `src/unimib_missing_fall/paper_tables.py`，并生成四张中文论文表：

1. 完整测试 3-seed 主表：v1、no-mask、no-reconstruction、v2、baseline。
2. 高缺失鲁棒性表：重点展示 `block 0.6` 和 `mixed 0.6`。
3. baseline 对比表：`logreg`、`RF + linear` 与 TCN 系列。
4. 关键类别 trade-off 表：突出 `falling_obstacle`、`falling_syncope`、
   `falling_left`，同时展示主要提升类别。

输出位置：

```text
runs/paper_tables/
```

复现命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs/paper_tables
```

smoke test 命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --synthetic --output-dir runs/smoke_paper_tables
```

## 已完成：中文论文主线草稿

已新增并扩写 `docs/paper_draft.zh-CN.md`，包含摘要草稿、研究动机、方法概述、实验设置、四张论文表、结果分析、trade-off 讨论和贡献表述。

主线表述已固定为：

- 主方法命名为 **Mask-aware TCN Classifier**。
- 贡献重点是显式 mask-aware 时序分类提升缺失信号下的鲁棒性。
- reconstruction loss 是负向消融结果：它在当前任务中可能与判别目标冲突。
- v2 confidence 只作为附录消融或 future work。

## 已完成：论文图

已新增 `src/unimib_missing_fall/paper_figures.py`，只读取现有 `runs/` 结果，不重跑实验，不覆盖旧结果，输出到：

```text
runs/paper_figures/
```

已生成两类图，每张图同时包含 `.png` 和 `.pdf`：

1. `macro_f1_missingness_curve`：展示 v1 masked TCN、no-reconstruction、v2 confidence full 在 `block` 和 `mixed` 缺失率 0.1 到 0.6 下的 macro-F1 曲线。
2. `class_tradeoff_bar`：展示 `mixed 0.6` 下关键 ADL 类和跌倒细类的 per-class F1，突出 `falling_obstacle`、`falling_syncope`、`falling_left`。

复现命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_figures --output-dir runs/paper_figures
```

## 已完成：英文 LaTeX 草稿

已新增通用 `article` 格式英文 LaTeX 草稿：

```text
docs/paper_latex/main.tex
docs/paper_latex/references.bib
```

已使用 Codex bundled Tectonic 编译通过，输出：

```text
runs/paper_build/main.pdf
```

编译命令：

```powershell
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

## 已完成：替换真实参考文献

`docs/paper_latex/references.bib` 已替换为真实文献，`docs/paper_latex/main.tex`
正文引用也已改为真实 citation key。当前覆盖：

1. UniMiB-SHAR 数据集原始论文。
2. IMU 或 wearable fall detection 综述/代表性工作。
3. 缺失时序建模、missingness indicator 或 mask-aware learning 相关工作。
4. reconstruction auxiliary learning 或判别/重建目标冲突相关工作。

验证命令：

```powershell
rg -n "placeholder|Placeholder|Replace with" docs\paper_latex
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

说明：为保证当前离线环境下 Tectonic 可稳定编译，`main.tex` 暂时使用手写
`thebibliography`；`references.bib` 已同步保留真实 BibTeX，目标模板确定后可再切换为模板要求的引用流程。

## 已完成：扩写 Related Work

`docs/paper_latex/main.tex` 的 Related Work 已扩写为三个小节：

1. wearable fall recognition：说明 IMU/可穿戴跌倒识别、UniMiB-SHAR 和 TCN backbone 的定位。
2. missing time series and observation masks：说明缺失时序建模、missingness indicator 和 mask-aware learning。
3. reconstruction objectives and auxiliary-task conflict：说明 reconstruction auxiliary learning 与多任务冲突/negative transfer 的关系。

新增参考文献已同步到 `docs/paper_latex/references.bib` 和 `main.tex` 的手写
`thebibliography`，并重新编译通过。

验证命令：

```powershell
rg -n "\cite\{|bibitem\{|cao2018brits|kendall2018multitask|placeholder|Placeholder|Replace with" docs\paper_latex\main.tex docs\paper_latex\references.bib
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

## 已完成：英文全文润色

已完成 `docs/long_term_plan.zh-CN.md` 中的 T3，对 `docs/paper_latex/main.tex`
做了一轮英文全文润色。已处理：

1. Abstract 到 Conclusion 的术语统一，例如 Mask-aware TCN Classifier、no-reconstruction、confidence-guided variant。
2. 语气保持克制，避免把 macro-F1 提升写成所有类别或所有指标全面提升。
3. 核心数字与 `runs/paper_tables/` 的表格一致。
4. 保留 `falling_obstacle`、`falling_syncope`、`falling_left` 等类别 trade-off。

验证命令：

```powershell
rg -n "draft|current main|best current|final narrative|Placeholder|placeholder|Replace with|outperforming.*classical|uniform gain|improve every" docs\paper_latex\main.tex
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

说明：检索中保留的 `uniform gain` 和 `improve every` 是正文中刻意保留的限制性表述，用于避免过度 claim。

## 已完成：图表与论断一致性审查

已完成 `docs/long_term_plan.zh-CN.md` 中的 T4，并做了必要修正：

1. 正文所有核心数字是否可追溯到 `runs/paper_tables/`。
2. 图表 caption 与正文描述是否一致。
3. baseline 是否明确不是 clean-test 三种子严格同类比较。
4. 类别 trade-off 是否在表、图、正文、Discussion 和 Conclusion 中保持一致。

本次调整：

1. 更新 `src/unimib_missing_fall/paper_tables.py` 中部分 LaTeX caption，使表 1、baseline 表和 class trade-off 表的可比性更明确。
2. 重新生成 `runs/paper_tables/`。
3. 更新 `docs/paper_latex/main.tex` 中表 1 描述和两张图的 caption。

验证命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables
python -m compileall src tests
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
rg -n "caption\{|single-split|strict one-to-one|0\.6291|0\.6090|0\.5954|0\.4402|0\.5701|falling_obstacle|falling_syncope|falling_left" docs\paper_latex\main.tex runs\paper_tables\latex
```

## 已完成：最终复现与归档

已完成 `docs/long_term_plan.zh-CN.md` 中的 T6，对当前通用 `article` 英文论文包执行最终复现与归档：

1. 重新运行表格、图、LaTeX 编译和常规验证命令。
2. 确认 `docs/reproducibility.zh-CN.md`、`docs/next_steps.zh-CN.md`、`AGENTS.md` 与最终状态一致。
3. 记录最终 PDF、表格和图的输出位置。
4. 明确 T5 仍因目标模板未确定而 blocked。

最终复现命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables
python -m unimib_missing_fall.paper_figures --output-dir runs\paper_figures
python -m compileall src tests
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build docs\paper_latex\main.tex
```

最终产物位置：

- `docs/paper_latex/main.tex`
- `docs/paper_latex/references.bib`
- `runs/paper_build/main.pdf`
- `runs/paper_tables/`
- `runs/paper_figures/`

说明：当前通用 `article` 论文包已完成投稿前评审版本；Tectonic 编译仍有非致命 Fontconfig / Underfull hbox warning，但 PDF 可正常生成。

## 已完成：Elsevier BSPC 投稿模板适配

当前第一正式投稿版本确定为 Elsevier `Biomedical Signal Processing and Control`，通用
`article` 版作为母版保留。

已新增 BSPC 投稿版目录：

```text
docs/paper_latex_elsevier_bspc/
```

该目录包含 `main.tex`、Elsevier 官方 `elsarticle.cls`、`elsarticle-num.bst`、
`references.bib`、4 个表格片段和 2 个 PDF 图。BSPC 版 `main.tex` 不再依赖
`runs/` 或上级目录路径，便于后续按 Elsevier Editorial Manager 要求打包源文件。

编译命令：

```powershell
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
```

输出：

```text
runs/paper_build_elsevier_bspc/main.pdf
```

仍需人工补齐：

1. 作者姓名、单位、通讯作者信息。
2. 投稿系统要求的 highlights、cover letter 或 graphical abstract，如果 BSPC 当前投稿流程要求。
3. 正式提交前按学校/单位要求再次核验 BSPC 的 SCIE/ESCI 状态、APC、版面和伦理声明要求。

## 后续可选：投稿前人工信息补齐

## 已完成：BSPC 投稿源码包打包

用户已确认投稿元信息先留空。当前已生成：

```text
runs/paper_submission_elsevier_bspc/bspc_source_package.zip
runs/paper_submission_elsevier_bspc/bspc_submission_preview.pdf
```

源码包内包含 BSPC 投稿版所需的 `main.tex`、`references.bib`、`elsarticle.cls`、
`elsarticle-num.bst`、4 个表格片段、2 个 PDF 图和 `README_SUBMISSION.md`。

验证命令：

```powershell
tar -tf runs\paper_submission_elsevier_bspc\bspc_source_package.zip
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
```

## 后续可选：投稿前人工信息补齐

如果继续推进，下一步应由用户提供作者与单位信息，或明确要求先生成声明/cover letter 占位文件。需要检查：

1. 作者顺序、单位和通讯作者邮箱。
2. Funding、Conflict of Interest、Data Availability、CRediT authorship contribution statement。
3. Elsevier 投稿系统是否要求 highlights、cover letter、declaration of competing interest 单独文件。
4. 图表是否需要根据 BSPC 最终 PDF 观感再微调。

## 暂停事项

- 暂停继续优化 v2 confidence loss，除非明确要把 v2 作为新一轮研究问题。
- 不要重跑或覆盖已有 `runs/` 结果；新增输出使用清晰的新目录名。
