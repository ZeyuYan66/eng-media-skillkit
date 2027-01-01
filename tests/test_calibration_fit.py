"""Use the published calibration data, plus boundary and instrument export cases."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/calibration-fit/scripts/fit.py"


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def fit(self, source, x, y, *options, success=True):
        before = source.read_bytes()
        result = subprocess.run([sys.executable, "-S", "-B", "-X", "utf8", SCRIPT, source,
                                 "--x", x, "--y", y, *options], cwd=self.folder,
                                capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(before, source.read_bytes())
        self.assertNotIn("Traceback", result.stderr)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def table(self, content):
        path = self.folder / "数据 表.csv"
        path.write_text(content, encoding="utf-8-sig")
        return path

    def test_shared_experiment_results_and_predictions(self):
        src = ROOT / "docs/examples/calibration.csv"
        self.assertEqual(src.read_bytes(), (SCRIPT.parents[1] / "assets/calibration.csv").read_bytes())
        dest = self.folder / "标定结果.svg"
        report = self.fit(src, "load_N", "voltage_mV", "--at", "10", "--at", "22", "--svg", dest)
        self.assertEqual(report["count"], 11)
        self.assertAlmostEqual(report["slope"], 0.5, places=13)
        self.assertAlmostEqual(report["intercept"], 0.10090909090909)
        self.assertAlmostEqual(report["predictions"][0]["estimate"], 5.10090909090909)
        self.assertEqual([v["extrapolated"] for v in report["predictions"]], [False, True])
        self.assertGreater(report["r_squared"], 0.9999)
        self.assertAlmostEqual(report["worst_residual"]["residual"], -0.02090909090909)
        self.assertEqual(report["worst_residual"]["line"], 3)
        self.assertEqual(report["worst_lines"], [3, 8, 10])
        self.assertGreater(report["rmse"], 0.01)
        chart = ElementTree.parse(dest).getroot()
        self.assertEqual(len(chart.findall(".//{*}circle")), 22)
        self.assertIn("voltage_mV", "".join(chart.itertext()))
        self.assertIn("load_N", "".join(chart.itertext()))

    def test_high_offset_and_negative_slope_survive_spreadsheet_export(self):
        f = self.table("tick_ns;响应\n1700000000000000001;4\n1700000000000000002;2\n1700000000000000003;0\n")
        svg = self.folder / "scope.svg"
        report = self.fit(f, "tick_ns", "响应", "--delimiter", "semicolon",
                          "--at", "1700000000000000002", "--svg", svg, "--lang", "zh")
        self.assertEqual(report["slope"], -2)
        self.assertEqual(report["intercept"], 3400000000000000006)
        self.assertEqual(report["predictions"][0]["estimate"], 2)
        self.assertEqual(report["predictions"][0]["input"], 1700000000000000002)
        self.assertEqual(report["r_squared"], 1)
        self.assertEqual(report["rmse"], 0)
        self.assertEqual(report["worst_lines"], [])
        chart = ElementTree.parse(svg).getroot()
        self.assertEqual(len({p.attrib["cx"] for p in chart.findall(".//{*}circle")}), 3)
        self.assertIn("残差", "".join(chart.itertext()))

    def test_fractional_epoch_labels_and_exact_predictions(self):
        for zeros in ("00000", "00000000"):
            with self.subTest(digits=len(zeros) + 1):
                times = ["1700000000." + zeros + str(i) for i in (1, 2, 3)]
                f = self.table("epoch_s,value\n" + "".join(
                    f"{t},{i}\n" for i, t in enumerate(times)))
                svg = self.folder / f"clock-{len(zeros)}.svg"
                report = self.fit(f, "epoch_s", "value", "--at", times[1], "--svg", svg)
                self.assertEqual(report["predictions"][0]["estimate"], 1)
                labels = list(ElementTree.parse(svg).getroot().itertext())
                self.assertIn(f"Δ epoch_s   (0 = {times[0]})", labels)
                for i, t in enumerate(times):
                    self.assertIn(f"{i + 2} · {t}, {i}", labels)
                if len(zeros) == 8:
                    self.assertEqual(report["x_range_exact"], [times[0], times[-1]])
                    self.assertEqual(report["predictions"][0]["input_exact"], times[1])

    def test_constant_response_two_points_and_escaped_labels(self):
        src = self.table("T & U\tV < 3\n2\t1.5\n1\t1.5\n")
        dest = self.folder / "constant.svg"
        r = self.fit(src, "T & U", "V < 3", "--delimiter", "tab", "--svg", dest)
        self.assertIsNone(r["r_squared"])
        self.assertEqual(r["slope"], 0)
        self.assertEqual(r["rmse"], 0)
        self.assertCountEqual(r["warnings"], ["two_points_only", "constant_response"])
        self.assertIn("T & U", "".join(ElementTree.parse(dest).getroot().itertext()))

    def test_invalid_input_writes_nothing_and_existing_chart_is_preserved(self):
        dest = self.folder / "new.svg"
        for text in ["x,y\n0,1\n", "x,y\n0,1\n0,3\n", "x,y\n0,1\n1,NaN\n",
                     "x,y\n0,1\n1,\n", "x,y\n0,1\n1,3,4\n", "x,y,y\n0,1,1\n1,2,2\n",
                     "x,y\n0,1\n1,1e999999\n", 'x,y\n0,1\n1,"broken\n']:
            with self.subTest(text=text):
                self.fit(self.table(text), "x", "y", "--svg", dest, success=False)
                self.assertFalse(dest.exists())
        f = self.table("x,y\n0,1\n1,3\n")
        self.fit(f, "x", "x", "--svg", dest, success=False)
        self.fit(f, "x", "y", "--at", "inf", "--svg", dest, success=False)
        self.assertFalse(dest.exists())
        dest.write_bytes(b"original")
        self.fit(f, "x", "y", "--svg", dest, success=False)
        self.assertEqual(dest.read_bytes(), b"original")
