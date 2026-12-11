# 数据分析项目集

一组基于公开数据集的数据分析项目，覆盖销售经营分析、客户价值分群与实验效果评估，技术链路包含 SQL 取数、Python 清洗与建模、统计分析与可视化。

## 项目列表

### 01 · 电商销售数据 SQL 业务洞察分析
[`01-ecommerce-sql-analysis/`](01-ecommerce-sql-analysis/)

基于 UCI Online Retail II 公开数据集（2009-12 ~ 2011-12），完成数据清洗、SQL 取数、经营指标分析、RFM 客户分群与可视化的完整链路。

- **数据规模**：77.7 万条交易明细，5,853 名客户，36,645 笔订单，复购率 72.3%
- **技术栈**：SQL、Python、Pandas、Scikit-learn（K-Means）、Matplotlib / Seaborn
- **关键产出**：月度收入趋势、Top 商品排行、4 类客户分群（高价值 / 中等活跃 / 近期新客 / 沉睡流失）

### 02 · 基于 RFM 的电商客户价值分群
[`02-rfm-customer-segmentation/`](02-rfm-customer-segmentation/)

基于清洗后的交易明细构建 RFM 客户价值模型，通过 K-Means 将 5,853 名客户分为高价值、中等潜力、近期新客、沉睡流失四类，刻画群体画像并给出分层方向，同时导出 Tableau 可连接的分群结果表。

### 03 · 营销活动 A/B 实验效果分析
[`03-ab-test-analysis/`](03-ab-test-analysis/)

对照实验组与对照组的转化表现，通过样本校验、比例假设检验与置信区间判断活动是否带来显著提升，并给出推广决策建议。

## 技术清单

| 类别 | 内容 |
|---|---|
| 取数与处理 | SQL 多表关联 / 聚合 / 窗口函数，Pandas 清洗与 EDA |
| 分析方法 | RFM 模型、客户分群（K-Means）、假设检验、置信区间、业务指标拆解 |
| 可视化 | Matplotlib、Seaborn、Tableau |
| 工具 | Git、Jupyter Notebook、Excel |

## 数据来源

本项目集使用的数据集均为公开数据，原始文件不随仓库上传，详见各项目 README 的数据获取说明。
