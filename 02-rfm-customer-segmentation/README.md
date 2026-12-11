# 02 · 基于 RFM 的电商客户价值分群

## 项目目标

在交易数据基础上构建 RFM 客户价值模型，结合 K-Means 对客户分层，刻画各群体画像，并为差异化营销与流失召回提供数据依据。

## 分析内容

- **特征构建**：R（最近购买间隔）、F（购买频次）、M（累计消费金额），标准化与偏态处理
- **客户分群**：K-Means 聚类，肘部法 / 轮廓系数确定分群数
- **画像与策略**：各群体消费频次、客单价、活跃度特征，匹配复购激励 / 流失召回建议
- **可视化交付**：Streamlit / Tableau 可交互分群看板

## 技术栈

Python、Pandas、Scikit-learn（K-Means）、Matplotlib / Seaborn、Streamlit / Tableau

## 关联

基础 RFM 分群结果已在 [01-ecommerce-sql-analysis](../01-ecommerce-sql-analysis/) 中实现，本项目在此基础上补充客户画像、运营策略与交互看板。
