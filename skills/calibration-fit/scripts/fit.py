"""Fit a straight calibration line and report residuals. Python 3.10+, offline."""
import argparse
import csv
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys


DELIMITERS = {"comma": ",", "tab": "\t", "semicolon": ";"}
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def number(text, label):
    text = text.strip()
    try:
        if len(text) <= 128 and NUMBER.fullmatch(text):
            value = Decimal(text)
            if -100 <= value.adjusted() <= 100:
                return Fraction(value)
    except InvalidOperation:
        pass
    raise ValueError(f"{label}: expected a finite decimal with a decimal point if needed")


def read_data(path, x, y, delimiter):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True, delimiter=delimiter)
        header = [field.strip() for field in next(reader, [])]
        if not header or not all(header) or len(header) != len(set(header)):
            raise ValueError("use unique nonempty column names")
        if x == y or x not in header or y not in header:
            raise ValueError("select two different existing columns with --x and --y")
        ix, iy = header.index(x), header.index(y)
        data = []
        for row in reader:
            if not row:
                continue
            line = reader.line_num
            if len(row) != len(header):
                raise ValueError(f"CSV line {line}: expected {len(header)} fields, got {len(row)}")
            data.append((line, number(row[ix], f"CSV line {line}, {x}"),
                         number(row[iy], f"CSV line {line}, {y}")))
    return data


def scalar(value):
    # Keep integer clock readings exact even when they exceed float precision.
    if value.denominator == 1:
        return value.numerator
    result = float(value)
    if not result or not math.isfinite(result):
        raise ValueError("rescale the measurements before exporting these coefficients")
    return result


def decimal_text(value):
    """Preserve input decimals and grid labels even at a large time offset."""
    with localcontext() as context:
        # Inputs and axis ticks have only powers of 2 and 5 in the denominator.
        context.prec = len(str(abs(value.numerator))) + value.denominator.bit_length()
        return format(Decimal(value.numerator) / value.denominator, "f")


def fit(data, x_name, y_name, inputs):
    n = len(data)
    if n < 2:
        raise ValueError("need at least two readings")
    xs = [x for _, x, _ in data]
    low, high = min(xs), max(xs)
    if low == high:
        raise ValueError(f"{x_name} needs at least two different values")
    x_bar = sum(xs) / n
    y_bar = sum(y for _, _, y in data) / n
    sxx = sum((x - x_bar) ** 2 for x in xs)
    sxy = sum((x - x_bar) * (y - y_bar) for _, x, y in data)
    syy = sum((y - y_bar) ** 2 for _, _, y in data)
    slope = sxy / sxx
    offset = y_bar - slope * x_bar

    def predict(x):
        return slope * x + offset

    rows = [(line, x, y, y - predict(x)) for line, x, y in data]
    error = sum(d ** 2 for _, _, _, d in rows)
    worst = max(rows, key=lambda row: abs(row[3]))
    warnings = []
    if n == 2:
        warnings.append("two_points_only")
    if not syy:
        warnings.append("constant_response")
    report = {
        "x": x_name, "y": y_name, "count": n, "distinct_x": len(set(xs)),
        "x_range": [scalar(low), scalar(high)],
        "slope": scalar(slope), "intercept": scalar(offset),
        "r_squared": scalar(1 - error / syy) if syy else None,
        "rmse": math.sqrt(scalar(error / n)),
        "worst_residual": {"line": worst[0], "residual": scalar(worst[3])},
        "worst_lines": [line for line, _, _, d in rows if d and abs(d) == abs(worst[3])],
        "predictions": [{"input": scalar(x), "estimate": scalar(predict(x)),
                         "extrapolated": not low <= x <= high} for x in inputs],
        "warnings": warnings,
    }
    if any(Decimal(str(v)) != x for v, x in zip(report["x_range"], (low, high))):
        report["x_range_exact"] = [decimal_text(low), decimal_text(high)]
    for item, x in zip(report["predictions"], inputs):
        if Decimal(str(item["input"])) != x:
            item["input_exact"] = decimal_text(x)
    return report, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--x", required=True, help="reference column")
    parser.add_argument("--y", required=True, help="response column")
    parser.add_argument("--delimiter", choices=DELIMITERS, default="comma")
    parser.add_argument("--at", action="append", default=[], help="predict the response at X (repeatable)")
    parser.add_argument("--svg", type=Path, help="create a new vector plot with residuals")
    parser.add_argument("--lang", choices=("en", "zh"), default="en", help="plot labels")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    try:
        data = read_data(args.csv, args.x, args.y, DELIMITERS[args.delimiter])
        inputs = [number(value, "--at") for value in args.at]
        report, rows = fit(data, args.x, args.y, inputs)
        result = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.svg:
            sys.dont_write_bytecode = True
            from plot import chart
            if args.svg.suffix.lower() != ".svg":
                raise ValueError("choose a new .svg file")
            svg = chart(report, rows, args.lang, decimal_text)
            with args.svg.open("x", encoding="utf-8", newline="\n") as output:
                output.write(svg)
    except (OSError, ValueError, OverflowError, csv.Error) as exc:
        parser.exit(1, f"{exc}\n")
    print(result)


if __name__ == "__main__":
    main()
