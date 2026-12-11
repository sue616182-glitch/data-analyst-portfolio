# 基于 RFM 的电商客户价值分群

在清洗后的交易明细基础上构建 RFM 客户价值模型，通过 K-Means 完成客户分层，刻画各群体画像，并输出可连接 Tableau 的分群结果表。

## 一、项目背景

客户分层是客户运营的基础：不同活跃度、消费能力的客户需要匹配不同的运营动作。本项目基于公开在线零售交易数据，构建最近购买间隔（Recency）、购买频次（Frequency）、累计消费金额（Monetary）三类特征，结合聚类算法将客户划分为若干价值群体，对比各群体特征并给出对应的分层方向。

## 二、数据来源

- 沿用项目一清洗后的交易明细：`../01-ecommerce-sql-analysis/data/processed/cleaned_transactions.csv`
- 原始数据集为 UCI Online Retail II（英国在线零售，2009–2011 交易明细）
- 数据文件已在 `.gitignore` 中排除，不随仓库上传

## 三、目录结构

```
02-rfm-customer-segmentation/
├── README.md                     # 项目说明（本文件）
├── requirements.txt              # Python 依赖
├── main.py                       # 一键串联：特征构建→选 K→分群→画像→出表出图
├── data/
│   └── processed/                # 分群结果表（不入库）
├── src/
│   ├── config.py                 # 路径与全局配置
│   ├── rfm.py                    # RFM 特征、选 K、K-Means 分群与群体画像
│   └── visualize.py              # 图表输出
└── outputs/
    └── figures/                  # 生成的图表
```

## 四、快速开始

```bash
# 1. 安装依赖（建议先建虚拟环境）
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 确认项目一清洗后的交易明细可用
#    路径见 src/config.py 中的 INPUT_DATA

# 3. 运行全流程
python3 main.py
```

运行后：
- 客户分群明细保存到 `data/processed/customer_segments.csv`
- 群体汇总保存到 `data/processed/segment_summary.csv`
- 图表输出到 `outputs/figures/`（K 值评估、群体规模、RFM 对比、分群散点）

## 五、分析方法

1. **RFM 特征构建**：按客户聚合最近购买间隔、下单次数、累计消费金额，并补充客单价、活跃时长等辅助特征。
2. **偏态处理与标准化**：R/F/M 分布右偏明显，先做 `log1p` 对数压缩，再标准化后进入聚类。
3. **分群数选择**：遍历 K=2~8，对比簇内平方和（肘部法）与轮廓系数；在 K≥3 的可解释区间内选取轮廓系数最高的分群数。
4. **K-Means 分群**：对标准化特征聚类，生成群体标签。
5. **群体画像**：汇总各群体人数、占比与 R/F/M、客单价均值，依据相对水平映射为可读群体标签。

## 六、分群结果（UCI Online Retail II）

共覆盖 **5,853 名客户**，选定分群数 **K=4**。

| 群体 | 人数 | 占比 | 平均间隔（天） | 平均频次 | 平均消费金额 | 平均客单价 |
|---|---:|---:|---:|---:|---:|---:|
| 高价值客户 | 1,184 | 20.2% | 27.8 | 19.2 | 10,650.8 | 560.7 |
| 中等潜力客户 | 1,452 | 24.8% | 226.8 | 5.1 | 1,925.9 | 470.9 |
| 近期新客 | 1,248 | 21.3% | 28.3 | 3.0 | 841.1 | 313.5 |
| 沉睡流失客户 | 1,969 | 33.6% | 393.0 | 1.4 | 317.7 | 249.5 |

## 七、群体特征与分层方向

| 群体 | 特征 | 分层方向 |
|---|---|---|
| 高价值客户 | 近期活跃、频次高、贡献金额最大 | 会员权益维系、交叉销售、专属服务 |
| 中等潜力客户 | 频次与金额处于中游，已较长时间未回购 | 提升复购频次与客单价，组合推荐、复购提醒 |
| 近期新客 | 刚完成购买、频次与金额尚低 | 引导二次购买，新手权益与品类推荐 |
| 沉睡流失客户 | 间隔最久、频次与金额最低 | 召回触达与优惠唤醒，结合流失预警判断是否继续投入 |

## 八、Tableau 看板

代码侧导出两张供 Tableau 连接的表：

- `customer_segments.csv`：客户明细（客户 ID、R/F/M、客单价、活跃时长、群体标签）
- `segment_summary.csv`：群体汇总（群体规模、占比、RFM 与客单价均值）

在 Tableau Public 中连接上述表格并转为数据提取（Extract）后，可搭建以下视图：

- 群体规模与占比
- 各群体 R/F/M 对比
- 客户频次与消费金额分布（按群体着色）

发布到 Tableau Public 的看板链接见下方；本地分析图表保留在 `outputs/figures/` 作为静态展示。

- Tableau 看板：https://public.tableau.com/views/RFM_17970017126820/1?:language=zh-CN

## 九、技术栈

- **Python**：Pandas、NumPy、Scikit-learn（K-Means / StandardScaler）、SciPy
- **可视化**：Matplotlib、Seaborn
- **分析方法**：RFM 模型、对数压缩、标准化、肘部法、轮廓系数、客户分群与画像
- **看板**：Tableau Public
