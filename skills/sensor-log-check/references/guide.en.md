# Check a sensor log

[简体中文](../SKILL.md)

Keep the raw CSV in acquisition order. Confirm the clock units, intended rate and numeric channels before plotting or fitting. This offline check uses only Python and the exported file.

From the skill folder, run `python scripts/check_log.py assets/sensor.csv --expected-hz 100 --value-column load_N`. Replace the sample with the path to your CSV. The nine simulated records include a 30 ms interval between CSV lines 5 and 6, one repeated timestamp, a backward clock step and one missing reading.

- Use a comma-separated UTF-8 CSV, with or without a BOM. Combine `time`, `timestamp` or `t` with `_s`, `_ms` or `_us`. For a custom clock, specify both fields as in `--time-column tick --unit ms`.
- By default the script checks timing only. Repeat `--value-column` for each numeric channel. It counts missing, nonnumeric and nonfinite cells. Instrument limits and accuracy need a separate assessment.
- `observed_hz` is the reciprocal of the median positive interval between consecutive readings. Intervals over 1.5 times the expected period count as `long_interval`. Without an expected rate, the median sets the baseline, so a consistently slow sensor may go unnoticed. Invalid timestamps break adjacency. With no positive interval the rate is unknown.
- The JSON report gives totals in `issues` and up to five line references per category in `examples`. Add `--strict` to return exit code 1 for findings. Input errors return 2.

Report the timing reference and the affected rows. A long interval can reflect a pause, lost samples or a clock problem. Check acquisition notes before splitting the series, removing data or interpolating.
