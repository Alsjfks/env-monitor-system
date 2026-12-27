# -*- coding: utf-8 -*-
"""核心模块单元测试（标准库 unittest）。运行：python -m unittest discover -s tests -v"""
import os
import sys
import unittest

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "src"))

from cleaner import clean, clean_hourly, aggregate_daily, compute_aqi, iaqi, PM25_BP, PM10_BP, NUM_COLS
from analyzer import station_summary, monthly_aqi, yearly_aqi, correlation_matrix, trend, best_worst_day


def make_hourly(station="Dongsi", days=2):
    """构造两天的原始小时数据（含一条重复记录与一个越界异常值）。"""
    rows = []
    for d in range(days):
        for h in range(24):
            rows.append({
                "station": station, "year": 2016, "month": 1, "day": 1 + d, "hour": h,
                "PM2.5": 35.0 + h % 4, "PM10": 50.0 + h % 5, "SO2": 10.0, "NO2": 40.0,
                "CO": 800.0, "O3": 60.0 + d, "TEMP": 2.0, "PRES": 1015.0, "DEWP": -8.0,
                "RAIN": 0.0, "WSPM": 1.5, "wd": "N",
            })
    df = pd.DataFrame(rows)
    return df


class TestCleaner(unittest.TestCase):
    def test_clean_removes_duplicates_and_abnormal(self):
        raw = make_hourly()
        raw = pd.concat([raw, raw.iloc[[3]]], ignore_index=True)      # 重复一条
        raw.loc[5, "PM2.5"] = 99999.0                                   # 越界异常
        raw.loc[10, "PM2.5"] = np.nan                                   # 短缺口
        daily, rep = clean(raw)
        self.assertEqual(rep["raw_rows"], 49)
        self.assertEqual(rep["duplicates_removed"], 1)
        self.assertEqual(rep["abnormal_values"], 1)
        self.assertEqual(rep["hourly_rows"], 48)
        self.assertEqual(rep["daily_rows"], 2)
        self.assertEqual(rep["daily_missing_after_fill"], 0)
        self.assertTrue((daily["PM2.5"].between(0, 1000)).all())
        self.assertTrue((daily["AQI"].between(0, 500)).all())
        self.assertTrue(daily["station"].isin(["东四"]).all())

    def test_insufficient_hours_flagged(self):
        raw = make_hourly(days=3)
        mask = (raw["day"] == 2) & (raw["hour"] >= 7)                 # 第 2 天只剩 7 小时有效
        raw.loc[mask, "PM2.5"] = np.nan
        hourly, _ = clean_hourly(raw)
        daily, info = aggregate_daily(hourly)
        self.assertEqual(info["insufficient_hour_days"], 1)
        self.assertEqual(info["daily_missing_after_fill"], 0)         # 日级剩余缺失按站点插值
        self.assertEqual(len(daily), 3)

    def test_iaqi_and_aqi_breakpoints(self):
        self.assertAlmostEqual(iaqi(35, PM25_BP), 50)
        self.assertAlmostEqual(iaqi(75, PM25_BP), 100)
        self.assertAlmostEqual(iaqi(50, PM10_BP), 50)
        self.assertAlmostEqual(iaqi(150, PM10_BP), 100)
        self.assertEqual(compute_aqi(35, 50), 50)
        self.assertEqual(compute_aqi(75, 80), 100)
        self.assertEqual(compute_aqi(115, 200), 150)
        self.assertEqual(compute_aqi(250, 300), 300)
        self.assertEqual(compute_aqi(500, 600), 500)
        self.assertEqual(compute_aqi(900, 900), 500)                   # 超过上限按 500 计


def make_daily():
    dates = pd.to_datetime(["2014-06-01", "2014-07-01", "2015-06-01", "2015-07-01", "2016-06-01", "2016-07-01"])
    rows = []
    for st, base in [("东四", [180, 160, 150, 140, 130, 120]), ("定陵", [130, 120, 110, 105, 100, 95])]:
        for d, aqi in zip(dates, base):
            rows.append({
                "station": st, "date": d, "month": d.strftime("%Y-%m"), "year": d.year,
                "PM2.5": aqi * 0.7, "PM10": aqi * 1.0, "SO2": 10.0, "NO2": 40.0, "CO": 800.0, "O3": 60.0,
                "AQI": aqi, "primary": "PM2.5", "TEMP": 15.0, "PRES": 1010.0, "DEWP": 5.0, "RAIN": 0.0, "WSPM": 1.5,
            })
    return pd.DataFrame(rows)


class TestAnalyzer(unittest.TestCase):
    def setUp(self):
        self.df = make_daily()

    def test_station_summary(self):
        s = station_summary(self.df)
        self.assertEqual(len(s), 2)
        dx = s[s["station"] == "东四"].iloc[0]
        self.assertEqual(dx["avg_aqi"], 146.7)
        self.assertEqual(dx["max_aqi"], 180)
        self.assertEqual(dx["heavy_pollution_days"], 2)               # >150 的为 180、160（150 不算重度污染）
        self.assertEqual(dx["good_day_ratio"], 0.0)

    def test_monthly_and_yearly(self):
        m = monthly_aqi(self.df)
        self.assertIn("2014-06", m.index)
        self.assertAlmostEqual(m.loc["2014-06", "东四"], 180.0)
        y = yearly_aqi(self.df)
        self.assertAlmostEqual(y.loc[2014, "定陵"], 125.0)

    def test_correlation_symmetric(self):
        c = correlation_matrix(self.df)
        self.assertAlmostEqual(c.loc["PM2.5", "PM10"], c.loc["PM10", "PM2.5"])
        self.assertAlmostEqual(c.loc["PM2.5", "PM2.5"], 1.0)

    def test_trend_and_days(self):
        t = trend(self.df)
        self.assertLess(t["东四"]["slope_per_year"], 0)                 # 2014→2016 下降
        self.assertLess(t["定陵"]["slope_per_year"], 0)
        bw = best_worst_day(self.df)
        self.assertEqual(bw["worst_day"]["aqi"], 180)
        self.assertEqual(bw["best_day"]["aqi"], 95)


if __name__ == "__main__":
    unittest.main()
