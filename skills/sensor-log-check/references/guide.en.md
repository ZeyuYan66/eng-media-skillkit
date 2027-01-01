# Check a sensor log

[简体中文](../SKILL.md)

Keep the raw CSV in acquisition order. Confirm the clock units, intended rate and numeric channels before plotting or fitting. This offline check uses only Python and the exported file.

From the skill folder, run `python scripts/check_log.py assets/sensor.csv --expected-hz 100 --value-column load_N`. Replace the sample with the path to your CSV. The nine simulated records include a 30 ms interval between CSV lines 5 and 6, one repeated timestamp, a backward clock step and one missing reading.

- Use UTF-8 with or without a BOM and decimal points. Commas are the default. Use `--delimiter tab` or `--delimiter semicolon` for other exports.
- Combine `time`, `timestamp` or `t` with seconds, milliseconds, microseconds or nanoseconds. Examples include `time_ms`, `Time [us]`, `Timestamp (µs)` and `t_ns`. Select one clock when several are present. For a custom clock, supply both the column and its unit, as in `python scripts/check_log.py scope.tsv --delimiter tab --time-column tick_ns --unit ns`.
- By default the script checks timing only. Repeat `--value-column` for each numeric channel. It counts missing, nonnumeric and nonfinite cells. Instrument limits and accuracy need a separate assessment.
- `observed_hz` is the reciprocal of the median positive interval between consecutive readings. With `--expected-hz`, intervals above 1.5 nominal periods count as `long_interval` and those below two thirds of a period count as `short_interval`. Both thresholds allow equality. A 5 ms step at 100 Hz is short.
- Without a nominal rate, only long intervals relative to the median are flagged. A uniform change in speed can go unnoticed. Invalid timestamps break adjacency. With no positive interval the rate is unknown. A custom clock suffix such as `_ms` must agree with `--unit`.
- The JSON report gives totals in `issues` and up to five line references per category in `examples`. Add `--strict` to return exit code 1 for findings. Input errors return 2.

Report the timing reference and the affected rows. A long interval can reflect a pause, lost samples or a clock problem. Check acquisition notes before splitting the series, removing data or interpolating.
