# -*- coding: utf-8 -*-
"""统计分析模块：北京 6 个监测站点的空气质量对比、月尺度趋势、年度变化与相关性。"""
import numpy as np
import pandas as pd

POLLUTANTS = ["PM2.5", "PM10", "SO2", "NO2", "O3"]
CORR_COLS = POLLUTANTS + ["TEMP", "PRES", "WSPM"]


def station_summary(daily: pd.DataFrame) -> pd.DataFrame:
    """各站点：平均 AQI、平均 PM2.5/PM10、最高 AQI、优良天数占比（AQI≤100）、重度污染天数（AQI>150）。"""
    rows = []
    for st, g in daily.groupby("station"):
        rows.append({
            "station": st,
            "avg_aqi": round(g["AQI"].mean(), 1),
            "avg_pm25": round(g["PM2.5"].mean(), 1),
            "avg_pm10": round(g["PM10"].mean(), 1),
            "max_aqi": int(g["AQI"].max()),
            "good_day_ratio": round((g["AQI"] <= 100).mean() * 100, 1),
            "heavy_pollution_days": int((g["AQI"] > 150).sum()),
        })
    return pd.DataFrame(rows).sort_values("avg_aqi").reset_index(drop=True)


def monthly_aqi(daily: pd.DataFrame) -> pd.DataFrame:
    """各站点逐月平均 AQI（行=YYYY-MM，列=站点）。"""
    return daily.pivot_table(index="month", columns="station", values="AQI", aggfunc="mean").round(1)


def yearly_aqi(daily: pd.DataFrame) -> pd.DataFrame:
    """各站点逐年平均 AQI（2013、2017 为不完整年份）。"""
    return daily.pivot_table(index="year", columns="station", values="AQI", aggfunc="mean").round(1)


def correlation_matrix(daily: pd.DataFrame) -> pd.DataFrame:
    """污染物与气象参数的 Pearson 相关系数矩阵（日尺度）。"""
    return daily[CORR_COLS].corr().round(3)


def trend(daily: pd.DataFrame) -> dict:
    """站点空气质量年度趋势：取完整年份 2014—2016 的年均 AQI 做最小二乘拟合（单位：AQI/年）。"""
    yearly = yearly_aqi(daily)
    full = yearly.loc[[y for y in [2014, 2015, 2016] if y in yearly.index]]
    res = {}
    for st in full.columns:
        y = full[st].values.astype(float)
        x = full.index.values.astype(float)
        if len(y) >= 2 and not np.isnan(y).any():
            slope, _ = np.polyfit(x, y, 1)
            res[st] = {"slope_per_year": round(float(slope), 2), "y2014": float(y[0]), "y2016": float(y[-1]),
                       "change_2014_to_2016": round(float(y[-1] - y[0]), 1)}
    return res


def best_worst_day(daily: pd.DataFrame) -> dict:
    best = daily.loc[daily["AQI"].idxmin()]
    worst = daily.loc[daily["AQI"].idxmax()]
    return {
        "best_day": {"date": str(best["date"].date()), "station": best["station"], "aqi": int(best["AQI"])},
        "worst_day": {"date": str(worst["date"].date()), "station": worst["station"], "aqi": int(worst["AQI"])},
    }
