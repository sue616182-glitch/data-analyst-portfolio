"""项目三入口：样本校验、转化检验、分层稳健性与结论输出。"""
import pandas as pd

from src import config, load_data, analysis, visualize


def main() -> None:
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data.load_data()

    # 样本比例失衡检查
    srm = analysis.srm_check(df)

    # 主目标 visit、次目标 conversion 的组间检验
    visit_res = analysis.compare_target(df, config.PRIMARY_TARGET)
    conv_res = analysis.compare_target(df, "conversion")
    comparison = pd.concat([visit_res, conv_res])

    # 消费额组间比较
    spend = analysis.spend_test(df)

    # 分层稳健性
    bd_channel = analysis.segment_breakdown(df, "channel", config.PRIMARY_TARGET)
    bd_channel.index = bd_channel.index.map(
        {"Multichannel": "多渠道", "Phone": "电话", "Web": "网页"}
    )
    bd_newbie = analysis.segment_breakdown(df, "newbie", config.PRIMARY_TARGET)
    bd_newbie.index = bd_newbie.index.map({0: "老客", 1: "新客"})

    # 导出结果表
    comparison.to_csv(config.PROCESSED_DIR / "comparison_results.csv")
    bd_channel.to_csv(config.PROCESSED_DIR / "breakdown_channel.csv")
    bd_newbie.to_csv(config.PROCESSED_DIR / "breakdown_newbie.csv")

    # 图表
    visualize.plot_group_rates(df)
    visualize.plot_lift_ci(comparison)
    visualize.plot_segment_breakdown(bd_channel, "channel", "渠道")
    visualize.plot_segment_breakdown(bd_newbie, "newbie", "新老客")

    print("=== SRM 样本比例检查 ===")
    print(f"卡方={srm['chi2']:.3f}, p={srm['p_value']:.4f}")
    print(srm["proportion"].to_string(float_format=lambda x: f"{x:.3%}"))

    print("\n=== 组间转化检验 ===")
    cols = ["rate_treatment", "rate_control", "abs_lift", "rel_lift", "z", "p_value", "ci_low", "ci_high"]
    print(comparison[cols].to_string(float_format=lambda x: f"{x:.4f}"))

    print("\n=== 消费额比较 ===")
    for k, v in spend.items():
        print(f"{k}: {v:.4f}" if isinstance(v, float) else f"{k}: {v}")

    print("\n=== 按渠道分层访问率 ===")
    print(bd_channel[["rate_treatment", "rate_control", "abs_lift", "p_value"]].to_string(float_format=lambda x: f"{x:.4f}"))
    print("\n=== 按新老客分层访问率 ===")
    print(bd_newbie[["rate_treatment", "rate_control", "abs_lift", "p_value"]].to_string(float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
