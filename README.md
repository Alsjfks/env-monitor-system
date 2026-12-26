# 环境监测数据分析系统（env_monitor_system）

> 《Python 编程基础》实验四 · Git 协作与小型项目开发
> 说明：本仓库中的数据为**模拟数据**（固定随机种子生成），仅用于演示"数据加载 → 清洗 → 分析 → 可视化 → 报告"的完整流程，不代表真实空气质量监测结果。

## 项目目标

对 3 个城市 2026-09-01 至 2026-11-29 共 90 天的空气质量监测数据（AQI、PM2.5、PM10、SO2、NO2、O3、温度、湿度）进行清洗、统计分析与可视化，输出城市对比、月度趋势、相关性与优化建议。

## 目录结构

```
env_monitor_system/
├── main.py                  # 主入口：加载→清洗→分析→可视化→输出
├── requirements.txt         # 依赖：pandas / numpy / matplotlib
├── README.md
├── .gitignore
├── scripts/
│   └── gen_data.py          # 生成模拟原始数据（含缺失/异常/重复）
├── src/
│   ├── loader.py            # 数据加载
│   ├── cleaner.py           # 清洗：去重、类型转换、异常值、缺失插补
│   ├── analyzer.py          # 分析：城市汇总、月均 AQI、相关性、趋势
│   └── visualizer.py        # 可视化：4 张图表
├── tests/
│   └── test_core.py         # unittest 单元测试（6 个用例）
├── data/raw/air_quality.csv # 模拟原始数据（275 行）
├── outputs/                 # 清洗后数据、汇总表、JSON、图表（运行时生成）
├── reports/
│   └── 项目报告.md           # 项目报告（含可视化结果与优化建议）
└── docs/
    └── Git协作记录.md        # Git 协作流程、命令记录、冲突解决
```

## 快速开始

```bash
# 建议使用实验一的 py310 环境（C:\Users\13331\miniconda3\envs\py310\python.exe）
python scripts/gen_data.py      # 重新生成模拟原始数据（可选，已随仓库提供）
python main.py                  # 运行完整分析流程，结果写入 outputs/
python -m unittest discover -s tests -v   # 运行单元测试（6/6 通过）
```

## 主要输出

| 文件 | 说明 |
| --- | --- |
| `outputs/air_quality_clean.csv` | 清洗后的逐日逐城市数据（270 行） |
| `outputs/city_summary.csv` | 各城市平均 AQI、优良天数占比、重度污染天数等 |
| `outputs/monthly_aqi.csv` | 各城市月均 AQI |
| `outputs/correlation.csv` | 污染物与气象参数相关系数矩阵 |
| `outputs/summary.json` | 全部分析结果的结构化汇总 |
| `outputs/chart_monthly_aqi.png` | 月均 AQI 变化趋势 |
| `outputs/chart_city_compare.png` | 城市优良天数占比与平均 AQI 对比 |
| `outputs/chart_correlation.png` | 相关系数热力图 |
| `outputs/chart_daily_aqi.png` | 逐日 AQI 曲线（含 AQI=100 参考线） |

## 核心结论（基于模拟数据）

| 城市 | 平均 AQI | 平均 PM2.5 | 最高 AQI | 优良天数占比 | 重度污染天数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 广州 | 45.6 | 25.2 | 89 | 100.0% | 0 |
| 上海 | 57.1 | 34.9 | 97 | 100.0% | 0 |
| 北京 | 76.4 | 53.5 | 117 | 94.4% | 0 |

- 三个城市中 **广州空气质量最好、北京最差**；9—11 月北京月均 AQI 由 66.6 升至 82.3，呈上升趋势。
- PM2.5 与 PM10 相关系数 0.921、与 AQI 相关系数 0.944，说明 PM2.5 是本模拟数据中影响 AQI 的主要污染物（仅线性相关，不代表因果）。

## 分支与提交规范

- `main`：稳定分支，所有功能分支通过合并（merge）进入
- `feature/xxx`：功能分支，一个分支只做一件事
- 提交信息：`feat:` 新功能 / `fix:` 修复 / `docs:` 文档 / `test:` 测试 / `chore:` 初始化
- 详细协作流程见 `docs/Git协作记录.md`

## 优化建议

1. **数据源真实化与自动化**：优先接入城市空气质量实时发布平台 API，并定时增量更新，替换模拟数据；
2. 缺失值按"是否随机缺失"选择插补策略，并对插补结果做敏感性分析；
3. 增加时间序列预测模型（移动平均、ARIMA、Prophet 或 LSTM）预测未来 AQI；
4. 引入参数化配置（城市列表、时间范围、阈值）与日志模块，便于扩展；
5. 补充更多单元测试与 GitHub Actions 持续集成，启用 main 分支保护与 PR 审查。
