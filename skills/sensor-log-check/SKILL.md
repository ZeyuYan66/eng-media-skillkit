---
name: sensor-log-check
description: 在画图、拟合或频谱分析前，离线检查传感器和串口 CSV 或 TSV 的采样频率、重复时间戳、倒序、间隔和指定数值列的缺失或异常值。Check timestamps and numeric channels in recorded sensor logs.
---

# 传感器采样检查

[English guide](references/guide.en.md)

保留原文件和记录顺序。先确认时间列的单位、预期采样率和需要核对的数值列。仅检查已导出的 CSV，无需连接设备或安装第三方包。

在技能目录运行 `python scripts/check_log.py assets/sensor.csv --expected-hz 100 --value-column load_N`。将示例路径换成实际文件路径。模拟数据有 9 行，第 5 到 6 行相隔 30 ms，另有一次相邻时间戳重复、一次倒序和一个空读数。

- 支持带或不带 BOM 的 UTF-8 文件。默认逗号分隔，制表符用 `--delimiter tab`，分号用 `--delimiter semicolon`，小数点用句点。
- 时间列用 `time`、`timestamp` 或 `t` 加秒、毫秒、微秒或纳秒单位，例如 `time_ms`、`Timestamp (µs)`、`Time [us]` 或 `t_ns`。多个时间列并存时明确指定一列。
- 默认只查时间。每个要查的数值列加一次 `--value-column`。空值、非数字和非有限值按单元格计数。脚本不判断仪器量程或测量准确度。
- 报告的 `observed_hz` 是相邻正时间差中位数的倒数。指定 `--expected-hz` 时，超过标称周期 1.5 倍记为 `long_interval`，小于标称周期的 2/3 记为 `short_interval`。例如，标称 100 Hz 而相邻读数仅隔 5 ms 时会提示复核时钟。未指定频率时只按中位数查长间隔，无法据此识别整体变速。时间无效时断开比较，没有正间隔时不估频率。
- 自定义列要同时指定列名和单位。例如 `python scripts/check_log.py scope.tsv --delimiter tab --time-column tick_ns --unit ns`。单位须与列名标注一致。上下阈值都允许精确相等。原始记录保持不变。
- `issues` 显示各类总数，`examples` 每类最多列 5 处 CSV 行号。默认输出 JSON，添加 `--strict` 后有异常返回 1，输入错误返回 2。

在报告中给出采样率的计算基准和可复核的行号。长间隔可能来自暂停、丢样或时钟问题。先对照采集日志核实原因，再决定是否分段、剔除或插值。
