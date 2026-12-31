"""Exercise installed pstack methods without a global configuration or a model call."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
NAMES = set(("bro correct create-verification-skill in-your-own-words maintain-verification-skill "
             "no-prose poteto-help poteto-mode reframe setup-pstack sharpen").split())


class PstackTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.dest = self.work / "用户 skills"

    def call(self, script, *args, code=0):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", script, *args],
                                cwd=self.work, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def kit(self, command, *options, **kwargs):
        return self.call(ROOT / "install.py", command, "--dest", self.dest, *options, **kwargs)

    def test_profile_is_self_contained_and_can_be_removed(self):
        self.assertEqual(set(self.kit("list", "--profile", "pstack").splitlines()), NAMES)
        self.kit("install", "--profile", "pstack")
        self.assertEqual({f.parent.name for f in self.dest.glob("*/SKILL.md")}, NAMES)
        for name in NAMES:
            skill = self.dest / name
            self.assertIn("Lauren Tan", (skill / "LICENSE").read_text(encoding="utf-8"))
            for doc in skill.rglob("*.md"):
                body = doc.read_text(encoding="utf-8")
                self.assertNotRegex(body, r"(?i)[a-z]:[\\/]users[\\/]|\.codex/skill-tools/|/\.codex/skill-libraries")
                for url in re.findall(r"\]\(([^)#]+)\)", body):
                    if url.startswith("https://"):
                        continue
                    path = (doc.parent / url).resolve()
                    self.assertTrue(path.is_relative_to(skill.resolve()) and path.is_file(), url)
        self.kit("uninstall", "--profile", "pstack")
        self.assertFalse(list(self.dest.glob("*/SKILL.md")))

    def test_project_preferences_preview_export_and_conflicts(self):
        self.kit("install", "--skill", "setup-pstack")
        script = self.dest / "setup-pstack/scripts/preferences.py"
        out = self.work / "项目.json"
        flags = ("--budget", "medium", "--role", "bug-fix=inherit-parent")
        default = json.loads(self.call(script))
        self.assertEqual(default["budget"], "inherit")
        preview = json.loads(self.call(script, *flags))
        self.assertFalse(out.exists())
        self.assertEqual(preview["budget"], "medium")
        self.assertEqual(preview["roles"]["bug-fix"], "inherit-parent")
        self.call(script, *flags, "--output", out)
        original = out.read_bytes()
        self.assertEqual(json.loads(original), preview)
        self.assertEqual(json.loads(self.call(script, "--input", out)), preview)
        revised = json.loads(self.call(script, "--input", out, "--role", "review=example-model"))
        self.assertEqual(revised["budget"], "medium")
        self.assertEqual(revised["roles"]["review"], "example-model")
        self.call(script, "--budget", "large", "--output", out, code=2)
        self.assertEqual(out.read_bytes(), original)
        for args in (("--budget", "unbounded"), ("--role", "missing=abc"),
                     ("--role", "review=too many spaces"),
                     ("--role", "review=a", "--role", "review=b")):
            self.call(script, *args, "--output", "bad.json", code=2)
        self.assertFalse((self.work / "bad.json").exists())
        out.write_text('{"budget":"small","roles":{},"unknown":true}', encoding="utf-8")
        self.call(script, "--input", out, code=2)

    def test_abbreviated_option_cannot_remove_an_installed_skill(self):
        self.kit("install", "--skill", "sensor-log-check")
        self.kit("uninstall", "--sk", "sensor-log-check", code=2)
        self.assertTrue((self.dest / "sensor-log-check/SKILL.md").is_file())
