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

## 已完成：缺失协议审计

已新增缺失率审计入口，用于统计 legacy `point/block/channel/mixed` 在不同标称
`rate` 下的实际缺失比例：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.audit_missingness --output-dir runs\missingness_audit
```

输出位置：

```text
runs/missingness_audit/missingness_audit.csv
runs/missingness_audit/missingness_audit_by_seed.csv
runs/missingness_audit/manifest.json
```

当前审计结论：`point` 与标称 rate 基本一致；`block` 略高但未超过默认 `0.03`
阈值；`channel` 在多个 rate 下超阈值，`mixed` 在 `0.1`、`0.2`、`0.6`
超阈值。当前论文结果应先视为 legacy missingness protocol 下的结果，不直接作废。

## 已完成：calibrated 缺失协议修复

已保留 legacy 协议不变，并新增 calibrated 协议。旧配置、旧 checkpoint 和旧 `runs/`
结果仍对应 legacy missingness protocol；后续重跑应显式使用 calibrated 配置。

新增主模型 calibrated 配置：

```text
configs/unimib_tcn_no_reconstruction_calibrated.yaml
```

calibrated 审计命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.audit_missingness --protocol calibrated --output-dir runs\missingness_audit_calibrated
```

当前完整 calibrated 审计结果显示，`point/block/channel/mixed` 在 `0.1-0.6`
各 rate 下均未超过默认 `0.03` 偏差阈值。

synthetic 训练 smoke test：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --synthetic --epochs 1 --output-dir runs\smoke_no_recon_calibrated
```

## 已完成：seed 与评估一致性审查

已新增稳定缺失 seed 规则，使主评估和 per-class 分析可追溯到同一组随机缺失样本。

主评估示例：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs\smoke_no_recon_calibrated\best.pt --synthetic --missing-seed-base 42 --output-dir runs\smoke_seed_consistency_eval
```

per-class 分析示例：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\smoke_no_recon_calibrated\best.pt --synthetic --missing-kind mixed --missing-rate 0.6 --missing-seed-base 42 --output-dir runs\smoke_seed_consistency_analysis_mixed06
```

验证结果：上述两条命令对 `mixed 0.6` 均使用 `missing_seed=406042`，macro-F1
均为 `0.03681035167103279`。

## 已完成：数据与 split 审查

已扩展 split 审查入口，输出 subject overlap、类别覆盖、fall/ADL 分布和 train-only
standardization 摘要。

真实数据审查命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.inspect_split --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --output-dir runs\split_audit_real
```

输出位置：

```text
runs/split_audit_real/split_class_coverage.csv
runs/split_audit_real/split_group_distribution.csv
runs/split_audit_real/split_summary.json
runs/split_audit_real/split_subjects.json
runs/split_audit_real/standardization_summary.json
```

当前结论：真实数据 `11771` 条、30 名受试者；当前 subject split 为
train/val/test `7365/1994/2412` 条、`19/5/6` 名受试者；三组 subject 无交叉；
17 类在三个 split 中均有样本；fall 比例约为 train `0.3503`、val `0.3791`、
test `0.3549`。标准化统计量使用 train split 拟合，train 标准化后均值和方差误差接近 0。

## 已完成：指标、聚合与论文表审查

已完成指标、聚合键和论文表来源追溯审查：

1. `fall_recall` 与 `fall_precision` 使用 `FALL_CLASS_IDS = {9, ..., 16}`，
   按 fall/non-fall 二分类 group 计算。
2. `aggregate_results.py` 现在按 `(kind, rate, protocol)` 聚合，避免 legacy 与
   calibrated 结果混入同一个 mean/std。
3. `paper_tables.py` 会在真实生成时写出论文表来源 trace：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables
```

新增输出：

```text
runs/paper_tables/source_trace.json
```

该文件记录完整测试主表、高缺失鲁棒性表、baseline 对比表和 class trade-off 表读取的
`runs/` 源文件，并明确 baseline 是 single split reference。

## 已完成：calibrated 真实实验重跑决策

当前审查链路已覆盖缺失协议、seed、split、指标、聚合和论文表 trace。已新增：

```text
docs/calibrated_rerun_plan.zh-CN.md
configs/unimib_tcn_no_reconstruction_calibrated.yaml
configs/unimib_tcn_calibrated.yaml
configs/unimib_tcn_no_mask_calibrated.yaml
```

决策结论：建议重跑 calibrated 真实实验，但分阶段执行。

1. 先跑 no-reconstruction calibrated seed42 pilot。
2. pilot 稳定后再跑 no-reconstruction、v1 masked TCN、no-mask 三个 TCN 配置的 seeds `35/42/118`。
3. baseline calibrated 作为 single split reference 重跑。
4. v2 confidence 暂不纳入 calibrated 最小矩阵。

## 已完成：calibrated pilot 真实重跑

已完成 no-reconstruction calibrated seed42 pilot 训练与完整缺失评估：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --seed 42 --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed42
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed42\best.pt --data . --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed42_eval
```

