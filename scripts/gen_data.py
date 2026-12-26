# -*- coding: utf-8 -*-
"""生成模拟空气质量监测数据（环境监测数据分析系统 · 模拟数据）。

字段：date, city, pm25, pm10, so2, no2, o3, aqi, temperature, humidity
说明：数据为固定随机种子生成的**模拟数据**，仅用于演示数据分析流程，不代表真实监测结果。
"""
import os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw")
os.makedirs(RAW, exist_ok=True)

rng = np.random.default_rng(20261226)

PM25_BP = [0, 35, 75, 115, 150, 250, 350, 500]
IAQI_BP = [0, 50, 100, 150, 200, 300, 400, 500]
PM10_BP = [0, 50, 150, 250, 350, 420, 500, 600]


def iaqi(conc, bp, iaqi_bp):
    return np.interp(conc, bp, iaqi_bp)


def make_data():
    cities = ["北京", "上海", "广州"]
    dates = pd.date_range("2026-09-01", "2026-11-29")
    rows = []
    # 各城市基础污染水平和随季节的上升幅度
    base = {"北京": (42, 12), "上海": (32, 7), "广州": (24, 4)}
    for city in cities:
        pm25_base, rise = base[city]
        for i, d in enumerate(dates):
            t = i / (len(dates) - 1)
            season = 1 + rise / 100 * t * 4      # 越接近冬季略升
            temp = 24 - 12 * t + rng.normal(0, 2) + {"北京": -2, "上海": 0, "广州": 5}[city]
            humidity = np.clip(62 + rng.normal(0, 12) + {"北京": -8, "上海": 6, "广州": 12}[city], 25, 96)
            pm25 = float(np.clip(rng.normal(pm25_base * season, 14), 8, 260))
            pm10 = float(np.clip(pm25 * rng.uniform(1.35, 1.9) + rng.normal(10, 8), 15, 380))
            so2 = float(np.clip(rng.normal(9 + 4 * t, 3), 2, 40))
            no2 = float(np.clip(rng.normal(32 + 6 * t, 8), 8, 90))
            o3 = float(np.clip(95 - 0.35 * pm25 + 8 * (temp - 15) / 10 + rng.normal(0, 12), 20, 180))
            aqi = int(round(max(iaqi(pm25, PM25_BP, IAQI_BP), iaqi(pm10, PM10_BP, IAQI_BP))))
            rows.append({
                "date": d.strftime("%Y-%m-%d"),
                "city": city,
                "pm25": round(pm25, 1),
                "pm10": round(pm10, 1),
                "so2": round(so2, 1),
                "no2": round(no2, 1),
                "o3": round(o3, 1),
                "aqi": aqi,
                "temperature": round(float(temp), 1),
                "humidity": round(float(humidity), 1),
            })
    df = pd.DataFrame(rows)

    # ---- 注入缺失、异常、重复 ----
    for col, k in [("pm25", 6), ("pm10", 4), ("aqi", 2), ("temperature", 3), ("humidity", 2)]:
        df.loc[rng.choice(df.index, k, replace=False), col] = np.nan
    df.loc[40, "pm25"] = -18.0
    df.loc[41, "pm10"] = -5.0
    df.loc[70, "pm25"] = 999.0
    df.loc[71, "aqi"] = 9999
    df.loc[72, "humidity"] = 135.0
    df.loc[73, "temperature"] = -80.0
    dup = df.sample(5, random_state=3)
    df = pd.concat([df, dup], ignore_index=True)
    df = df.sample(frac=1, random_state=9).reset_index(drop=True)

    path = os.path.join(RAW, "air_quality.csv")
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print("air_quality.csv:", df.shape, "缺失:", int(df.isna().sum().sum()), "重复:", int(df.duplicated().sum()))
    return path


if __name__ == "__main__":
    make_data()
