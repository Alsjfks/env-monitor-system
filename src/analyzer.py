# -*- coding: utf-8 -*-
"""统计分析模块：城市空气质量对比、月度趋势、相关性分析。"""
import numpy as np
import pandas as pd

POLLUTANTS = ["pm25", "pm10", "so2", "no2", "o3"]


def city_summary(df: pd.DataFrame) -> pd.DataFrame:
    """每个城市：平均 AQI、平均 PM2.5、优良天数占比、重度污染天数（AQI>150）。"""
    rows = []
    for city, g in df.groupby("city"):
        rows.append({
            "city": city,
            "avg_aqi": round(g["aqi"].mean(), 1),
            "avg_pm25": round(g["pm25"].mean(), 1),
            "avg_pm10": round(g["pm10"].mean(), 1),
            "max_aqi": int(g["aqi"].max()),
            "good_day_ratio": round((g["aqi"] <= 100).mean() * 100, 1),
            "heavy_pollution_days": int((g["aqi"] > 150).sum()),
        })
    return pd.DataFrame(rows).sort_values("avg_aqi").reset_index(drop=True)


def monthly_aqi(df: pd.DataFrame) -> pd.DataFrame:
    """各城市按月平均 AQI（透视表：行=月份，列=城市）。"""
    d = df.copy()
    d["month"] = d["date"].dt.strftime("%Y-%m")
    return d.pivot_table(index="month", columns="city", values="aqi", aggfunc="mean").round(1)


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """污染物与气象参数之间的皮尔逊相关系数矩阵。"""
    cols = POLLUTANTS + ["aqi", "temperature", "humidity"]
    return df[cols].corr().round(3)


def trend(df: pd.DataFrame) -> dict:
    """用最小二乘拟合各城市 AQI 随时间的变化斜率（单位：AQI/天）。"""
    res = {}
    t0 = df["date"].min()
    for city, g in df.groupby("city"):
        x = (g["date"] - t0).dt.days.values.astype(float)
        y = g["aqi"].values.astype(float)
        slope, intercept = np.polyfit(x, y, 1)
        res[city] = {"slope_per_day": round(float(slope), 3), "slope_per_30days": round(float(slope) * 30, 2)}
    return res


def best_worst_day(df: pd.DataFrame) -> dict:
    best = df.loc[df["aqi"].idxmin()]
    worst = df.loc[df["aqi"].idxmax()]
    return {
        "best_day": {"date": str(best["date"].date()), "city": best["city"], "aqi": int(best["aqi"])},
        "worst_day": {"date": str(worst["date"].date()), "city": worst["city"], "aqi": int(worst["aqi"])},
    }