输出位置：

```text
runs/unimib_real_tcn_no_reconstruction_calibrated_seed42/
runs/unimib_real_tcn_no_reconstruction_calibrated_seed42_eval/
```

关键结果：

| setting | macro-F1 | fall recall |
|---|---:|---:|
| clean test | 0.6100 | 0.9907 |
| block 0.6 | 0.4159 | 0.9077 |
| mixed 0.6 | 0.4863 | 0.9498 |

`mixed 0.6` 使用 `protocol=calibrated` 与 `missing_seed=406042`。pilot 链路稳定，但该结果只是 seed42 单次结果，不能替代三种子正式统计。

## 已完成：calibrated 最小正式矩阵重跑

已按 `docs/calibrated_rerun_plan.zh-CN.md` 完成最小正式矩阵：

1. no-reconstruction calibrated seeds `35/42/118`。
2. v1 masked TCN calibrated seeds `35/42/118`。
3. no-mask calibrated seeds `35/42/118`。
4. 每个 checkpoint 完成完整缺失评估，并用 `aggregate_results` 生成 calibrated 三种子 summary。

输出位置：

```text
runs/unimib_real_tcn_no_reconstruction_calibrated_seed35/
runs/unimib_real_tcn_no_reconstruction_calibrated_seed42/
runs/unimib_real_tcn_no_reconstruction_calibrated_seed118/
runs/unimib_real_tcn_no_reconstruction_calibrated_seed35_eval/
runs/unimib_real_tcn_no_reconstruction_calibrated_seed42_eval/
runs/unimib_real_tcn_no_reconstruction_calibrated_seed118_eval/
runs/unimib_real_tcn_no_reconstruction_calibrated_3seed_summary/

runs/unimib_real_tcn_calibrated_seed35/
runs/unimib_real_tcn_calibrated_seed42/
runs/unimib_real_tcn_calibrated_seed118/
runs/unimib_real_tcn_calibrated_seed35_eval/
runs/unimib_real_tcn_calibrated_seed42_eval/
runs/unimib_real_tcn_calibrated_seed118_eval/
runs/unimib_real_tcn_calibrated_3seed_summary/

runs/unimib_real_tcn_no_mask_calibrated_seed35/
runs/unimib_real_tcn_no_mask_calibrated_seed42/
runs/unimib_real_tcn_no_mask_calibrated_seed118/
runs/unimib_real_tcn_no_mask_calibrated_seed35_eval/
runs/unimib_real_tcn_no_mask_calibrated_seed42_eval/
runs/unimib_real_tcn_no_mask_calibrated_seed118_eval/
runs/unimib_real_tcn_no_mask_calibrated_3seed_summary/
```

关键三种子结果：

| model | clean macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
|---|---:|---:|---:|---:|
| no-reconstruction calibrated | 0.5970 ± 0.0217 | 0.4898 ± 0.0301 | 0.4198 ± 0.0295 | 0.4895 ± 0.0352 |
| v1 masked TCN calibrated | 0.5946 ± 0.0394 | 0.4720 ± 0.0322 | 0.4246 ± 0.0355 | 0.4641 ± 0.0481 |
| no-mask calibrated | 0.6014 ± 0.0065 | 0.4468 ± 0.0190 | 0.3853 ± 0.0252 | 0.3606 ± 0.0308 |

## 已完成：calibrated baseline single split reference

