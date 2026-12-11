"""可视化输出：图表保存到 outputs/figures。"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src import config

sns.set_theme(style="whitegrid")
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def plot_monthly_revenue(monthly: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly["InvoiceDate"], monthly["revenue"], marker="o", color="#2c7fb8")
    ax.set_title("月度销售额趋势")
    ax.set_xlabel("月份")
    ax.set_ylabel("销售额")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "monthly_revenue.png", dpi=150)
    plt.close(fig)


def plot_top_products(top: pd.DataFrame, n: int = 10) -> None:
    col = "Description" if "Description" in top.columns else "StockCode"
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=top.head(n), x="revenue", y=col, ax=ax, color="#41b6c4")
    ax.set_title(f"Top {n} 商品（按销售额）")
    ax.set_xlabel("销售额")
    ax.set_ylabel("")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "top_products.png", dpi=150)
    plt.close(fig)


def plot_segment_scatter(rfm_seg: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.scatterplot(
        data=rfm_seg,
        x="Frequency",
        y="Monetary",
        hue="Cluster",
        palette="tab10",
        ax=ax,
    )
    # 消费金额右偏明显，纵轴取对数刻度便于观察分布
    ax.set_yscale("log")
    ax.set_title("客户分群：频次 vs 消费金额")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "segment_scatter.png", dpi=150)
    plt.close(fig)
