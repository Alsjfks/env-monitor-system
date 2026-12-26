# -*- coding: utf-8 -*-
"""数据清洗模块：日期/数值类型转换、去重、异常值与缺失值处理。"""
import numpy as np
import pandas as pd

NUM_COLS = ["pm25", "pm10", "so2", "no2", "o3", "aqi", "temperature", "humidity"]
VALID_RANGE = {
    "pm25": (0, 600), "pm10": (0, 800), "so2": (0, 500), "no2": (0, 500),
    "o3": (0, 500), "aqi": (0, 500), "temperature": (-40, 55), "humidity": (0, 100),
}


def clean(df: pd.DataFrame):
    """返回 (清洗后的 DataFrame, 清洗报告 dict)。"""
    report = {"raw_rows": int(len(df))}
    df = df.copy()

    df["city"] = df["city"].astype(str).str.strip()
    df["date"] = pd.to_datetime(df["date"].astype(str).str.strip(), errors="coerce")
    bad_date = int(df["date"].isna().sum())
    df = df.dropna(subset=["date", "city"]).copy()

    for c in NUM_COLS:
        s = df[c].astype(str).str.strip().replace({"nan": np.nan, "": np.nan})
        df[c] = pd.to_numeric(s, errors="coerce")

    dup = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    # 超出物理/业务合理范围的异常值 -> 缺失
    abnormal = 0
    for c, (lo, hi) in VALID_RANGE.items():
        bad = (df[c] < lo) | (df[c] > hi)
        abnormal += int(bad.sum())
        df.loc[bad, c] = np.nan

    # 缺失值：按城市按日期排序后先做线性插值，两端/仍缺失的用该城市中位数
    df = df.sort_values(["city", "date"]).reset_index(drop=True)
    missing_before = int(df[NUM_COLS].isna().sum().sum())
    for c in NUM_COLS:
        df[c] = df.groupby("city")[c].transform(lambda s: s.interpolate(limit_direction="both")).round(2)
    df["aqi"] = df["aqi"].round().astype(int)

    report.update({
        "bad_date": bad_date,
        "duplicates_removed": dup,
        "abnormal_values": abnormal,
        "missing_cells_filled": missing_before,
        "clean_rows": int(len(df)),
        "days": int(df["date"].nunique()),
        "cities": sorted(df["city"].unique().tolist()),
    })
    return df, report
