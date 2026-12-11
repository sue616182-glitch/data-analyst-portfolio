-- ============================================================
-- 电商销售数据 SQL 业务洞察分析
-- 适配表：transactions（订单交易明细）
-- 字段：InvoiceNo 订单号, StockCode 商品编码, Description 商品描述,
--       Quantity 数量, InvoiceDate 订单日期, UnitPrice 单价,
--       CustomerID 客户编号, Country 国家, Amount 销售额
-- 方言：标准 SQL（PostgreSQL / SQLite 均可运行，日期函数按实际库微调）
-- ============================================================

-- 1. 月度销售额与订单量趋势
SELECT
    DATE_TRUNC('month', InvoiceDate)            AS month,
    ROUND(SUM(Amount)::numeric, 2)              AS monthly_revenue,
    COUNT(DISTINCT InvoiceNo)                  AS orders
FROM transactions
GROUP BY 1
ORDER BY 1;

-- 2. 销售额 Top 10 商品
SELECT
    Description,
    ROUND(SUM(Amount)::numeric, 2)             AS revenue,
    SUM(Quantity)                              AS quantity
FROM transactions
GROUP BY Description
ORDER BY revenue DESC
LIMIT 10;

-- 3. 客户客单价排行（窗口函数 RANK）
WITH customer_totals AS (
    SELECT
        CustomerID,
        COUNT(DISTINCT InvoiceNo)              AS frequency,
        ROUND(SUM(Amount)::numeric, 2)         AS monetary,
        ROUND(SUM(Amount) / COUNT(DISTINCT InvoiceNo)::numeric, 2) AS aov
    FROM transactions
    GROUP BY CustomerID
)
SELECT
    CustomerID,
    frequency,
    monetary,
    aov,
    RANK() OVER (ORDER BY monetary DESC)       AS revenue_rank
FROM customer_totals
ORDER BY revenue_rank
LIMIT 20;

-- 4. 复购客户占比（下单 >= 2 次视为复购）
WITH customer_orders AS (
    SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS order_cnt
    FROM transactions
    GROUP BY CustomerID
)
SELECT
    COUNT(*)                                                   AS total_customers,
    SUM(CASE WHEN order_cnt >= 2 THEN 1 ELSE 0 END)          AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN order_cnt >= 2 THEN 1 ELSE 0 END)
          / COUNT(*), 2)                                      AS repeat_rate_pct
FROM customer_orders;

-- 5. RFM 客户价值分群（R 最近购买间隔 / F 频次 / M 金额）
WITH rfm AS (
    SELECT
        CustomerID,
        EXTRACT(DAY FROM (MAX(snapshot_date) - MAX(InvoiceDate))) AS recency,
        COUNT(DISTINCT InvoiceNo)                                 AS frequency,
        ROUND(SUM(Amount)::numeric, 2)                            AS monetary
    FROM transactions
    CROSS JOIN (SELECT MAX(InvoiceDate) + INTERVAL '1 day' AS snapshot_date) s
    GROUP BY CustomerID
)
SELECT
    CustomerID,
    recency,
    frequency,
    monetary,
    -- 简单分层：高价值 / 活跃 / 沉睡 / 流失风险
    CASE
        WHEN recency <= 30  AND monetary >= (SELECT AVG(monetary) FROM rfm) THEN '高价值'
        WHEN recency <= 90  THEN '活跃'
        WHEN recency <= 180 THEN '沉睡'
        ELSE '流失风险'
    END AS segment
FROM rfm
ORDER BY monetary DESC;

-- 6. 配送/评价关联分析（若数据集含配送时长与评分字段时使用）
-- SELECT
--     CASE WHEN delivery_days > 7 THEN '延迟(>7天)' ELSE '准时(<=7天)' END AS delivery_bucket,
--     ROUND(AVG(review_score), 2) AS avg_review,
--     COUNT(*) AS orders
-- FROM transactions
-- GROUP BY 1;
