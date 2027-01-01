---
name: calibration-fit
description: 从实验 CSV 或 TSV 拟合传感器线性标定曲线，导出可编辑 SVG 和残差，检查预测是否超出实测范围。Fit a linear sensor calibration, inspect residuals and flag extrapolation.
---

# 传感器线性标定

[English workflow](references/guide.en.md)

先核对两个量的方向和单位。例如以砝码施加的力为自变量 `x`，传感器输出电压为响应 `y`。保留原始顺序、重复测量和异常记录。已知响应有明显饱和、回差或弯曲时，先按实验条件评估哪些点能共用一条直线。

在技能目录运行下列命令。把 `<project-dir>` 换成技能目录以外已有的项目文件夹，图名须为新文件名。只看数值可省略 `--svg`。使用 Python 3.10 或更高版本的标准库，无需联网。

```sh
python scripts/fit.py assets/calibration.csv --x load_N --y voltage_mV --at 10 --at 22 --lang zh --svg "<project-dir>/fit.svg"
```

- 用自己的文件替换[示例数据](assets/calibration.csv)。文件须为 UTF-8，首行列名唯一。默认逗号分隔，制表符用 `--delimiter tab`，分号用 `--delimiter semicolon`。小数点用句点。选中列有空白或无效数值时按报错行回查。
- 普通最小二乘法拟合 `y = slope × x + intercept`，保留截距，每条读数权重相同。残差为实测值减拟合值。RMSE 用残差平方和除以读数总数再开方，与响应同单位。
- 报告斜率及单位、截距、实测范围、样本数、R² 和 RMSE。查看图中的残差分布，用 `worst_lines` 回查最大绝对偏差并列行，表头为第 1 行。不要自动删点。
- 至少要有两个不同的自变量值。只有两点时无法据此评价线性度，响应恒定时 R² 为 `null`。`--at` 可重复，`extrapolated` 为真时须标明外推。拟合优度不能代替独立验证或测量不确定度。
- 绝对时间戳很大时，图上用 Δ 标出相对于首个刻度的差值。鼠标悬停可查原始读数。若数值转换会损失小数位，JSON 另附 `x_range_exact` 或 `input_exact` 字符串。

示例的 11 组模拟读数覆盖 0–20 N。斜率约 0.500 mV/N，10 N 的估计响应约 5.101 mV。22 N 超出实测范围，报告时与量程内预测分开。
