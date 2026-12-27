# -*- coding: utf-8 -*-
"""环境监测数据分析系统 · 主入口（真实数据）。

数据：UCI Machine Learning Repository · Beijing Multi-Site Air Quality Data Set
      （北京 6 个监测站点 2013-03-01 ~ 2017-02-28 逐小时监测数据）
流程：加载原始小时数据 → 清洗 → 日聚合与 AQI → 统计分析 → 可视化 → 输出报告文件。
用法：python main.py
"""
import json
import os
import sys

import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "src"))

from loader import load_air_quality
from cleaner import clean
from analyzer import station_summary, monthly_aqi, yearly_aqi, correlation_matrix, trend, best_worst_day
from visualizer import plot_monthly_aqi, plot_station_compare, plot_heatmap, plot_pollution_daily


def main():
    raw_path = os.path.join(BASE, "data", "raw", "air_quality_bj_hourly_raw.csv.gz")
    out_dir = os.path.join(BASE, "outputs")
    os.makedirs(out_dir, exist_ok=True)

    raw = load_air_quality(raw_path)
    daily, clean_report = clean(raw)
    daily_to_save = daily.copy()
    daily_to_save["date"] = daily_to_save["date"].dt.strftime("%Y-%m-%d")
    daily_to_save.to_csv(os.path.join(out_dir, "air_quality_clean_daily.csv"), index=False, encoding="utf-8-sig")

    summary = station_summary(daily)
    summary.to_csv(os.path.join(out_dir, "station_summary.csv"), index=False, encoding="utf-8-sig")
    monthly = monthly_aqi(daily)
    monthly.to_csv(os.path.join(out_dir, "monthly_aqi.csv"), encoding="utf-8-sig")
    yearly = yearly_aqi(daily)
    yearly.to_csv(os.path.join(out_dir, "yearly_aqi.csv"), encoding="utf-8-sig")
    corr = correlation_matrix(daily)
    corr.to_csv(os.path.join(out_dir, "correlation.csv"), encoding="utf-8-sig")
    tr = trend(daily)
    bw = best_worst_day(daily)

    charts = [
        plot_monthly_aqi(monthly, out_dir),
        plot_station_compare(summary, out_dir),
        plot_heatmap(corr, out_dir),
        plot_pollution_daily(daily, out_dir),
    ]

    result = {
        "clean_report": clean_report,
        "station_summary": summary.to_dict(orient="records"),
        "yearly_aqi": yearly.reset_index().to_dict(orient="records"),
        "trend_2014_2016": tr,
        "best_worst": bw,
        "corr_selected": {
            "pm25_pm10": float(corr.loc["PM2.5", "PM10"]),
            "pm25_aqi": round(float(daily["AQI"].corr(daily["PM2.5"])), 3),
            "pm25_temp": float(corr.loc["PM2.5", "TEMP"]),
            "pm25_wspm": float(corr.loc["PM2.5", "WSPM"]),
        },
        "note": "UCI Beijing Multi-Site Air Quality 真实监测数据；AQI 为 PM2.5/PM10 颗粒物口径估算；相关系数不代表因果关系。",
        "charts": [os.path.basename(c) for c in charts],
    }
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)

    print("===== 环境监测数据分析系统 · 运行结果（真实数据）=====")
    print("清洗报告：", clean_report)
    print("\n站点汇总：")
    print(summary.to_string(index=False))
    print("\n年均 AQI：")
    print(yearly.to_string())
    print("\n2014—2016 年均 AQI 年度趋势（AQI/年）：")
    for st, v in tr.items():
        print(f"  {st}: 2014={v['y2014']}, 2016={v['y2016']}, 斜率={v['slope_per_year']:+.2f}/年")
    print("最优日：", bw["best_day"], " 最差日：", bw["worst_day"])
    print("相关系数：", result["corr_selected"])
    print("图表已输出：", [os.path.basename(c) for c in charts])


if __name__ == "__main__":
    main()
