# 论文大纲

## 暂定题目

基于显式掩码感知时序分类的智能手机加速度多分类跌倒检测鲁棒方法

## 核心论点

当加速度信号存在随机点缺失、连续片段缺失、通道缺失或混合缺失时，显式输入
观测掩码的 TCN 分类器能够提升整体 macro-F1 和高缺失鲁棒性。重建辅助目标并
非稳定收益来源，在当前实验中反而弱于 no-reconstruction 主候选。

## 实验设计

- UniMiB-SHAR 17 类完整/缺失信号分类。
- 缺失率设置为 10% 到 60%。
- 使用 subject-independent evaluation，并报告 split 覆盖检查。
- 与 `logreg/RF + zero/mean/linear` baseline 对比。
- 消融 mask 输入和 reconstruction loss。
- 将 Confidence-Guided TCN 作为附录消融或 future work，而非主模型。
- 补充 no-reconstruction 在 `mixed 0.3` 和 `mixed 0.6` 下的三种子 per-class F1。

## 需要谨慎表述的风险

- no-reconstruction 整体更强，但 `falling_obstacle`、`falling_syncope`、
  `falling_left` 等跌倒细类存在下降。
- 不能写成“全面提升”，应写成“整体指标和多数缺失鲁棒性提升，同时存在类别
  trade-off”。
- v2 confidence 当前结果不足以支撑主模型贡献。

## 投稿方向

可考虑 Sensors、Biomedical Signal Processing and Control、IEEE Access、
Applied Sciences 等方向。正式投稿前需要重新核验最新 SCI/JCR 状态和版面费。