已完成 calibrated baseline single split reference。baseline 仍只能写作 single split reference，不应写成与 TCN 三种子同级的严格统计比较。

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.baseline --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --classifier logreg --output-dir runs\unimib_real_baseline_logreg_calibrated_full
python -m unimib_missing_fall.baseline --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --classifier rf --output-dir runs\unimib_real_baseline_rf_calibrated_full
```

输出位置：

```text
runs/unimib_real_baseline_logreg_calibrated_full/
runs/unimib_real_baseline_rf_calibrated_full/
```

关键结果：

| baseline | best macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
|---|---:|---:|---:|---:|
| logreg calibrated | 0.1897 | 0.1633 | 0.1654 | 0.1897 |
| RF + linear calibrated | 0.5081 | 0.3888 | 0.3286 | 0.4928 |

## 已完成：calibrated 结果整合决策

已汇总 calibrated TCN 与 calibrated baseline，并在 `paper_tables.py` 中新增 calibrated 专用表格输出。当前决定是：先保留 legacy 表为原始可复现实验结果，同时把 calibrated 表作为缺失协议审查后的敏感性分析或修订版主表候选；暂不直接覆盖 BSPC 投稿稿。

新增输出：

```text
runs/paper_tables/calibrated_tcn_clean_test.csv
runs/paper_tables/calibrated_high_missing_robustness.csv
runs/paper_tables/calibrated_baseline_comparison.csv
runs/paper_tables/latex/calibrated_tcn_clean_test.tex
runs/paper_tables/latex/calibrated_high_missing_robustness.tex
runs/paper_tables/latex/calibrated_baseline_comparison.tex
```

写作结论收窄：

1. no-mask calibrated 的 clean macro-F1 略高于 no-reconstruction calibrated，因此不能写“mask-aware clean test 绝对最优”。
2. no-reconstruction calibrated 在 `mixed 0.6` 和 `point 0.6` 上高于 no-mask，并且 `mixed 0.6` 高于 v1 masked TCN，可支撑“显式 mask-aware 分类在高缺失尤其 mixed 缺失下更稳”。
3. `block 0.6` 下 v1 masked TCN calibrated 略高于 no-reconstruction calibrated，必须保留 trade-off。
4. calibrated baseline 只能作为 single split reference，不进入 TCN 三种子主表。

## 下一步：BSPC 稿件 calibrated 修订

如果确认采用 calibrated 结果进入正式稿，下一步应更新 Elsevier BSPC 版：

1. 选择是否把 calibrated 表作为主表，legacy 表作为审查前/补充复现结果。
2. 更新 `docs/paper_latex_elsevier_bspc/main.tex` 的 Results、Discussion、Limitations 和表格 `\input`。
3. 重新复制或生成需要的 calibrated LaTeX 表片段到 BSPC 源目录。
4. 重新编译 `runs/paper_build_elsevier_bspc/main.pdf` 并更新投稿源码包。

## 暂停事项

- 暂停继续优化 v2 confidence loss，除非明确要把 v2 作为新一轮研究问题。
- 不要重跑或覆盖已有 `runs/` 结果；新增输出使用清晰的新目录名。
## 已完成：BSPC 稿件 calibrated 修订

已将 calibrated sensitivity analysis 纳入 Elsevier BSPC 正式稿候选版本。legacy 表仍作为原始可复现实验结果保留，calibrated 表作为缺失协议审查后的敏感性分析进入 BSPC 稿件。

已更新内容：

1. `docs/paper_latex_elsevier_bspc/main.tex` 的 Abstract、Experimental setup、Results、Discussion、Limitations 和 Conclusion。
2. 将 calibrated LaTeX 表片段复制到 `docs/paper_latex_elsevier_bspc/`。
3. 更新 `docs/paper_latex_elsevier_bspc/README_SUBMISSION.md`，明确 legacy 与 calibrated 表片段。
4. 重新生成 BSPC 预览 PDF 与 calibrated 源码包。

新增/更新产物：

```text
docs/paper_latex_elsevier_bspc/calibrated_tcn_clean_test.tex
docs/paper_latex_elsevier_bspc/calibrated_high_missing_robustness.tex
docs/paper_latex_elsevier_bspc/calibrated_baseline_comparison.tex
runs/paper_build_elsevier_bspc/main.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

验证命令：

```powershell
C:\Users\16846\.codex\.tmp\bundled-marketplaces\openai-bundled\plugins\latex\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip
```

说明：旧目录 `runs/paper_submission_elsevier_bspc/` 中的 zip/PDF 当前被系统占用或锁定，未强行覆盖；本次修订输出到新的 `runs/paper_submission_elsevier_bspc_calibrated/`。

## 已完成：calibrated per-class trade-off 分析

BSPC 修订稿曾说明 calibrated per-class/confusion 存在缺口；目前该缺口已补齐。no-reconstruction calibrated 在 `mixed 0.3` 和 `mixed 0.6` 下的三种子 per-class F1 与 confusion matrix 已生成，尚未替换或补充当前论文中的 legacy trade-off 表。

