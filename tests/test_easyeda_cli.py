import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "easyeda-format-skill"


def pcb_sample(schema):
    example = SKILL / "examples" / "PCB" / f"{schema}.md"
    row = next(line for line in example.read_text(encoding="utf-8").splitlines()
               if line.startswith('{"type":'))
    return json.loads(row.split("||", 1)[1].removesuffix("|"))


def record(kind, data, ticket, identifier=None):
    header = {"type": kind, "ticket": ticket}
    if identifier:
        header["id"] = identifier
    return json.dumps(header) + "||" + json.dumps(data) + "|\n"


class EasyEdaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("node"):
            raise unittest.SkipTest("EasyEDA format validation needs Node.js")
        probe = subprocess.run(["node", "-p", "require.resolve('ajv')"],
                               cwd=SKILL, capture_output=True)
        if probe.returncode:
            raise unittest.SkipTest("EasyEDA format validation needs Ajv")

    def cli(self, *args, code=0):
        result = subprocess.run(["node", "validate.js", *args], cwd=SKILL,
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        if result.stdout:
            output = json.loads(result.stdout)
            self.assertEqual(output["valid"], code == 0)
            return output
        self.assertNotEqual(code, 0)

    def test_voltage_divider_trace_records(self):
        # Three top-layer traces. The two gaps represent the resistor footprints.
        rows = [record("DOCHEAD", {"docType": "PCB", "client": "dace112233445566",
                                   "uuid": "badd112233445566"}, 0),
                record("CANVAS", pcb_sample("t-canvas"), 1, "CANVAS"),
                record("META", dict(pcb_sample("tm-pcb"), title="3.3 V divider", source="",
                                    board="", folder=""), 2, "META")]
        for ticket, net in enumerate(("+3V3", "ADC_MID", "GND"), 3):
            x = 200 * (ticket - 3)
            trace = dict(pcb_sample("t-pcb-line"), netName=net, startX=x, endX=x + 100,
                         startY=0, endY=0, width=10, layerId=1, zIndex=ticket)
            rows.append(record("LINE", trace, ticket, f"{ticket:016x}"))
        with tempfile.TemporaryDirectory() as folder:
            board = Path(folder) / "divider.txt"
            board.write_bytes("".join(rows).encode("utf-8"))
            for row in board.read_text(encoding="utf-8").splitlines(keepends=True):
                self.cli("--doc", "PCB", row)
            self.assertEqual(board.read_bytes(), (SKILL / "examples" / "divider.txt").read_bytes()
                             .replace(b"\r\n", b"\n"))
        self.cli("PCB_LINE", rows[-1].rstrip("|\n"))
        self.cli("--doc", "PCB", rows[-1].rstrip("\n") + "|", code=1)
        wrong = self.cli("PCB_LINE", rows[-1].replace('"LINE"', '"PAD"'), code=1)
        self.assertEqual(wrong["errors"][0]["field"], "type")
        del trace["endY"]
        missing = self.cli("--doc", "PCB", record("LINE", trace, 6, "0000000000000006"), code=1)
        self.assertIn("endY", [error["field"] for error in missing["errors"]])

    def test_silkscreen_label_preserves_literal_separator(self):
        label = dict(pcb_sample("t-pcb-string"), layerId=3, text='Test "R1 || R2"')
        self.cli("PCB_STRING", json.dumps(label))
        self.cli("--doc", "PCB", record("STRING", label, 7, "0000000000000007"))

    def test_object_snap_scope_uses_layer_names_instead_of_numbers(self):
        for scope in ("CURRENT_LAYER", "ALL_LAYERS"):
            self.cli("REFERENCE_E-SNAP-SCOPE", json.dumps(scope))
        self.cli("REFERENCE_E-SNAP-SCOPE", "1", code=1)


@unittest.skipUnless(shutil.which("node"), "requires Node.js")
class EasyEdaDocumentTests(unittest.TestCase):
    def test_divider_needs_metadata_even_when_each_remaining_record_is_valid(self):
        original = (SKILL / "examples" / "divider.txt").read_text(encoding="utf-8")
        incomplete = "".join(line for line in original.splitlines(keepends=True)
                             if json.loads(line.split("||", 1)[0])["type"] != "META")
        with tempfile.TemporaryDirectory() as folder:
            board = Path(folder) / "分压器 demo.txt"
            no_folder = original.replace(', "folder": ""', "")
            for text, missing in ((original, None), (incomplete, "META"), (no_folder, "folder")):
                code = int(missing is not None)
                board.write_bytes(text.encode("utf-8"))
                run = subprocess.run(["node", str(SKILL / "validate-source.js"), str(board), "--json"],
                                     cwd=folder, capture_output=True, encoding="utf-8", timeout=30)
                self.assertEqual(run.returncode, code, run.stderr + run.stdout)
                report = json.loads(run.stdout)
                self.assertEqual(report["ok"], code == 0)
                if code:
                    expected = "COMPANION_MISSING" if missing == "META" else "SCHEMA_REQUIRED"
                    self.assertIn(expected, report["summary"]["byCode"])
                    self.assertIn(missing, report["problems"][0]["message"])
                else:
                    self.assertEqual(report["summary"]["byCode"], {})
                self.assertEqual(board.read_bytes(), text.encode("utf-8"))
