"""实验指标、样本比例失衡检查、比例假设检验与分层分析。"""
import numpy as np
import pandas as pd
from scipy import stats

from src import config


def srm_check(df: pd.DataFrame) -> dict:
    """样本比例失衡（SRM）检查：三组实际计数是否符合 1:1:1 设计比例。"""
    counts = df["segment"].value_counts().sort_index()
    expected = np.full(len(counts), len(df) / len(counts))
    chi2, p_value = stats.chisquare(counts.values, expected)
    return {
        "counts": counts,
        "proportion": counts / counts.sum(),
        "chi2": chi2,
        "p_value": p_value,
    }


def two_prop_test(x_t: int, n_t: int, x_c: int, n_c: int) -> dict:
    """两独立样本比例检验：z 检验 + 差值 95% 置信区间。"""
    p_t = x_t / n_t
    p_c = x_c / n_c
    diff = p_t - p_c
    rel_lift = diff / p_c if p_c > 0 else np.nan

    pooled = (x_t + x_c) / (n_t + n_c)
    se_pool = np.sqrt(pooled * (1 - pooled) * (1 / n_t + 1 / n_c))
    z = diff / se_pool if se_pool > 0 else np.nan
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))

    se = np.sqrt(p_t * (1 - p_t) / n_t + p_c * (1 - p_c) / n_c)
    ci_low = diff - 1.96 * se
    ci_high = diff + 1.96 * se

    return {
        "n_treatment": n_t,
        "n_control": n_c,
        "rate_treatment": p_t,
        "rate_control": p_c,
        "abs_lift": diff,
        "rel_lift": rel_lift,
        "z": z,
        "p_value": p_value,
        "ci_low": ci_low,
        "ci_high": ci_high,
    }


def compare_target(df: pd.DataFrame, target: str) -> pd.DataFrame:
    """对比邮件组整体、Mens 组、Womens 组分别与对照组在目标指标上的表现。"""
    rows = []
    comparisons = {
        "邮件组 vs 对照组": None,
        "Mens 邮件 vs 对照组": "Mens E-Mail",
        "Womens 邮件 vs 对照组": "Womens E-Mail",
    }
    control = df[df["segment"] == config.CONTROL_LABEL]
    for label, seg in comparisons.items():
        if seg is None:
            treat = df[df["treatment"] == 1]
        else:
            treat = df[df["segment"] == seg]
        x_t, n_t = int(treat[target].sum()), len(treat)
        x_c, n_c = int(control[target].sum()), len(control)
        res = two_prop_test(x_t, n_t, x_c, n_c)
        res["对比"] = label
        res["目标"] = target
        rows.append(res)
    return pd.DataFrame(rows).set_index("对比")


def segment_breakdown(df: pd.DataFrame, dim: str, target: str) -> pd.DataFrame:
    """按指定维度分层，比较各层内邮件组与对照组的转化差异。"""
    rows = []
    for level, sub in df.groupby(dim):
        treat = sub[sub["treatment"] == 1]
        control = sub[sub["treatment"] == 0]
        if len(treat) == 0 or len(control) == 0:
            continue
        x_t, n_t = int(treat[target].sum()), len(treat)
        x_c, n_c = int(control[target].sum()), len(control)
        res = two_prop_test(x_t, n_t, x_c, n_c)
        res[dim] = level
        rows.append(res)
    return pd.DataFrame(rows).set_index(dim)


def spend_test(df: pd.DataFrame) -> dict:
    """消费额组间比较：spend 零膨胀且右偏，用 Mann-Whitney U 检验。"""
    treat = df.loc[df["treatment"] == 1, "spend"]
    control = df.loc[df["treatment"] == 0, "spend"]
    u_stat, p_value = stats.mannwhitneyu(treat, control, alternative="two-sided")
    return {
        "spend_treatment_mean": treat.mean(),
        "spend_control_mean": control.mean(),
        "spend_treatment_median": treat.median(),
        "spend_control_median": control.median(),
        "u_statistic": u_stat,
        "p_value": p_value,
    }
