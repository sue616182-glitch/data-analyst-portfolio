# 电商销售数据业务洞察分析

基于公开交易数据，完成 **SQL 取数 → 清洗 → 经营指标分析 → RFM 客户分群 → 可视化** 的完整链路。

## 一、项目背景

电商经营需要回答：收入趋势如何、哪些商品与客户贡献最大、哪些客户存在流失风险。本项目基于公开交易数据集，用 SQL 与 Python 完成多表取数、指标计算与客户分层，输出可支撑经营决策的结论与图表。

## 二、数据集获取

将数据集放入 `data/raw/`，并在 `src/config.py` 修改 `RAW_DATA_FILE`：

- **UCI Online Retail II**：英国在线零售 2009–2011 交易明细（默认使用，字段与脚本结构一致）
- **Olist Brazilian E-Commerce**（Kaggle：`olistbr/brazilian-ecommerce`）：9 张关系表、约 10 万订单，适合 SQL 多表关联练习

> 数据文件已在 `.gitignore` 中排除，不随仓库上传；README 记录数据来源与获取方式。

## 三、目录结构

```
01-ecommerce-sql-analysis/
├── README.md                     # 项目说明（本文件）
├── requirements.txt              # Python 依赖
├── main.py                       # 一键串联：加载→清洗→分析→分群→出图
├── data/
│   ├── raw/                      # 原始数据（不入库）
│   └── processed/                # 清洗后数据
├── sql/
│   └── business_questions.sql    # 业务问题 SQL：收入/商品/客单价/复购/RFM
├── src/
│   ├── config.py                 # 路径与全局配置
│   ├── load_data.py              # 数据加载（csv/xlsx）
│   ├── clean_data.py             # 清洗与金额特征构造
│   ├── analyze.py                # 经营指标 + RFM + K-Means 分群
│   └── visualize.py              # 图表输出
├── notebooks/
│   └── 01_eda.ipynb              # 探索性分析 Notebook
└── outputs/
    └── figures/                  # 生成的图表
```

## 四、快速开始

```bash
# 1. 安装依赖（建议先建虚拟环境）
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 放入数据集
#    将 online_retail_II.xlsx 复制到 data/raw/，
#    如文件名不同，修改 src/config.py 中的 RAW_DATA_FILE

# 3. 运行全流程
python3 main.py
```

运行后：
- 清洗结果保存到 `data/processed/cleaned_transactions.csv`
- 图表输出到 `outputs/figures/`（月度趋势、Top 商品、客户分群散点）

### 实际分析结果（UCI Online Retail II，2009-12 ~ 2011-12）

- 清洗后 **77.7 万条交易明细**，覆盖 **5,853 名客户、36,645 笔订单**，总销售额约 **1,708 万**，客户复购率 **72.3%**。
- RFM + K-Means 将客户分为 4 群：高价值 1,184 人（20.2%，平均累计消费约 1.07 万）、中等活跃 1,452 人（24.8%）、近期新客 1,248 人（21.3%）、沉睡流失 1,969 人（33.6%）。
- 销售额 Top 商品：REGENCY CAKESTAND 3 TIER、WHITE HANGING HEART T-LIGHT HOLDER、PAPER CRAFT, LITTLE BIRDIE 等。

## 五、分析的业务问题

| 维度 | 问题 | 对应代码 / SQL |
|---|---|---|
| 收入 | 月度销售额与订单量趋势如何？ | `analyze.monthly_revenue` / SQL #1 |
| 商品 | 哪些商品贡献收入最高？ | `analyze.top_products` / SQL #2 |
| 客户 | 客单价与复购情况如何？ | `analyze.customer_summary` / SQL #3、#4 |
| 分群 | 高价值/沉睡/流失风险客户如何划分？ | `analyze.compute_rfm` / `segment_customers` / SQL #5 |

## 六、技术栈

- **SQL**：多表 JOIN、CTE、窗口函数（RANK / ROW_NUMBER）、聚合与分组
- **Python**：Pandas、NumPy、Scikit-learn（K-Means / StandardScaler）、SciPy
- **可视化**：Matplotlib、Seaborn
- **分析方法**：数据清洗、EDA、RFM 模型、客户分群、经营指标拆解

## 七、可扩展方向

- 补充漏斗分析、留存（Cohort）分析与 A/B 实验检验
- 增加客户流失预测（逻辑回归 / 随机森林 / XGBoost），用精确率、召回率、ROC-AUC 评估
- 接入 dbt + DuckDB 做分层建模（staging → mart），补充数据测试与文档
