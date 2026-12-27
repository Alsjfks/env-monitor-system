# -*- coding: utf-8 -*-
"""数据清洗模块：真实小时监测数据 → 清洗 → 日尺度聚合 → 按 HJ 633-2012 计算颗粒物 AQI。

数据：UCI Beijing Multi-Site Air Quality（2013-03-01 ~ 2017-02-28，逐小时）
清洗策略：
1. 类型转换：year/month/day/hour 组成 datetime；数值列 to_numeric；
2. 站点名标准化为中文显示名；
3. 去除重复记录（station + datetime）；
4. 超出合理范围的异常值置为缺失（真实数据中预计很少或没有）；
5. 短缺口：按站点时间顺序线性插值，最长填补连续 6 小时；
6. 日聚合：日均浓度要求当日有效小时数 ≥ 18，否则记为缺失；剩余日级缺口按站点线性插值；
7. AQI：由 PM2.5、PM10 的日均浓度计算 IAQI（HJ 633-2012 分段线性），取较大值为 AQI。
"""
import numpy as np
import pandas as pd

POLLUTANTS = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]
METEO = ["TEMP", "PRES", "DEWP", "RAIN", "WSPM"]
NUM_COLS = POLLUTANTS + METEO
VALID_RANGE = {
    "PM2.5": (0, 1000), "PM10": (0, 2000), "SO2": (0, 1000), "NO2": (0, 1000),
    "CO": (0, 20000), "O3": (0, 2000), "TEMP": (-40, 50), "PRES": (900, 1100),
    "DEWP": (-50, 40), "RAIN": (0, 200), "WSPM": (0, 30),
}
STATION_CN = {
    "Dongsi": "东四", "Tiantan": "天坛", "Aotizhongxin": "奥体中心",
    "Changping": "昌平", "Huairou": "怀柔", "Dingling": "定陵",
}
PM25_BP = [0, 35, 75, 115, 150, 250, 350, 500]
PM10_BP = [0, 50, 150, 250, 350, 420, 500, 600]
IAQI_BP = [0, 50, 100, 150, 200, 300, 400, 500]
MAX_INTERP_HOURS = 6
MIN_VALID_HOURS = 18


def iaqi(conc, bp, iaqi_bp=IAQI_BP):
    """分段线性计算空气质量分指数 IAQI。"""
    return float(np.interp(conc, bp, iaqi_bp))


def compute_aqi(pm25: float, pm10: float) -> int:
    """由 PM2.5、PM10 日均浓度计算颗粒物口径 AQI（取两个 IAQI 的较大值）。"""
    return int(round(max(iaqi(pm25, PM25_BP), iaqi(pm10, PM10_BP))))


