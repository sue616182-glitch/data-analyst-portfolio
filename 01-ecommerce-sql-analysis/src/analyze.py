"""经营指标分析与 RFM 客户分群。"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from src import config


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """按月统计销售额与订单量。"""
    monthly = (
        df.set_index("InvoiceDate")
        .resample("MS")
        .agg(revenue=("Amount", "sum"), orders=("InvoiceNo", "nunique"))
        .reset_index()
    )
    return monthly


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """按销售额排行商品。"""
    col = "Description" if "Description" in df.columns else "StockCode"
    top = (
        df.groupby(col)
        .agg(revenue=("Amount", "sum"), quantity=("Quantity", "sum"))
        .sort_values("revenue", ascending=False)
        .head(n)
        .reset_index()
    )
    return top


def customer_summary(df: pd.DataFrame) -> pd.DataFrame:
    """客户维度汇总：消费金额、订单次数、客单价。"""
    summary = (
        df.groupby("CustomerID")
        .agg(
            monetary=("Amount", "sum"),
            frequency=("InvoiceNo", "nunique"),
            last_purchase=("InvoiceDate", "max"),
        )
        .reset_index()
    )
    summary["aov"] = summary["monetary"] / summary["frequency"]
    return summary


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """计算 RFM 原始值与五分位打分。"""
    snapshot = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby("CustomerID")
        .agg(
            Recency=("InvoiceDate", lambda s: (snapshot - s.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("Amount", "sum"),
        )
        .reset_index()
    )

    # R 越小越好，F/M 越大越好；五分位 1-5 分
    rfm["R_score"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["RFM_score"] = rfm[["R_score", "F_score", "M_score"]].mean(axis=1)
    return rfm


def segment_customers(rfm: pd.DataFrame, n_clusters: int = 4) -> pd.DataFrame:
    """基于 RFM 标准化后做 K-Means 客户分群。

    R/F/M 金额严重右偏，先做 log1p 对数压缩再标准化，避免超大客户主导聚类。
    """
    features = ["Recency", "Frequency", "Monetary"]
    log_features = np.log1p(rfm[features])
    scaler = StandardScaler()
    scaled = scaler.fit_transform(log_features)

    km = KMeans(n_clusters=n_clusters, random_state=config.RANDOM_STATE, n_init=10)
    rfm = rfm.copy()
    rfm["Cluster"] = km.fit_predict(scaled)
    return rfm


if __name__ == "__main__":
    from src.clean_data import clean_data, save_cleaned
    from src.load_data import load_raw_data

    cleaned = clean_data(load_raw_data())
    save_cleaned(cleaned)
    rfm = compute_rfm(cleaned)
    rfm_seg = segment_customers(rfm)
    print(rfm_seg.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean().round(2))
