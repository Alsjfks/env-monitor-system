# -*- coding: utf-8 -*-
"""可视化模块：输出四张分析图表。"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

CITY_COLORS = {"北京": "#c0392b", "上海": "#2980b9", "广州": "#27ae60"}


def plot_monthly_aqi(monthly: pd.DataFrame, out_dir: str):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for city in monthly.columns:
        ax.plot(monthly.index, monthly[city], marker="o", linewidth=2,
                color=CITY_COLORS.get(city), label=city)
        for x, y in zip(monthly.index, monthly[city]):
            ax.annotate(f"{y:.0f}", (x, y), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
    ax.set_title("各城市月均 AQI 变化趋势")
    ax.set_ylabel("月均 AQI")
    ax.grid(alpha=0.3, linestyle="--")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_monthly_aqi.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_city_compare(summary: pd.DataFrame, out_dir: str):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    ax = axes[0]
    colors = [CITY_COLORS.get(c, "#7f8c8d") for c in summary["city"]]
    bars = ax.bar(summary["city"], summary["good_day_ratio"], color=colors)
    ax.set_title("各城市空气质量优良天数占比（AQI≤100）")
    ax.set_ylabel("占比（%）")
    ax.set_ylim(0, 105)
    for b, v in zip(bars, summary["good_day_ratio"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.1f}%", ha="center", fontsize=9)
    ax = axes[1]
    bars = ax.bar(summary["city"], summary["avg_aqi"], color=colors)
    ax.set_title("各城市平均 AQI")
    ax.set_ylabel("平均 AQI")
    for b, v in zip(bars, summary["avg_aqi"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.1f}", ha="center", fontsize=9)
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_city_compare.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_heatmap(corr: pd.DataFrame, out_dir: str):
    fig, ax = plt.subplots(figsize=(7.6, 6.2))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.index)))
    ax.set_xticklabels(corr.columns, rotation=45, ha="right")
    ax.set_yticklabels(corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(v) > 0.6 else "black")
    ax.set_title("污染物与气象参数相关系数热力图")
    fig.colorbar(im, ax=ax, label="Pearson r")
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_correlation.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_pollution_daily(df: pd.DataFrame, out_dir: str):
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for city, g in df.groupby("city"):
        ax.plot(g["date"], g["aqi"], linewidth=1, alpha=0.85, color=CITY_COLORS.get(city), label=city)
    ax.axhline(100, color="gray", linestyle="--", linewidth=1)
    ax.text(df["date"].min(), 103, "AQI=100（优良上限）", fontsize=8, color="gray")
    ax.set_title("2026-09 ~ 2026-11 各城市逐日 AQI")
    ax.set_ylabel("AQI")
    ax.legend(ncol=3)
    ax.grid(alpha=0.3, linestyle="--")
    fig.tight_layout()
    path = os.path.join(out_dir, "chart_daily_aqi.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
