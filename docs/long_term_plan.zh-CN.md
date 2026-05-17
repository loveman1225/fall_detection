# 长线规划：英文 LaTeX 投稿稿收尾

本文档用于管理从当前状态到“可投稿前评审的英文 LaTeX 论文包”的长线任务。后续 AI 每次开始论文收尾相关任务时，应先读 `AGENTS.md`，再读本文档，并在完成任务后更新本文档的状态、判断和进度记录。

## 最终预期

最终交付物是一套可投稿前评审的英文 LaTeX 论文包，而不是继续刷模型分数。

完成标准：

1. `docs/paper_latex/main.tex` 能用 Codex bundled Tectonic 编译为 `runs/paper_build/main.pdf`。
2. `docs/paper_latex/references.bib` 不再包含 placeholder，正文引用真实文献。
3. 论文包含 Abstract、Introduction、Related Work、Method、Experimental Setup、Results、Discussion、Conclusion。
4. 表格来自 `runs/paper_tables/`，图来自 `runs/paper_figures/`，数字可追溯。
5. 结论保持克制：强调整体 macro-F1 和高缺失鲁棒性提升，同时承认 `falling_obstacle`、`falling_syncope`、`falling_left` 等类别存在 trade-off。
6. 不新增未经实验支持的模型 claim；不把 v2 confidence 写成主模型。
7. `docs/reproducibility.zh-CN.md` 和 `AGENTS.md` 已同步记录最终复现方式和关键产物。

## 使用规则

### 每次任务开始前

1. 先读 `AGENTS.md`。
2. 再读本文档的“当前状态”“任务看板”“执行记录”。
3. 如果任务涉及论文结论，再读 `docs/model_decision.zh-CN.md` 和 `docs/paper_draft.zh-CN.md`。
4. 如果任务涉及表格、图或编译，再读 `docs/reproducibility.zh-CN.md`。

### 每次任务完成后

AI 必须更新本文档：

1. 在“任务看板”中更新对应任务状态。
2. 在“执行记录”中追加日期、完成内容、验证方式和剩余风险。
3. 如果当前事实改变，应判断是否需要修改、合并、取消或新增任务。
4. 修改任务时必须写明原因；不要无痕删除任务。

### 任务删改规则

允许删改任务，但必须可追溯：

- 如果任务已被其他任务覆盖，状态改为 `merged`，并说明合并到哪个任务。
- 如果任务不再需要，状态改为 `cancelled`，并说明取消原因。
- 如果任务暂时不做，状态改为 `deferred`，并说明触发条件。
- 如果新增任务，必须说明新增依据，例如新发现的编译问题、投稿模板要求或用户新目标。

不要把旧任务直接从文档中删除，除非用户明确要求清理历史。

## 状态定义

- `pending`：未开始，且仍然需要做。
- `in_progress`：正在做。任一时刻原则上只应有一个主任务处于此状态。
- `done`：已完成，并记录了验证方式。
- `blocked`：被外部信息阻塞，例如目标期刊模板未确定。
- `deferred`：暂缓，不影响当前主线完成。
- `merged`：已合并到其他任务。
- `cancelled`：不再执行，必须写明原因。

## 当前状态

截至 2026-05-16，已完成：

1. 主模型确定为 `configs/unimib_tcn_no_reconstruction.yaml`，论文命名为 **Mask-aware TCN Classifier**。
2. no-reconstruction 三种子 per-class 证据已完成。
3. 四张论文表已生成到 `runs/paper_tables/`。
4. 两张论文图已生成到 `runs/paper_figures/`。
5. 英文 LaTeX 草稿已生成：`docs/paper_latex/main.tex`。
6. Tectonic 已成功编译出 `runs/paper_build/main.pdf`。
7. 真实参考文献已替换，Related Work 已扩写，英文全文已完成一轮术语和语气润色，图表与正文论断一致性审查已完成，最终复现与归档已完成；用户已指定 Elsevier BSPC 作为第一正式投稿版本，BSPC `elsarticle` 版本已生成并编译通过。

## 任务看板