建议命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed35\best.pt --data . --missing-kind mixed --missing-rate 0.3 --missing-seed-base 35 --output-dir runs\analysis_no_recon_calibrated_seed35_mixed03
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed42\best.pt --data . --missing-kind mixed --missing-rate 0.3 --missing-seed-base 42 --output-dir runs\analysis_no_recon_calibrated_seed42_mixed03
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed118\best.pt --data . --missing-kind mixed --missing-rate 0.3 --missing-seed-base 118 --output-dir runs\analysis_no_recon_calibrated_seed118_mixed03
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed35\best.pt --data . --missing-kind mixed --missing-rate 0.6 --missing-seed-base 35 --output-dir runs\analysis_no_recon_calibrated_seed35_mixed06
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed42\best.pt --data . --missing-kind mixed --missing-rate 0.6 --missing-seed-base 42 --output-dir runs\analysis_no_recon_calibrated_seed42_mixed06
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed118\best.pt --data . --missing-kind mixed --missing-rate 0.6 --missing-seed-base 118 --output-dir runs\analysis_no_recon_calibrated_seed118_mixed06
```

聚合命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.aggregate_per_class runs\analysis_no_recon_calibrated_seed35_mixed03\per_class_metrics.csv runs\analysis_no_recon_calibrated_seed42_mixed03\per_class_metrics.csv runs\analysis_no_recon_calibrated_seed118_mixed03\per_class_metrics.csv --output-dir runs\analysis_no_recon_calibrated_mixed03_3seed_summary
python -m unimib_missing_fall.aggregate_per_class runs\analysis_no_recon_calibrated_seed35_mixed06\per_class_metrics.csv runs\analysis_no_recon_calibrated_seed42_mixed06\per_class_metrics.csv runs\analysis_no_recon_calibrated_seed118_mixed06\per_class_metrics.csv --output-dir runs\analysis_no_recon_calibrated_mixed06_3seed_summary
```

输出位置：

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

关键 calibrated `mixed 0.6` per-class 结果：

| class | F1 mean ± std | recall mean ± std |
|---|---:|---:|
| running | 0.9224 ± 0.0282 | 0.9192 ± 0.0079 |
| jumping | 0.8114 ± 0.0938 | 0.7235 ± 0.1157 |
| walking | 0.7911 ± 0.0804 | 0.9022 ± 0.0915 |
| falling_obstacle | 0.4892 ± 0.1450 | 0.5077 ± 0.2453 |
| falling_syncope | 0.2446 ± 0.0804 | 0.2581 ± 0.1370 |
| falling_left | 0.2278 ± 0.0537 | 0.2506 ± 0.1128 |

## 已完成：calibrated class trade-off 表接入论文

已新增紧凑版 calibrated class trade-off 表，作为 calibrated sensitivity check，不替代主 aggregate robustness 表，也不覆盖 legacy class trade-off 表。

新增/更新产物：

```text
runs/paper_tables/calibrated_class_tradeoff.csv
runs/paper_tables/calibrated_class_tradeoff.md
runs/paper_tables/latex/calibrated_class_tradeoff.tex
docs/paper_latex_elsevier_bspc/calibrated_class_tradeoff.tex
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

表格只展示 6 个代表类：

- 稳定 ADL 类：`walking`、`running`、`jumping`
- 困难跌倒细类：`falling_obstacle`、`falling_syncope`、`falling_left`

验证命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables
python -m compileall src tests
C:\Users\16846\.codex\.tmp\bundled-marketplaces\openai-bundled\plugins\latex\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip
```

下一步建议：补齐 BSPC 投稿元信息和 Editorial Manager 附加材料，包括作者、单位、通讯作者、Funding、Conflict of Interest、Data Availability、CRediT、highlights、cover letter 和 declaration。

## 已完成：BSPC calibrated 投稿产物同步与归档检查

已重新生成表格和图，同步 BSPC 源目录，重新编译 PDF，刷新 calibrated 投稿源码包，并生成归档检查目录。

最终取件路径：

```text
runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf
runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip
```

归档检查目录：

```text
runs/submission_archive_check_2026-05-19/
```

该目录包含：

```text
bspc_submission_preview_calibrated.pdf
bspc_source_package_calibrated.zip
paper_tables_source_trace.json
archive_manifest.json
```

归档说明文档：

```text
docs/submission_archive_check.zh-CN.md
```

执行过的同步与验证命令：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables
python -m unimib_missing_fall.paper_figures --output-dir runs\paper_figures
python -m compileall src tests
C:\Users\16846\.codex\.tmp\bundled-marketplaces\openai-bundled\plugins\latex\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip
tar -tf runs\submission_archive_check_2026-05-19\bspc_source_package_calibrated.zip
```

下一步建议：进入投稿元信息与附加材料补齐，不再新增实验或主表，除非投稿系统或审稿意见明确要求。
