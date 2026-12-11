"""可视化输出：图表保存到 outputs/figures。"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src import config

sns.set_theme(style="whitegrid")
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def plot_group_rates(df: pd.DataFrame) -> None:
    summary = (
        df.groupby("segment")
        .agg(visit_rate=("visit", "mean"), conv_rate=("conversion", "mean"))
        .reset_index()
    )
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.barplot(data=summary, x="visit_rate", y="segment", ax=axes[0], color="#2c7fb8")
    axes[0].set_title("各组访问率")
    axes[0].set_xlabel("访问率")
    axes[0].set_ylabel("")
    sns.barplot(data=summary, x="conv_rate", y="segment", ax=axes[1], color="#41b6c4")
    axes[1].set_title("各组购买转化率")
    axes[1].set_xlabel("转化率")
    axes[1].set_ylabel("")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "group_rates.png", dpi=150)
    plt.close(fig)


def plot_lift_ci(results: pd.DataFrame) -> None:
    """提升度点估计与 95% 置信区间森林图。"""
    fig, ax = plt.subplots(figsize=(10, 5))
    plot_df = results.reset_index()
    labels = plot_df["对比"] + "｜" + plot_df["目标"]
    y = range(len(plot_df))
    ax.errorbar(
        x=plot_df["abs_lift"],
        y=list(y),
        xerr=[
            plot_df["abs_lift"] - plot_df["ci_low"],
            plot_df["ci_high"] - plot_df["abs_lift"],
        ],
        fmt="o",
        color="#e8743b",
        ecolor="#7c93a8",
        capsize=5,
    )
    ax.axvline(0, color="grey", linestyle="--", linewidth=1)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.set_xlabel("转化率提升（绝对差）及 95% 置信区间")
    ax.set_title("邮件组相对对照组的转化提升")
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / "lift_ci.png", dpi=150)
    plt.close(fig)


def plot_segment_breakdown(breakdown: pd.DataFrame, dim: str, label: str) -> None:
    """分层内邮件组与对照组转化率对比。"""
    fig, ax = plt.subplots(figsize=(10, 5))
    bd = breakdown.reset_index()
    x = range(len(bd))
    ax.bar([i - 0.2 for i in x], bd["rate_treatment"], width=0.4, label="邮件组", color="#e8743b")
    ax.bar([i + 0.2 for i in x], bd["rate_control"], width=0.4, label="对照组", color="#7c93a8")
    ax.set_xticks(list(x))
    ax.set_xticklabels(bd[dim])
    ax.set_ylabel("访问率")
    ax.set_title(f"按{label}分层的访问率对比")
    ax.legend()
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIG_DIR / f"breakdown_{dim}.png", dpi=150)
    plt.close(fig)