| ID | 状态 | 优先级 | 任务 | 完成标准 | 依赖 |
|---|---|---:|---|---|---|
| T1 | done | P0 | 替换真实参考文献 | `references.bib` 中无 placeholder；`main.tex` 正文引用真实文献；PDF 编译通过 | 无 |
| T2 | done | P0 | 扩写 Related Work | Related Work 覆盖 IMU 跌倒识别、缺失时序建模、mask-aware/missingness indicator、重建辅助学习；引用真实文献 | T1 |
| T3 | done | P0 | 英文全文润色 | Abstract 到 Conclusion 语气一致、术语统一、无过度 claim；核心数字与表格一致 | T2 |
| T4 | done | P0 | 图表与论断一致性审查 | 所有正文数字可追溯到 `runs/paper_tables/`；图表 caption 与正文一致；明确 trade-off | T3 |
| T5 | done | P1 | 投稿模板适配 | 目标期刊/会议确定后，切换模板并调整表格、图、参考文献格式 | 用户提供目标模板 |
| T6 | done | P1 | 最终复现与归档 | `docs/reproducibility.zh-CN.md`、`docs/next_steps.zh-CN.md`、`AGENTS.md` 与最终状态一致；PDF 重新编译通过 | T4，T5 如已确定模板 |
| T7 | deferred | P2 | 第二公开 IMU 数据集外部验证 | 仅当投稿目标要求更强泛化证据时启动 | 用户明确要求或投稿反馈 |
| T8 | deferred | P2 | 重新设计 v2 confidence | 仅当用户决定开启新研究分支时启动 | 用户明确要求 |
| T9 | merged | P0 | 确认 SCI/SCIE 首投与备选期刊 | 首投目标已由用户指定为 Elsevier BSPC；备选期刊筛选暂不作为当前任务，后续需要时另行恢复或新增任务 | 用户确认目标优先级 |
| T10 | done | P1 | 打包 Elsevier BSPC 投稿源码包 | 在元信息暂留占位的前提下，生成 BSPC 源码 zip 和预览 PDF；记录包内文件和剩余人工补齐项 | T5 |

## 推荐执行顺序

1. 当前通用 `article` 母版、Elsevier BSPC 第一正式版本和 BSPC 投稿源码包均已完成验证。
2. 后续若用户提供作者信息、投稿反馈、备选期刊要求或新的目标模板，再新增相应任务。

## 关键约束

1. 不继续优化 v2 confidence loss，除非用户明确要求。
2. 不重跑真实训练实验，除非发现结果不可追溯或用户明确要求。
3. 不覆盖旧 `runs/` 实验结果；新增输出使用清晰目录。
4. 不把 baseline 的单次评估写成和 TCN 三种子结果完全同类的严格比较。
5. 不写“全面提升”；必须保留类别 trade-off。
6. 英文稿可先使用通用 `article`，目标期刊/会议确定后再套模板。

## 执行记录

### 2026-05-16

