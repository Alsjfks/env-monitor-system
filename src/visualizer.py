# -*- coding: utf-8 -*-
"""可视化模块：输出北京多站点空气质量分析的四张图表（真实数据）。"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

STATION_COLORS = {"东四": "#c0392b", "天坛": "#e67e22", "奥体中心": "#8e44ad",
                  "昌平": "#2980b9", "怀柔": "#27ae60", "定陵": "#16a085"}
STATION_ORDER = ["东四", "天坛", "奥体中心", "昌平", "怀柔", "定陵"]


def _order(df, cols):
    return [c for c in STATION_ORDER if c in cols]


def plot_monthly_aqi(monthly: pd.DataFrame, out_dir: str):
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    x = pd.PeriodIndex(monthly.index, freq="M").to_timestamp()
    for st in _order(monthly, monthly.columns):
        ax.plot(x, monthly[st].values, marker="o", markersize=3.5, linewidth=1.6, color=STATION_COLORS.get(st), label=st)
    ax.set_title("北京六个监测站点月均 AQI 变化（2013-03 ~ 2017-02，真实监测数据）")
    ax.set_ylabel("月均 AQI（颗粒物口径）")
    ax.grid(alpha=0.3, linestyle="--")
    ax.legend(ncol=6, loc="upper center")
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_monthly_aqi.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_station_compare(summary: pd.DataFrame, out_dir: str):
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    order = [s for s in STATION_ORDER if s in summary["station"].tolist()]
    summary = summary.set_index("station").loc[order].reset_index()
    colors = [STATION_COLORS.get(s, "#7f8c8d") for s in summary["station"]]
    ax = axes[0]
    bars = ax.bar(summary["station"], summary["good_day_ratio"], color=colors)
    ax.set_title("各站点空气质量优良天数占比（AQI≤100）")
    ax.set_ylabel("占比（%）")
    ax.set_ylim(0, 105)
    for b, v in zip(bars, summary["good_day_ratio"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.1f}%", ha="center", fontsize=8.5)
    ax = axes[1]
    bars = ax.bar(summary["station"], summary["avg_aqi"], color=colors)
    ax.set_title("各站点平均 AQI")
    ax.set_ylabel("平均 AQI（颗粒物口径）")
    for b, v in zip(bars, summary["avg_aqi"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.1f}", ha="center", fontsize=8.5)
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_station_compare.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_heatmap(corr: pd.DataFrame, out_dir: str):
    fig, ax = plt.subplots(figsize=(7.8, 6.4))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.index)))
    ax.set_xticklabels(corr.columns, rotation=45, ha="right")
    ax.set_yticklabels(corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.6,
                    color="white" if abs(v) > 0.6 else "black")
    ax.set_title("污染物与气象参数相关系数热力图（日尺度，六站点合并）")
    fig.colorbar(im, ax=ax, label="Pearson r")
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_correlation.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_pollution_daily(daily: pd.DataFrame, out_dir: str):
    fig, ax = plt.subplots(figsize=(12, 4.8))
    for st in _order(daily, daily["station"].unique()):
        g = daily[daily["station"] == st].sort_values("date")
        roll = g["AQI"].rolling(30, min_periods=10).mean()
        ax.plot(g["date"], roll, linewidth=1.3, alpha=0.9, color=STATION_COLORS.get(st), label=st)
    ax.axhline(100, color="gray", linestyle="--", linewidth=1)
    ax.text(daily["date"].min(), 102, "AQI=100（优良上限）", fontsize=8, color="gray")
    ax.set_title("北京六站点 AQI 的 30 日滑动平均（2013-03 ~ 2017-02）")
    ax.set_ylabel("30 日滑动平均 AQI")
    ax.legend(ncol=6, loc="upper right")
    ax.grid(alpha=0.3, linestyle="--")
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_daily_aqi.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
