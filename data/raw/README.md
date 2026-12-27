# 原始数据说明（真实监测数据）

## 来源

- 数据集：**Beijing Multi-Site Air Quality Data Set**（UCI Machine Learning Repository, ID 501）
- 数据集页面：https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data
- DOI：10.24432/C5RK5G
- 引用：Zhang, S., Guo, B., Dong, A., He, J., Xu, Z., & Chen, S. (2017). *Cautionary tales on air-quality improvement in Beijing*. Proceedings of the Royal Society A, 473(2205), 20170457.
- 数据由北京环境监测中心（北京市环境保护监测中心）的 12 个国控空气质量监测站点提供，气象数据为各站点匹配的最近气象站观测；时间范围 2013-03-01 至 2017-02-28，逐小时，共 12 站点 × 35,064 小时 = 420,768 条。
- 下载日期：2026-12-27。许可：UCI 开放数据（CC BY 4.0）。

## 本目录文件

`air_quality_bj_hourly_raw.csv.gz`：从 UCI 下载的 `beijing+multi+site+air+quality+data.zip` → 内层 `PRSA2017_Data_20130301-20170228.zip` 中，**仅选取以下 6 个站点**的原始 CSV 并按行合并，gzip 压缩保存：

| 站点英文名（station） | 中文显示名 | 角色 |
| --- | --- | --- |
| Dongsi | 东四 | 城区（交通/商业混合） |
| Tiantan | 天坛 | 城区 |
| Aotizhongxin | 奥体中心 | 城区 |
| Changping | 昌平 | 郊区（北部） |
| Huairou | 怀柔 | 郊区（东北部） |
| Dingling | 定陵 | 郊区/背景站（西北部） |

- 行数：6 × 35,064 = **210,384 行**，18 列，大小约 4.46 MB（gzip）。
- **数值未做任何修改**，保留了原始缺失值；没有人为注入缺失或异常。
- SHA-256 前 16 位：`211CE503B0384168`。

## 字段（18 列）

| 字段 | 含义 | 单位/取值 |
| --- | --- | --- |
| No | 小时记录序号（每站点 1..35064） | — |
| year, month, day, hour | 观测时间 | 2013-03-01 00:00 ~ 2017-02-28 23:00 |
| PM2.5 | 细颗粒物小时浓度 | μg/m³ |
| PM10 | 可吸入颗粒物小时浓度 | μg/m³ |
| SO2 | 二氧化硫小时浓度 | μg/m³ |
| NO2 | 二氧化氮小时浓度 | μg/m³ |
| CO | 一氧化碳小时浓度 | μg/m³ |
| O3 | 臭氧小时浓度 | μg/m³ |
| TEMP | 气温 | ℃ |
| PRES | 气压 | hPa |
| DEWP | 露点温度 | ℃ |
| RAIN | 降水量 | mm |
| wd | 风向 | 方位缩写（本分析未使用） |
| WSPM | 风速 | m/s |
| station | 站点英文名 | 6 个站点 |

## 缺失情况（真实缺失，清洗前）

11 个数值字段合计缺失 38,995 格：PM2.5 4,858；PM10 3,883；SO2 5,054；NO2 6,908；CO 11,054；O3 6,195；TEMP 217；PRES 213；DEWP 219；RAIN 217；WSPM 177。各站点 PM2.5 最长连续缺失从 24 小时到 343 小时不等。详细处理规则与结果见 `src/cleaner.py` 与 `outputs/summary.json` 的 `clean_report`。

## 关于 AQI

原始数据集不含 AQI 列。本项目的 AQI 由日均 PM2.5、PM10 浓度按《环境空气质量指数（AQI）技术规定（HJ 633—2012）》分段线性计算 IAQI 后取较大值（颗粒物口径），超过分指数上限按 500 计；未纳入 O3/NO2/SO2/CO 分指数，因此是用于课程分析的近似口径，不代表官方发布的 AQI 数值。