- 建立本文档作为论文收尾长线规划入口。
- 当前剩余主线被整理为 T1-T6；第二数据集验证和 v2 confidence 重新设计被列为 deferred，避免干扰当前投稿稿收尾。
- 后续 AI 完成任一任务后，应回到本文档更新任务状态、执行记录和必要的任务删改说明。
- 完成 T1：已用真实文献替换 `docs/paper_latex/references.bib` 中的 placeholder，并在 `docs/paper_latex/main.tex` 正文中改用真实 citation key；参考文献覆盖 UniMiB-SHAR、wearable fall detection、缺失时序/missingness indicator、TCN sequence modeling 和多任务 conflict。
- 验证方式：`rg -n "placeholder|Placeholder|Replace with" docs\paper_latex` 无匹配；使用 Codex bundled Tectonic 重新编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf` 成功。
- 剩余风险：当前 `main.tex` 为保证离线 Tectonic 编译稳定，仍使用手写 `thebibliography`；`references.bib` 已同步保留真实 BibTeX，目标模板确定后可再切换为模板要求的 BibTeX/BibLaTeX 流程。下一步建议执行 T2：扩写 Related Work。
- 完成 T2：已扩写 `docs/paper_latex/main.tex` 的 Related Work，分为 wearable fall recognition、missing time series and observation masks、reconstruction objectives and auxiliary-task conflict 三个小节；新增 BRITS 与 uncertainty weighting 参考文献，并同步更新 `docs/paper_latex/references.bib` 和手写 `thebibliography`。
- 验证方式：检查 `\cite{...}` 与 `\bibitem{...}` 对应关系；使用 Codex bundled Tectonic 重新编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf` 成功。
- 剩余风险：Related Work 已覆盖 T2 要求，但英文全文仍需整体术语、语气和 claim 一致性润色。下一步建议执行 T3：英文全文润色。
- 完成 T3：已对 `docs/paper_latex/main.tex` 从 Abstract 到 Conclusion 做一轮英文全文润色，统一 Mask-aware TCN Classifier、no-reconstruction、confidence-guided variant 等术语；删除或替换 `draft`、`best current`、`current full version`、`final narrative` 等过程语气；baseline 对比改为更克制的 reference baseline 表述。
- 验证方式：用 `rg` 检查 placeholder 和过程语气残留；使用 Codex bundled Tectonic 重新编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf` 成功。
- 剩余风险：本轮只做全文润色，没有逐项追溯表格、图、caption 与正文所有论断；下一步建议执行 T4：图表与论断一致性审查。
- 完成 T4：已核对 `docs/paper_latex/main.tex` 中核心数字与 `runs/paper_tables/` 一致，确认 baseline 不是 clean-test 三种子严格同类比较，并强化图表 caption 与正文说明；`src/unimib_missing_fall/paper_tables.py` 的 LaTeX caption 文案已同步调整并重新生成 `runs/paper_tables/`。
- 验证方式：运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables`、`python -m compileall src tests`、Codex bundled Tectonic 编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf`，并用 `rg` 检查核心数字、caption、baseline single-split 说明和 trade-off 关键词。
- 剩余风险：尚未按具体投稿模板调整版式；T5 仍因目标期刊/会议未确定而 blocked。随后已执行 T6：最终复现与归档。
- 完成 T6：已对当前通用 `article` 英文论文包执行最终复现与归档，重新生成 `runs/paper_tables/` 和 `runs/paper_figures/`，并重新编译 `runs/paper_build/main.pdf`。
- 验证方式：运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables`、`$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_figures --output-dir runs\paper_figures`、`python -m compileall src tests`、Codex bundled Tectonic 编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf`；同时检查最终表格、图和 PDF 文件均存在。
- 剩余风险：Tectonic 编译仍有非致命 Fontconfig/Underfull hbox warning；T5 仍因目标期刊/会议未确定而 blocked。下一步只有在用户提供目标模板或新投稿要求后再执行模板适配。
- 完成 SCI/SCIE 投稿方向初筛：当前稿件更适合工程/生医信号/可穿戴传感器方向的中等难度 SCIE 期刊，而不是高门槛临床或顶级生医信息学期刊；建议候选包括 `Biomedical Signal Processing and Control`、`IEEE Sensors Journal`、`Sensors`、`Medical & Biological Engineering & Computing`、`Medical Engineering & Physics`，并把 `Scientific Reports` 或 `IEEE Access` 作为保底/快速路径。
- 验证方式：查阅期刊官网、出版商页面、IEEE title list/期刊页面以及 Web of Science/Clarivate 公开说明；剩余风险是期刊 SCI/SCIE/ESCI 状态、分区和 APC 会变化，正式投稿前必须用 Clarivate Master Journal List 和学校认可目录逐项核验。下一步建议执行 T9，确定首投与备投顺序后再执行 T5 模板适配。
- 完成 T5：用户指定“以 Elsevier BSPC 投稿格式作为第一正式版本；通用 article 版作为母版保留”。已保留 `docs/paper_latex/main.tex` 通用母版，并新增 `docs/paper_latex_elsevier_bspc/` 作为 Elsevier BSPC 投稿版；T9 合并到本次目标确认，不再作为当前待办。
- T5 产物：`docs/paper_latex_elsevier_bspc/main.tex` 使用 `elsarticle`、`\journal{Biomedical Signal Processing and Control}`、`\begin{frontmatter}`、`\begin{keyword}`、`elsarticle-num` 参考文献样式；同目录包含 `elsarticle.cls`、`elsarticle-num.bst`、`references.bib`、4 个表格片段和 2 个 PDF 图，避免投稿源码依赖子目录路径。
- 验证方式：已使用 Codex bundled Tectonic 编译 `docs\paper_latex_elsevier_bspc\main.tex` 到 `runs\paper_build_elsevier_bspc\main.pdf` 成功；已用 `rg` 确认 BSPC 版 `main.tex` 不再引用 `runs/` 或上级目录路径。
- 剩余风险：BSPC 版本作者姓名、单位、通讯作者信息仍为占位；Tectonic 编译有非致命 Fontconfig 与少量 hbox warning。后续需在正式提交前补齐作者信息，并按最终 Elsevier Editorial Manager 要求上传源文件。

### 2026-05-17

- 完成 T10：用户确认投稿元信息先留空；已新增 `docs/paper_latex_elsevier_bspc/README_SUBMISSION.md`，说明 BSPC 源码包内容和作者/单位/基金/利益冲突/数据可用性等占位项，并生成 `runs/paper_submission_elsevier_bspc/bspc_source_package.zip` 与 `runs/paper_submission_elsevier_bspc/bspc_submission_preview.pdf`。
- 验证方式：使用 `tar -tf runs\paper_submission_elsevier_bspc\bspc_source_package.zip` 检查源码包包含 `main.tex`、`references.bib`、`elsarticle.cls`、`elsarticle-num.bst`、4 个表格片段、2 个 PDF 图和 `README_SUBMISSION.md`；重新用 Codex bundled Tectonic 编译 BSPC 版 PDF 成功。
- 剩余风险：源码包仍故意保留作者元信息占位；正式投稿前必须补齐作者、单位、通讯作者、Funding、Conflict of Interest、Data Availability、CRediT 等信息，并按 Editorial Manager 当次要求检查是否需要 highlights、cover letter、graphical abstract 或 declaration 文件。
