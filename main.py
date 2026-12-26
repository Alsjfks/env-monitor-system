# -*- coding: utf-8 -*-
"""环境监测数据分析系统 · 主入口。

流程：加载原始数据 → 清洗 → 统计分析 → 可视化 → 输出报告文件。
用法：python main.py
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "src"))

from loader import load_air_quality
from cleaner import clean
from analyzer import city_summary, monthly_aqi, correlation_matrix, trend, best_worst_day
from visualizer import plot_monthly_aqi, plot_city_compare, plot_heatmap, plot_pollution_daily


def main():
    raw_path = os.path.join(BASE, "data", "raw", "air_quality.csv")
    out_dir = os.path.join(BASE, "outputs")
    os.makedirs(out_dir, exist_ok=True)

    raw = load_air_quality(raw_path)
    df, clean_report = clean(raw)
    df.to_csv(os.path.join(out_dir, "air_quality_clean.csv"), index=False, encoding="utf-8-sig")

    summary = city_summary(df)
    summary.to_csv(os.path.join(out_dir, "city_summary.csv"), index=False, encoding="utf-8-sig")
    monthly = monthly_aqi(df)
    monthly.to_csv(os.path.join(out_dir, "monthly_aqi.csv"), encoding="utf-8-sig")
    corr = correlation_matrix(df)
    corr.to_csv(os.path.join(out_dir, "correlation.csv"), encoding="utf-8-sig")
    tr = trend(df)
    bw = best_worst_day(df)

    charts = [
        plot_monthly_aqi(monthly, out_dir),
        plot_city_compare(summary, out_dir),
        plot_heatmap(corr, out_dir),
        plot_pollution_daily(df, out_dir),
    ]

    result = {
        "clean_report": clean_report,
        "city_summary": summary.to_dict(orient="records"),
        "monthly_aqi": monthly.reset_index().to_dict(orient="records"),
        "trend_30days": tr,
        "best_worst": bw,
        "corr_pm25_pm10": float(corr.loc["pm25", "pm10"]),
        "corr_pm25_aqi": float(corr.loc["pm25", "aqi"]),
        "corr_pm25_visibility_note": "相关系数仅反映线性相关，不代表因果关系；数据为模拟数据",
        "charts": [os.path.basename(c) for c in charts],
    }
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)

    print("===== 环境监测数据分析系统 · 运行结果 =====")
    print("清洗报告：", clean_report)
    print("\n城市汇总：")
    print(summary.to_string(index=False))
    print("\n月均 AQI：")
    print(monthly.to_string())
    print("\n30 天变化趋势（AQI/30天）：", {k: v["slope_per_30days"] for k, v in tr.items()})
    print("最优日：", bw["best_day"], " 最差日：", bw["worst_day"])
    print(f"pm25 与 pm10 相关系数：{result['corr_pm25_pm10']}；pm25 与 aqi：{result['corr_pm25_aqi']}")
    print("图表已输出：", [os.path.basename(c) for c in charts])


if __name__ == "__main__":
    main()
