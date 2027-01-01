"""Inspect timestamps and selected numeric channels in a UTF-8 sensor CSV, in recording order."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
from pathlib import Path
import re
from statistics import median
import sys


UNITS = {"s": 1, "ms": 1000, "us": 1000000, "ns": 1000000000}
DELIMITERS = {"comma": ",", "tab": "\t", "semicolon": ";"}
SUFFIX = re.compile(r"(?:_([a-z]+)|\[\s*([a-z]+)\s*\]|\(\s*([a-z]+)\s*\))$")
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$")


def numeric(text):
    """Parse finite decimal input without converting large clock readings to floats."""
    text = text.strip()
    if len(text) > 128 or not NUMBER.fullmatch(text):
        return None
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    if not -100 <= value.adjusted() <= 100:
        return None
    return value


def normalize_unit(value):
    return value.lower().replace("µ", "u").replace("μ", "u")


def clock_parts(name):
    normalized = normalize_unit(name)
    match = SUFFIX.search(normalized)
    if match:
        suffix = next(part for part in match.groups() if part)
        if suffix in UNITS:
            return normalized[:match.start()].rstrip(), suffix
    return normalized, None


def is_clock(name):
    prefix, suffix = clock_parts(name)
    return prefix in {"time", "timestamp", "t"} and suffix is not None


def columns(header, name, unit, channels):
    if not header or not all(header) or len(set(header)) != len(header):
        raise ValueError("expected unique, nonempty CSV column names")
    if not name:
        candidates = [field for field in header if is_clock(field)]
        if len(candidates) != 1:
            raise ValueError("choose --time-column and --unit s, ms, us or ns")
        name, = candidates
    if name not in header:
        raise ValueError(f"time column not found: {name}")
    prefix, inferred = clock_parts(name)
    if inferred:
        if unit and inferred != unit:
            raise ValueError(f"--unit disagrees with {name}")
        if prefix in {"time", "timestamp", "t"}:
            unit = inferred
    if not unit:
        raise ValueError("specify --unit s, ms, us or ns for a custom time column")
    for field in channels:
        if field == name or field not in header:
            raise ValueError(f"expected a separate numeric value column: {field}")
    return name, unit


def inspect_log(path, time_column, unit, channels, expected_hz, delimiter=","):
    issues, examples, intervals = {}, {}, []
    previous = None
    rows = 0

    def report(kind, line, **details):
        issues[kind] = issues.get(kind, 0) + 1
        if issues[kind] <= 5:
            examples.setdefault(kind, []).append(dict(line=line, **details))

    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True, delimiter=delimiter)
        header = [field.strip() for field in next(reader, [])]
        time_column, unit = columns(header, time_column, unit, channels)
        clock = header.index(time_column)
        values = {field: header.index(field) for field in channels}
        for row in reader:
            if not row:
                continue
            line = reader.line_num
            if len(row) != len(header):
                raise ValueError(f"CSV line {line}: expected {len(header)} fields, got {len(row)}")
            rows += 1
            for field, index in values.items():
                if numeric(row[index]) is None:
                    report("invalid_value", line, column=field)
            raw = numeric(row[clock])
            if raw is None:
                report("invalid_time", line)
                previous = None  # Never infer a gap across an unreadable timestamp.
                continue
            current = Fraction(raw) / UNITS[unit]
            if previous is not None:
                last_line, last = previous
                delta = current - last
                if delta <= 0:
                    report("duplicate_time" if delta == 0 else "reversed_time", line,
                           previous_line=last_line, interval_ms=float(delta * 1000))
                else:
                    intervals.append((last_line, line, delta))
            previous = line, current

    if rows < 2:
        raise ValueError("need at least two data rows")
    typical = median(delta for _, _, delta in intervals) if intervals else None
    reference = 1 / Fraction(expected_hz) if expected_hz else typical
    if reference:
        for first, second, delta in intervals:
            if 2 * delta > 3 * reference:
                report("long_interval", second, previous_line=first, interval_ms=float(delta * 1000))
            elif expected_hz and 3 * delta < 2 * reference:
                report("short_interval", second, previous_line=first, interval_ms=float(delta * 1000))
    return {
        "rows": rows, "time_column": time_column, "time_unit": unit,
        "value_columns": channels, "positive_intervals": len(intervals),
        "median_interval_ms": float(typical * 1000) if typical else None,
        "observed_hz": float(1 / typical) if typical else None,
        "expected_hz": float(expected_hz) if expected_hz else None,
        "reference_interval_ms": float(reference * 1000) if reference else None,
        "issues": issues, "examples": examples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--time-column", help="default: a single time_*, timestamp_* or t_* column")
    parser.add_argument("--unit", type=normalize_unit, choices=UNITS, help="required for custom time column names")
    parser.add_argument("--delimiter", choices=DELIMITERS, default="comma", help="field separator")
    parser.add_argument("--value-column", action="append", default=[],
                        help="also check this numeric channel for missing or invalid data (repeatable)")
    parser.add_argument("--expected-hz", help="flag intervals outside 2/3 to 1.5 nominal periods")
    parser.add_argument("--strict", action="store_true", help="exit 1 when the report flags issues")
    args = parser.parse_args()
    rate = None
    if args.expected_hz is not None:
        rate = numeric(args.expected_hz)
        if rate is None or rate <= 0:
            parser.error("expected a positive finite sampling rate in Hz")
    try:
        report = inspect_log(args.csv, args.time_column, args.unit,
                             list(dict.fromkeys(args.value_column)), rate, DELIMITERS[args.delimiter])
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    return int(args.strict and bool(report["issues"]))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
