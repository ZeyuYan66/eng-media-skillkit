from pathlib import Path
import re
import unittest
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


class GuideTests(unittest.TestCase):
    def test_codex_entry_points_keep_supported_fields_and_manual_triggers(self):
        allowed = {"name", "description", "metadata", "license", "allowed-tools"}
        for doc in (ROOT / "skills").glob("*/SKILL.md"):
            with self.subTest(skill=doc.parent.name):
                header = doc.read_text(encoding="utf-8-sig").split("---", 2)[1]
                self.assertLessEqual(set(re.findall(r"^([\w-]+):", header, re.M)), allowed)
                if re.search(r"^  disable-model-invocation: ['\"]?true", header, re.M):
                    policy = (doc.parent / "agents/openai.yaml").read_text(encoding="utf-8")
                    self.assertRegex(policy, r"(?m)^policy:\s*\n  allow_implicit_invocation: false\s*$")

    def test_data_and_reporting_guides_are_portable(self):
        for name in ("experimental-design", "statistical-analysis", "statistical-power",
                     "uncertainty-and-units", "pandas-pro", "sql-pro", "spec-miner",
                     "software-engineering-guides", "web-performance", "baoyu-format-markdown"):
            with self.subTest(skill=name):
                skill = ROOT / "skills" / name
                self.assertTrue((skill / "SKILL.md").is_file())
                self.assertTrue(any(skill.glob("LICENSE*")))
                for doc in skill.rglob("*.md"):
                    self.assertNotRegex(doc.read_text(encoding="utf-8-sig"),
                                        r"(?i)[a-z]:[/\\]users[/\\]|\.codex/skill-tools/|python\.cmd")

    def test_install_guides_point_to_the_current_public_bundle(self):
        release = (ROOT / "docs/MAINTAINING.md").read_text(encoding="utf-8")
        version = re.search(r"^## (v\d+\.\d+\.\d+) ", release, re.M).group(1)
        base = f"https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/{version}/"
        archive = f"{base}eng-media-skillkit-{version}.zip"
        for name in ("README.md", "README.en.md", "docs/MAINTAINING.md", "docs/MAINTAINING.en.md"):
            with self.subTest(guide=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                downloads = re.findall(r"\]\((https://[^)]+\.zip)\)", text)
                self.assertEqual(downloads[0], archive)
                self.assertIn(f"]({base}eng-media-skillkit-{version}.tar.xz)", text)
                self.assertIn(f"]({base}SHA256SUMS.txt)", text)
                self.assertNotRegex(text, r"/main/(?:eng-media-skillkit/)?downloads/[^)]+\.zip")
                if name.startswith("README"):
                    self.assertIn("](docs/SKILLS.md)", text)
                    self.assertIn("install.py list --search", text)
                    for snippet in ("--profile engineering", "--profile video", "--profile pstack", "--dry-run",
                                    "sensor-log-check/scripts/check_log.py", "--media-dir docs/examples",
                                    "calibration-fit/scripts/fit.py", "--mp4 "):
                        self.assertIn(snippet, text)

    def test_bilingual_index_matches_the_shipped_skills(self):
        text = (ROOT / "docs/SKILLS.md").read_text(encoding="utf-8")
        actual = re.findall(r"\[([a-z0-9_-]+)\]\(\.\./skills/\1/SKILL\.md\)", text)
        expected = [p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")]
        self.assertCountEqual(actual, expected)
        self.assertIn("字幕", text)
        self.assertIn("subtitles", text)

    def test_local_links_in_extracted_guides(self):
        for name in ("README.md", "README.en.md", "docs/SKILLS.md", "THIRD_PARTY.md", "THIRD_PARTY.en.md",
                     "docs/MAINTAINING.md", "docs/MAINTAINING.en.md", "docs/DATA-EXAMPLES.md",
                     "skills/lab-demo-edit/SKILL.md", "skills/lab-demo-edit/references/guide.en.md",
                     "skills/sensor-log-check/SKILL.md", "skills/sensor-log-check/references/guide.en.md",
                     "skills/calibration-fit/SKILL.md", "skills/calibration-fit/references/guide.en.md"):
            guide = ROOT / name
            for link in re.findall(r"\]\(([^)]+)\)", guide.read_text(encoding="utf-8")):
                url = urlsplit(link)
                if url.scheme or not url.path:
                    continue
                with self.subTest(guide=name, link=link):
                    self.assertTrue((guide.parent / url.path).is_file())
