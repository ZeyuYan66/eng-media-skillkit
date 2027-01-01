"""Write a self-contained, editable SVG. All coordinates use differences from the data."""
from fractions import Fraction
from html import escape
import math
import re


INK, MUTED, GRID = "#122e40", "#415e70", "#dfe8ed"
BLUE, GREEN, RED = "#245bb0", "#007963", "#b34221"


def label(value):
    value = re.sub(r"[\x00-\x1f\ufffe\uffff]", " ", str(value))
    return escape(value, quote=False)


def fmt(value):
    return f"{float(value):.5g}" if value else "0"


def step(value):
    # Compute the decimal order without rounding a number just below a power of ten.
    base = Fraction(10) ** (len(str(value.numerator)) - len(str(value.denominator)))
    if base > value:
        base /= 10
    return next(base * s for s in (1, 2, Fraction(5, 2), 5, 10) if base * s >= value)


def ticks(low, high):
    spacing = step((high - low) / 6)
    return [i * spacing for i in range(math.ceil(low / spacing), math.floor(high / spacing) + 1)]


def chart(report, rows, lang, decimal_text):
    zh = lang == "zh"
    title = "线性标定" if zh else "Linear calibration"
    residual = "残差（实测值 − 拟合值）" if zh else "Residuals (observed − fitted)"
    xname, yname = report["x"], report["y"]
    xmin, xmax = min(r[1] for r in rows), max(r[1] for r in rows)
    # Use exact fitted values to avoid subtracting rounded, high-offset coefficients.
    fitted = [(x, y - d) for _, x, y, d in rows]
    ys = [y for _, _, y, _ in rows] + [y for _, y in fitted]
    ymin, ymax = min(ys), max(ys)
    span = ymax - ymin
    if not span:
        span = abs(ymin) / 10 or Fraction(1)
        ymin, ymax = ymin - span / 2, ymax + span / 2
    elif 0 <= ymin < span / 8:
        ymin = Fraction(0)
    elif 0 >= ymax > -span / 8:
        ymax = Fraction(0)
    peak = max(abs(d) for _, _, _, d in rows)
    residual_max = step(peak) if peak else 0
    worst = set(report["worst_lines"])
    x0, x1, y0, y1 = 141, 968, 167, 399
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 712" width="1024" height="712" role="img">',
        f'<title>{title} · {label(yname)} / {label(xname)}</title>',
        '<rect width="1024" height="712" fill="white"/>',
        '<g font-family="Arial, Microsoft YaHei, sans-serif">',
    ]

    def text(x, y, value, size=16, color=INK, align="start", weight=400):
        elements.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" fill="{color}" '
                        f'font-size="{size}" font-weight="{weight}">{label(value)}</text>')

    def line(x, y, end_x, end_y, color=GRID, width=1):
        elements.append(f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{end_x:.3f}" y2="{end_y:.3f}" '
                        f'stroke="{color}" stroke-width="{width}"/>')

    def point(x, y, color, tip):
        elements.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="5.8" stroke="white" stroke-width="1.8" '
                        f'fill="{color}"><title>{label(tip)}</title></circle>')

    def px(x):
        return x0 + (x1 - x0) * float((x - xmin) / (xmax - xmin))

    def py(y):
        return y1 - (y1 - y0) * float((y - ymin) / (ymax - ymin))

    def axis(values, name):
        # If printed tick labels would collide, show deltas relative to the first tick.
        numbers = [fmt(value) for value in values]
        if len(numbers) != len(set(numbers)):
            origin = values[0]
            numbers = [fmt(value - origin) for value in values]
            name = f"Δ {name}   (0 = {decimal_text(origin)})"
        return numbers, name if len(name) <= 70 else name[:67] + "…"

    text(54, 53, title, 32, weight=700)
    count = report["count"]
    text(968, 51, f"{count} 组读数" if zh else f"{count} readings", 18, MUTED, "end")
    line(54, 73, 970, 73, INK, 1.4)
    r2 = report["r_squared"]
    score = ("未定义" if zh else "undefined") if r2 is None else f"{r2:.6f}"
    text(54, 107, ("斜率" if zh else "Slope") + "  " + fmt(report["slope"]), 17, GREEN, weight=700)
    text(306, 107, ("截距" if zh else "Intercept") + "  " + fmt(report["intercept"]), 17)
    text(579, 107, f"R²  {score}", 17)
    text(965, 107, "RMSE  " + fmt(report["rmse"]), 17, INK, "end")
    xticks = ticks(xmin, xmax)
    yticks = ticks(ymin, ymax)
    xlabels, xaxis = axis(xticks, xname)
    ylabels, yaxis = axis(yticks, yname)
    text(x0, 145, yaxis, 17, weight=700)
    for x, name in zip(xticks, xlabels):
        line(px(x), y0, px(x), y1)
        line(px(x), 488, px(x), 620)
        text(px(x), 654, name, 15, MUTED, "middle")
    for y, name in zip(yticks, ylabels):
        line(x0, py(y), x1, py(y))
        text(x0 - 17, py(y) + 5, name, 15, MUTED, "end")
    text((x0 + x1) / 2, 690, xaxis, 18, align="middle", weight=700)
    text(x0, 459, residual, 17, weight=700)
    if residual_max:
        for level in (-1, 1):
            y = 554 - 66 * level
            line(x0, y, x1, y)
            text(x0 - 17, y + 5, fmt(level * residual_max), 15, MUTED, "end")
        ids = (("、" if zh else ", ").join(map(str, sorted(worst))) if len(worst) <= 4 else "")
        if zh:
            caption = f"最大偏差 · 第 {ids} 行" if ids else f"最大偏差 · 并列 {len(worst)} 行"
        else:
            caption = f"Largest error · {'row' if len(worst) == 1 else 'rows'} {ids}" if ids else (
                f"Largest error · {len(worst)} rows tied")
        text(x1, 459, caption, 15, RED, "end", 600)
    text(x0 - 17, 559, "0", 15, MUTED, "end")
    line(x0, 554, x1, 554, MUTED, 1.3)
    left = next(y for x, y in fitted if x == xmin)
    right = next(y for x, y in fitted if x == xmax)
    line(x0, py(left), x1, py(right), GREEN, 2.7)
    for i, x, y, d in rows:
        point(px(x), py(y), BLUE, f"{i} · {decimal_text(x)}, {decimal_text(y)}")
        ry = 554 - (66 * float(d / residual_max) if residual_max else 0)
        color = RED if i in worst else BLUE
        line(px(x), 554, px(x), ry, color, 2)
        point(px(x), ry, color, f"{i} · {fmt(d)}")
    return "\n".join(elements + ["</g>", "</svg>", ""]) + "\n"
