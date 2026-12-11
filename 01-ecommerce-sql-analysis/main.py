"""一键串联：加载 -> 清洗 -> 指标分析 -> 分群 -> 出图。

运行方式（在项目根目录）：
    python3 -m pip install -r requirements.txt
    python3 main.py
"""
from src import analyze, clean_data, visualize
from src.load_data import load_raw_data


def main() -> None:
    raw = load_raw_data()
    cleaned = clean_data.clean_data(raw)
    clean_data.save_cleaned(cleaned)

    # 经营指标
    monthly = analyze.monthly_revenue(cleaned)
    top = analyze.top_products(cleaned, n=10)
    print("\n== 月度销售额 ==")
    print(monthly.round(2).to_string(index=False))
    print("\n== Top 10 商品 ==")
    print(top.to_string(index=False))

    # RFM 分群
    rfm = analyze.compute_rfm(cleaned)
    rfm_seg = analyze.segment_customers(rfm, n_clusters=4)
    print("\n== 各分群均值 ==")
    print(rfm_seg.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean().round(2))

    # 出图
    visualize.plot_monthly_revenue(monthly)
    visualize.plot_top_products(top)
    visualize.plot_segment_scatter(rfm_seg)
    print("\n图表已输出到 outputs/figures")


if __name__ == "__main__":
    main()
