# -*- coding: utf-8 -*-
"""数据加载模块：读取真实空气质量小时数据（UCI Beijing Multi-Site Air Quality，6 个站点）。"""
import pandas as pd


def load_air_quality(path: str) -> pd.DataFrame:
    """读取原始 CSV/CSV.GZ（全部按字符串读入，保留原始缺失与格式供清洗模块处理）。"""
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str)