def clean_hourly(raw: pd.DataFrame):
    """小时级清洗：返回 (hourly_clean, report)。"""
    report = {"raw_rows": int(len(raw))}
    df = raw.copy()

    # 站点、时间
    df["station_en"] = df["station"].astype(str).str.strip()
    df["station"] = df["station_en"].map(STATION_CN).fillna(df["station_en"])
    for c in ["year", "month", "day", "hour"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["datetime"] = pd.to_datetime(
        dict(year=df["year"], month=df["month"], day=df["day"], hour=df["hour"]), errors="coerce")
    bad_time = int(df["datetime"].isna().sum())
    df = df.dropna(subset=["datetime", "station"]).copy()

    # 数值类型
    for c in NUM_COLS:
        df[c] = pd.to_numeric(df[c].astype(str).str.strip().replace({"nan": np.nan, "": np.nan}), errors="coerce")
    report["missing_cells_raw"] = int(df[NUM_COLS].isna().sum().sum())
    report["missing_by_col_raw"] = {c: int(df[c].isna().sum()) for c in NUM_COLS}

    # 去重
    dup = int(df.duplicated(subset=["station", "datetime"]).sum())
    df = df.drop_duplicates(subset=["station", "datetime"]).sort_values(["station", "datetime"]).reset_index(drop=True)
    report["bad_time"] = bad_time
    report["duplicates_removed"] = dup

    # 越界异常值 -> 缺失
    abnormal = 0
    for c, (lo, hi) in VALID_RANGE.items():
        bad = df[c].notna() & ((df[c] < lo) | (df[c] > hi))
        abnormal += int(bad.sum())
        df.loc[bad, c] = np.nan
    report["abnormal_values"] = abnormal

    # 短缺口线性插值（每站点、每列，最多连续 6 小时）
    for c in NUM_COLS:
        df[c] = df.groupby("station")[c].transform(lambda s: s.interpolate(method="linear", limit=MAX_INTERP_HOURS, limit_area="inside"))
    report["missing_cells_after_short_interp"] = int(df[NUM_COLS].isna().sum().sum())
    report["max_interp_hours"] = MAX_INTERP_HOURS

    report["stations"] = sorted(df["station"].unique().tolist())
    report["hourly_rows"] = int(len(df))
    report["hourly_start"] = str(df["datetime"].min())
    report["hourly_end"] = str(df["datetime"].max())
    report["station_raw_rows"] = {k: int(v) for k, v in df["station"].value_counts().items()}
    return df, report


def aggregate_daily(hourly: pd.DataFrame):
    """小时 → 日聚合（有效小时数 ≥18 才计算日均），再对日级剩余缺失按站点插值，并计算 AQI。"""
    h = hourly.copy()
    h["date"] = h["datetime"].dt.normalize()
    grouped = h.groupby(["station", "date"])
    daily = grouped[NUM_COLS].mean().reset_index()
    valid_counts = grouped[NUM_COLS].count().reset_index()
    mask = valid_counts[NUM_COLS] < MIN_VALID_HOURS
    mask["station"] = valid_counts["station"]
    mask["date"] = valid_counts["date"]
    merged_mask = h[["station", "date"]].drop_duplicates().merge(mask, on=["station", "date"], how="left").set_index(["station", "date"])[NUM_COLS]
    daily = daily.set_index(["station", "date"])
    daily = daily.mask(merged_mask)
    daily = daily.reset_index().sort_values(["station", "date"]).reset_index(drop=True)
    daily["valid_hours"] = grouped.size().values
    insufficient_days = int((h.groupby(["station", "date"])["PM2.5"].count() < MIN_VALID_HOURS).sum())
    daily_missing_before_fill = int(daily[NUM_COLS].isna().sum().sum())
    for c in NUM_COLS:
        daily[c] = daily.groupby("station")[c].transform(lambda s: s.interpolate(method="linear", limit_direction="both"))
    daily[NUM_COLS] = daily[NUM_COLS].round(2)
    daily["PM2.5"] = daily["PM2.5"].round(1)
    daily["PM10"] = daily["PM10"].round(1)
    daily["month"] = daily["date"].dt.strftime("%Y-%m")
    daily["year"] = daily["date"].dt.year
    daily["iaqi_pm25"] = daily["PM2.5"].apply(lambda v: iaqi(v, PM25_BP))
    daily["iaqi_pm10"] = daily["PM10"].apply(lambda v: iaqi(v, PM10_BP))
    daily["AQI"] = np.maximum(daily["iaqi_pm25"], daily["iaqi_pm10"]).round().astype(int)
    daily["primary"] = np.where(daily["iaqi_pm25"] >= daily["iaqi_pm10"], "PM2.5", "PM10")
    daily = daily.drop(columns=["iaqi_pm25", "iaqi_pm10"])
    cols = ["station", "date", "month", "year", "PM2.5", "PM10", "SO2", "NO2", "CO", "O3", "AQI", "primary", "TEMP", "PRES", "DEWP", "RAIN", "WSPM"]
    info = {
        "insufficient_hour_days": insufficient_days,
        "min_valid_hours": MIN_VALID_HOURS,
        "daily_missing_before_fill": daily_missing_before_fill,
        "daily_rows": int(len(daily)),
        "daily_missing_after_fill": int(daily[NUM_COLS].isna().sum().sum()),
    }
    return daily[cols], info


def clean(raw: pd.DataFrame):
    """完整清洗流程：返回 (daily_df, report)。"""
    hourly, rep = clean_hourly(raw)
    daily, info = aggregate_daily(hourly)
    rep.update(info)
    rep["days"] = int(daily["date"].nunique())
    rep["date_start"] = daily["date"].min().strftime("%Y-%m-%d")
    rep["date_end"] = daily["date"].max().strftime("%Y-%m-%d")
    rep["aqi_note"] = "AQI 由 PM2.5、PM10 日均浓度按 HJ 633-2012 分段线性计算 IAQI 后取较大值（颗粒物口径，未纳入 O3/NO2/SO2/CO 分指数）"
    return daily, rep
