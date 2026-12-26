# -*- coding: utf-8 -*-
"""核心模块单元测试（标准库 unittest）。运行：python -m unittest discover -s tests -v"""
import os
import sys
import unittest

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "src"))

from cleaner import clean
from analyzer import city_summary, monthly_aqi, correlation_matrix, trend


class TestCleaner(unittest.TestCase):
    def setUp(self):
        self.raw = pd.DataFrame({
            "date": ["2026-09-01", "2026-09-01", "2026-09-02", "2026-09-03", "bad-date"],
            "city": ["北京", " 北京 ", "北京", "北京", "北京"],
            "pm25": ["50", "50", "-9", "999", "10"],
            "pm10": ["80", "80", "90", "120", "70"],
            "so2": ["9", "9", "8", "10", "9"],
            "no2": ["30", "30", "31", "32", "30"],
            "o3": ["90", "90", "88", "85", "90"],
            "aqi": ["70", "70", "80", "120", "50"],
            "temperature": ["20", "20", "21", "19", "20"],
            "humidity": ["50", "50", "55", "60", "50"],
        })

    def test_clean_drops_duplicate_bad_date_and_fixes_values(self):
        df, rep = clean(self.raw)
        self.assertEqual(rep["bad_date"], 1)
        self.assertEqual(rep["duplicates_removed"], 1)
        self.assertEqual(len(df), 3)
        self.assertTrue((df["pm25"].between(0, 600)).all())
        self.assertTrue((df["aqi"].between(0, 500)).all())
        self.assertEqual(df["pm25"].isna().sum(), 0)

    def test_missing_filled(self):
        raw = self.raw.copy()
        raw.loc[0, "pm10"] = np.nan
        df, rep = clean(raw)
        self.assertEqual(df["pm10"].isna().sum(), 0)


class TestAnalyzer(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            "date": pd.to_datetime(["2026-09-01", "2026-09-02", "2026-09-03", "2026-09-01", "2026-09-02", "2026-09-03"]),
            "city": ["北京"] * 3 + ["上海"] * 3,
            "pm25": [50, 80, 120, 30, 40, 45],
            "pm10": [80, 110, 160, 60, 70, 75],
            "so2": [9, 10, 12, 7, 8, 8],
            "no2": [30, 35, 40, 25, 26, 27],
            "o3": [90, 85, 80, 100, 98, 95],
            "aqi": [70, 105, 160, 45, 55, 60],
            "temperature": [20, 19, 18, 25, 24, 23],
            "humidity": [50, 55, 60, 70, 72, 71],
        })

    def test_city_summary(self):
        s = city_summary(self.df)
        bj = s[s["city"] == "北京"].iloc[0]
        self.assertEqual(bj["max_aqi"], 160)
        self.assertEqual(bj["heavy_pollution_days"], 1)
        self.assertAlmostEqual(bj["avg_aqi"], round((70 + 105 + 160) / 3, 1))

    def test_monthly_aqi(self):
        m = monthly_aqi(self.df)
        self.assertIn("2026-09", m.index)
        self.assertAlmostEqual(m.loc["2026-09", "上海"], round((45 + 55 + 60) / 3, 1))

    def test_correlation_symmetric(self):
        c = correlation_matrix(self.df)
        self.assertAlmostEqual(c.loc["pm25", "pm10"], c.loc["pm10", "pm25"])
        self.assertAlmostEqual(c.loc["pm25", "pm25"], 1.0)

    def test_trend(self):
        t = trend(self.df)
        # 北京 70→105→160、上海 45→55→60，均为上升趋势
        self.assertGreater(t["北京"]["slope_per_day"], 0)
        self.assertGreater(t["上海"]["slope_per_day"], 0)
        self.assertGreater(t["北京"]["slope_per_day"], t["上海"]["slope_per_day"])


if __name__ == "__main__":
    unittest.main()
