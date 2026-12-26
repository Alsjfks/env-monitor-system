# -*- coding: utf-8 -*-
"""数据加载模块：读取原始空气质量 CSV。"""
import pandas as pd


def load_air_quality(path: str) -> pd.DataFrame:
    """读取原始 CSV（全部按字符串读入，保留脏数据原貌供清洗模块处理）。"""
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str)
