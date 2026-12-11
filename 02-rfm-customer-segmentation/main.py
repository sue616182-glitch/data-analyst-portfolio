"""项目二入口：RFM 分群、群体画像、导出数据源与图表。"""
import pandas as pd

from src import config, rfm, visualize


def pick_best_k(k_df: pd.DataFrame) -> int:
    """在 K>=3 的可解释区间内选择轮廓系数最高的分群数。

    K=2 为二分类退化情形，会把新客与沉睡客户混为一类，不纳入选择。
    """
    candidate = k_df[k_df["K"] >= 3]
    return int(candidate.loc[candidate["silhouette"].idxmax(), "K"])


def main() -> None:
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    tx = rfm.load_transactions()
    rfm_df = rfm.build_rfm(tx)

    k_df = rfm.evaluate_k(rfm_df)
    best_k = pick_best_k(k_df)

    seg = rfm.segment(rfm_df, best_k)
    profile = rfm.build_profile(seg)
    seg = seg.merge(profile[["Cluster", "群体"]], on="Cluster", how="left")

    # 导出供 Tableau 连接的两张表
    seg_out = seg[
        ["CustomerID", "Recency", "Frequency", "Monetary", "AOV", "TenureDays", "Cluster", "群体"]
    ]
    seg_out.to_csv(config.PROCESSED_DIR / "customer_segments.csv", index=False)
    profile.to_csv(config.PROCESSED_DIR / "segment_summary.csv", index=False)

    visualize.plot_k_selection(k_df)
    visualize.plot_segment_size(profile)
    visualize.plot_rfm_compare(profile)
    visualize.plot_segment_scatter(seg)

    print(f"客户数：{len(rfm_df)}，选定分群数 K={best_k}")
    print("\nK 值评估：")
    print(k_df.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print("\n群体画像：")
    print(
        profile.to_string(
            index=False,
            float_format=lambda x: f"{x:.1f}",
        )
    )


if __name__ == "__main__":
    main()
