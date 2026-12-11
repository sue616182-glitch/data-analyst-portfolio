"""可视化输出：图表保存到 outputs/figures。"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src import config

sns.set_theme(style="whitegrid")
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def plot_k_selection(k_df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].plot(k_df["K"], k_df["inertia"], marker="o", color="#2c7fb8")
    axes[0].set_title("肘部法：簇内平方和")
    axes[0].set_xlabel("分群数 K")
    axes[0].set_ylabel("Inertia")

    axes[1].plot(k_df["K"], k_df["silhouette"], marker="o", color="#41b6c4")
    axes[1].set_title("轮廓系数")
    axes[1].set_xlabel("分群数 K")
    axes[1].set_ylabel("Silhouette")

    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "k_selection.png", dpi=150)
    plt.close(fig)


def plot_segment_size(profile: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = sns.barplot(
        data=profile, x="人数", y="群体", ax=ax, color="#41b6c4"
    )
    for bar, row in zip(bars.patches, profile.itertuples()):
        ax.text(
            bar.get_width() + 20,
            bar.get_y() + bar.get_height() / 2,
            f"{int(row.人数)}（{row.占比:.1%}）",
            va="center",
        )
    ax.set_title("各客户群体规模与占比")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "segment_size.png", dpi=150)
    plt.close(fig)


def plot_rfm_compare(profile: pd.DataFrame) -> None:
    metrics = ["Recency", "Frequency", "Monetary"]
    labels = ["最近购买间隔（天）", "下单次数", "累计消费金额"]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    for ax, metric, label in zip(axes, metrics, labels):
        sns.barplot(data=profile, x=metric, y="群体", ax=ax, color="#2c7fb8")
        ax.set_title(label)
        ax.set_xlabel("")
        ax.set_ylabel("")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "rfm_compare.png", dpi=150)
    plt.close(fig)


def plot_segment_scatter(seg: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(
        data=seg,
        x="Frequency",
        y="Monetary",
        hue="群体",
        palette="tab10",
        ax=ax,
        alpha=0.7,
    )
    ax.set_yscale("log")
    ax.set_title("客户分群：频次 vs 消费金额")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "segment_scatter.png", dpi=150)
    plt.close(fig)
