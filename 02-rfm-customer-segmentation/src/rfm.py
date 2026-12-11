"""RFM 特征构建、K-Means 分群与群体画像。"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src import config

FEATURES = ["Recency", "Frequency", "Monetary"]


def load_transactions() -> pd.DataFrame:
    """读取清洗后的交易明细。"""
    df = pd.read_csv(config.INPUT_DATA)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate", "CustomerID"])
    return df


def build_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """按客户聚合 R/F/M 及辅助特征。

    Recency: 最近一次购买距快照日的天数
    Frequency: 累计下单次数
    Monetary: 累计消费金额
    AOV: 平均客单价
    """
    snapshot = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby("CustomerID")
        .agg(
            Recency=("InvoiceDate", lambda s: (snapshot - s.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("Amount", "sum"),
            FirstPurchase=("InvoiceDate", "min"),
            LastPurchase=("InvoiceDate", "max"),
        )
        .reset_index()
    )
    rfm["AOV"] = rfm["Monetary"] / rfm["Frequency"]
    rfm["TenureDays"] = (rfm["LastPurchase"] - rfm["FirstPurchase"]).dt.days
    rfm["CustomerID"] = rfm["CustomerID"].astype("int64")
    return rfm


def evaluate_k(rfm: pd.DataFrame, k_range=range(2, 9)) -> pd.DataFrame:
    """遍历 K 值，输出肘部误差与轮廓系数，用于选择分群数。"""
    scaled = _scale(rfm)
    rows = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=config.RANDOM_STATE, n_init=10)
        labels = km.fit_predict(scaled)
        rows.append(
            {
                "K": k,
                "inertia": km.inertia_,
                "silhouette": silhouette_score(scaled, labels),
            }
        )
    return pd.DataFrame(rows)


def _scale(rfm: pd.DataFrame) -> np.ndarray:
    log_features = np.log1p(rfm[FEATURES])
    return StandardScaler().fit_transform(log_features)


def segment(rfm: pd.DataFrame, n_clusters: int) -> pd.DataFrame:
    """对 RFM 做对数压缩、标准化后 K-Means 分群。"""
    scaled = _scale(rfm)
    km = KMeans(n_clusters=n_clusters, random_state=config.RANDOM_STATE, n_init=10)
    rfm = rfm.copy()
    rfm["Cluster"] = km.fit_predict(scaled)
    return rfm


def _name_segment(row: pd.Series, med: dict) -> str:
    """依据群体 R/F/M 相对中位数的水平给出可读标签。"""
    high_m = row["Monetary"] >= med["Monetary"]
    high_r = row["Recency"] <= med["Recency"]
    high_f = row["Frequency"] >= med["Frequency"]
    if high_m and high_r:
        return "高价值客户"
    if high_r and not high_m:
        return "近期新客"
    if not high_r and high_f:
        return "中等潜力客户"
    return "沉睡流失客户"


def build_profile(seg: pd.DataFrame) -> pd.DataFrame:
    """汇总各群体规模、占比与 RFM 均值，并映射群体标签。"""
    profile = (
        seg.groupby("Cluster")
        .agg(
            人数=("CustomerID", "count"),
            Recency=("Recency", "mean"),
            Frequency=("Frequency", "mean"),
            Monetary=("Monetary", "mean"),
            AOV=("AOV", "mean"),
        )
        .reset_index()
    )
    profile["占比"] = profile["人数"] / profile["人数"].sum()
    med = {col: seg[col].median() for col in FEATURES}
    profile["群体"] = profile.apply(lambda r: _name_segment(r, med), axis=1)
    profile = profile.sort_values("Monetary", ascending=False).reset_index(drop=True)
    return profile
