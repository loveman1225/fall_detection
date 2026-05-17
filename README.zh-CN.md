# UniMiB-SHAR 缺失感知跌倒检测

本仓库实现了一个面向科研复现的实验框架，用于研究智能手机三轴加速度
数据存在缺失时的多分类跌倒检测问题。

主任务是在 UniMiB-SHAR 上进行 17 类分类：9 类日常活动和 8 类跌倒动作。
当前主候选模型是缺失感知的 masked TCN 分类模型，显式输入观测掩码来处理
缺失信号。第一轮完整实验显示，去掉重建辅助损失后的
`configs/unimib_tcn_no_reconstruction.yaml` 表现最好；原始带重建损失版本和
v2 confidence 版本保留为对照/消融。

主要研究内容包括：

- 基于不完整信号的活动/跌倒类型分类；
- 显式 mask 输入对缺失鲁棒性的作用；
- reconstruction loss 是否会与判别分类目标冲突；
- 对随机点缺失、连续片段缺失、通道缺失和混合缺失的鲁棒性。

## 项目结构

```text
configs/                    实验配置
docs/                       面向论文的说明和模型选择文档
scripts/                    命令封装脚本
src/unimib_missing_fall/    Python 源码包
tests/                      轻量单元测试和 smoke test
```

## 安装

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## 数据

本仓库不提交 UniMiB-SHAR 原始数据。当前本地实验使用的数据目录是项目根目录：

```text
C:\Users\16846\Desktop\fall-detection
```

其中包含：

```text
adl_extractedUniMiB.mat
fall_extractedUniMiB.mat
```

如果换到新机器，可以从官方数据集页面下载 MATLAB 文件，并把 ADL/Fall 双文件
放到任意清晰目录，再通过 `--data <目录>` 指定。

加载器期望能找到以下信息：

- `adl_data` 和 `fall_data`，或等价的数据矩阵；
- `adl_labels` 和 `fall_labels`，或等价标签向量；
- 可选的受试者编号。

由于公开镜像中的 `.mat` 变量名可能不同，可以先运行：

```powershell
python -m unimib_missing_fall.inspect_mat C:\Users\16846\Desktop\fall-detection\adl_extractedUniMiB.mat
```

查看文件中的键名和形状，再决定是否需要调整映射。

## 无数据快速测试

```powershell
python -m unimib_missing_fall.train --config configs/unimib_tcn_no_reconstruction.yaml --synthetic --epochs 1 --output-dir runs/smoke_no_recon
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs/smoke_no_recon/best.pt --synthetic --output-dir runs/smoke_no_recon_eval
python -m unimib_missing_fall.baseline --config configs/unimib_tcn_no_reconstruction.yaml --synthetic --output-dir runs/baseline_smoke
```

## 在 UniMiB-SHAR 上训练

```powershell
python -m unimib_missing_fall.train --config configs/unimib_tcn_no_reconstruction.yaml --data C:\Users\16846\Desktop\fall-detection --output-dir runs/unimib_real_tcn_no_reconstruction_new
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs/unimib_real_tcn_no_reconstruction_new/best.pt --data C:\Users\16846\Desktop\fall-detection --output-dir runs/unimib_real_tcn_no_reconstruction_new_eval
python -m unimib_missing_fall.baseline --config configs/unimib_tcn_no_reconstruction.yaml --data C:\Users\16846\Desktop\fall-detection --output-dir runs/unimib_real_baseline_new
```

## 研究默认设置

- 主划分：有受试者编号时优先使用 subject-independent split；
- 兜底划分：分层样本划分；
- 缺失类型：`point`、`block`、`channel`、`mixed`；
- 缺失率：`0.1, 0.2, 0.3, 0.4, 0.5, 0.6`；
- 主指标：macro-F1、balanced accuracy、weighted-F1、accuracy；
- 跌倒安全性指标：fall recall 和 fall precision。

模型选择见 [docs/model_selection.zh-CN.md](docs/model_selection.zh-CN.md)，
论文计划见 [docs/paper_outline.zh-CN.md](docs/paper_outline.zh-CN.md)，
实验日志见 [docs/experiment_log.zh-CN.md](docs/experiment_log.zh-CN.md)，
置信度补全模型规划见 [docs/confidence_imputation_plan.zh-CN.md](docs/confidence_imputation_plan.zh-CN.md)，
旧稿 Confidence-Bridge 的可复用经验见
[docs/confbridge_reference.zh-CN.md](docs/confbridge_reference.zh-CN.md)。
