# Linear sensor calibration

[简体中文](../SKILL.md)

Confirm which quantity is controlled (`x`) and which is measured (`y`). Keep units, repeated readings and the raw data. Inspect saturation, hysteresis and curvature before choosing a single linear model.

Run from the installed skill directory with Python 3.10 or later. Replace `<project-dir>` with an existing folder outside the skill and choose a new filename. Omit `--svg` for JSON alone. No network or extra Python packages are needed.

```sh
python scripts/fit.py assets/calibration.csv --x load_N --y voltage_mV --at 10 --at 22 --svg "<project-dir>/fit.svg"
```

- Replace the [sample](../assets/calibration.csv) with a UTF-8 file with unique headers. Commas are the default. Use `--delimiter tab` or `--delimiter semicolon` for other exports. Use decimal points. Check the reported input row if a selected cell is missing or invalid.
- The model is `y = slope × x + intercept`, fitted by ordinary least squares with equal weight per reading. A residual is the observation minus the fitted value. RMSE is the square root of the mean squared residual over all readings, in response units.
- Report the coefficients with units, observed range, sample count, R² and RMSE. Check the residual plot. Use `worst_lines` to find all rows tied for the largest nonzero absolute error, counting the header as line 1. Keep unusual points for review.
- Use at least two distinct inputs. Two points alone cannot establish linearity. With constant response, R² is `null`. Repeat `--at` to predict multiple responses and identify `extrapolated` results. Assess measurement uncertainty and independent validation separately.
- Closely spaced timestamps may use Δ labels relative to the first tick. Hover over a point for its original values. When numeric conversion loses decimal places, JSON also supplies `x_range_exact` or `input_exact` as text.

The 11 simulated readings cover 0–20 N. The slope is about 0.500 mV/N and the estimate at 10 N is 5.101 mV. Report 22 N as an extrapolation.
