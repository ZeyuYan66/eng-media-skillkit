"""Exercise the installed sensor checker on clean and damaged acquisition logs."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "sensor-log-check"


class SensorLogTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "实验 data.csv"

    def check_csv(self, text, *options, code=0):
        self.source.write_text(text, encoding="utf-8-sig")
        before = self.source.read_bytes()
        result = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_log.py"),
                                 str(self.source), *options], capture_output=True, encoding="utf-8",
                                cwd=self.root, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(list(self.root.iterdir()), [self.source])
        self.assertNotIn("Traceback", result.stderr)
        if code == 2:
            self.assertEqual(result.stdout, "")
            self.assertIn("error:", result.stderr)
            return result.stderr
        return json.loads(result.stdout)

    def test_large_timestamps_do_not_lose_submillisecond_spacing(self):
        data = "timestamp_us,读数,mode\n" + "".join(
            f"{17000000000000000 + offset},0.35,sampling\n" for offset in (0, 11, 22, 33, 44))
        report = self.check_csv(data, "--value-column", "读数", "--strict")
        self.assertEqual(report["rows"], 5)
        self.assertEqual(report["median_interval_ms"], 0.011)
        self.assertAlmostEqual(report["observed_hz"], 1000000 / 11, places=5)
        self.assertEqual(report["issues"], {})
        self.assertEqual(report["value_columns"], ["读数"])

    def test_invalid_timestamp_breaks_adjacency_and_invalid_values_are_reported(self):
        data = "tick,A,B\n0,1,2\nNaN,2,\n20,inf,-2\n30,1,-Inf\n"
        report = self.check_csv(data, "--time-column", "tick", "--unit", "ms",
                                "--value-column", "A", "--value-column", "B",
                                "--expected-hz", "100", "--strict", code=1)
        self.assertEqual(report["issues"], {"invalid_time": 1, "invalid_value": 3})
        self.assertEqual(report["positive_intervals"], 1)
        self.assertEqual(report["examples"]["invalid_time"][0]["line"], 3)
        self.assertEqual(report["examples"]["invalid_value"][0]["column"], "B")
        self.assertEqual(report["observed_hz"], 100)

    def test_known_rate_can_reveal_uniformly_slow_sampling(self):
        data = "t_s,force_N\n0,1\n0.02,2\n0.04,3\n0.06,4\n"
        self.assertEqual(self.check_csv(data)["issues"], {})
        report = self.check_csv(data, "--expected-hz", "100")
        self.assertEqual(report["issues"], {"long_interval": 3})
        self.assertEqual(report["observed_hz"], 50)
        self.assertEqual(report["reference_interval_ms"], 10)
        self.assertEqual(report["examples"]["long_interval"][0]["interval_ms"], 20)

    def test_double_rate_is_reported_only_with_a_nominal_clock(self):
        data = "time_ms,V\n0,1\n5,2\n10,3\n15,4\n"
        self.assertEqual(self.check_csv(data, "--strict")["issues"], {})
        report = self.check_csv(data, "--expected-hz", "100", "--strict", code=1)
        self.assertEqual(report["issues"], {"short_interval": 3})
        self.assertEqual(report["observed_hz"], 200)
        self.assertEqual(report["examples"]["short_interval"][0]["interval_ms"], 5)
        # Modest jitter and a gap exactly 1.5 periods long are allowed.
        self.assertEqual(self.check_csv("t_ms,V\n0,1\n7,2\n22,3\n",
                                        "--expected-hz", "100")["issues"], {})

    def test_explicit_clock_suffix_cannot_silently_change_scale(self):
        data = "device_MS,V\n0,1\n10,2\n"
        self.check_csv(data, "--time-column", "device_MS", "--unit", "s", code=2)
        self.assertEqual(self.check_csv(data, "--time-column", "device_MS",
                                       "--unit", "ms")["observed_hz"], 100)

    def test_no_positive_interval_has_no_rate_and_findings_are_bounded(self):
        report = self.check_csv("time_ms\n" + "0\n" * 22, "--strict", code=1)
        self.assertEqual(report["issues"], {"duplicate_time": 21})
        self.assertIsNone(report["observed_hz"])
        self.assertEqual(len(report["examples"]["duplicate_time"]), 5)

    def test_nanosecond_clocks_and_oscilloscope_units(self):
        report = self.check_csv("timestamp_ns;V\n1700000000000000001;1\n1700000000001000001;2\n",
                                "--delimiter", "semicolon", "--expected-hz", "1000", "--strict")
        self.assertEqual((report["time_unit"], report["observed_hz"]), ("ns", 1000))
        for name in ("time_µs", "t_μs", "Time [us]", "Timestamp (µs)"):
            with self.subTest(header=name):
                log = f"{name}\tV\n0\t1\n250\t2\n500\t3\n"
                report = self.check_csv(log, "--delimiter", "tab", "--value-column", "V")
                self.assertEqual((report["time_unit"], report["observed_hz"]), ("us", 4000))

    def test_clock_in_brackets_or_nanoseconds_must_agree_with_unit(self):
        for name, wrong in [("tick_ns", "us"), ("Scope [ms]", "s"), ("Tick (μs)", "ms")]:
            with self.subTest(header=name):
                self.assertIn("disagrees", self.check_csv(f"{name},V\n0,1\n10,2\n",
                              "--time-column", name, "--unit", wrong, code=2))
        data = "time_ns,time_ms,force_N\n0,0,1\n1000000,1,2\n"
        self.check_csv(data, code=2)
        self.assertEqual(self.check_csv(data, "--time-column", "time_ms")["observed_hz"], 1000)

    def test_ambiguous_units_malformed_data_and_invalid_rates_fail_cleanly(self):
        valid = "time_ms,V\n0,1\n10,2\n"
        for data, options in [
            ("time_ms,time_s\n0,0\n10,0.01\n", []),
            ("tick,A\n0,1\n1,2\n", ["--time-column", "tick"]),
            (valid, ["--unit", "s"]),
            (valid, ["--expected-hz", "0"]),
            (valid, ["--expected-hz", "NaN"]),
            (valid, ["--value-column", "missing"]),
            ("t_s,v,v\n0,1,2\n1,2,3\n", []),
            (valid + "20,1,missing\n", []),
            (valid + '20,"malformed\n', []),
            ("time_ms,V\n0,1\n", []),
        ]:
            with self.subTest(options=options, data=data):
                self.check_csv(data, *options, code=2)

    def test_installed_example_reports_anomalies_without_modifying_the_skill(self):
        dest = self.root / "installed"
        installer = [sys.executable, str(ROOT / "install.py"), "--dest", str(dest), "--skill", SKILL.name]
        subprocess.run([*installer, "install"], check=True, capture_output=True)
        result = subprocess.run(
            [sys.executable, "scripts/check_log.py", "assets/sensor.csv", "--expected-hz", "100",
             "--value-column", "load_N"], cwd=dest / SKILL.name, check=True, capture_output=True)
        report = json.loads(result.stdout)
        self.assertEqual(report["rows"], 9)
        self.assertEqual(report["observed_hz"], 100)
        self.assertEqual(report["issues"], {
            "duplicate_time": 1, "reversed_time": 1, "long_interval": 1, "invalid_value": 1,
        })
        self.assertEqual(report["examples"]["long_interval"][0],
                         {"line": 6, "previous_line": 5, "interval_ms": 30})
        status = subprocess.run([*installer, "status"], check=True, capture_output=True)
        self.assertIn(b"sensor-log-check: current", status.stdout)


if __name__ == "__main__":
    unittest.main()
