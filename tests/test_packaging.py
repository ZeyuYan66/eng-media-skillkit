"""Exercise the ZIP writer against small simulated Git checkouts."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

from tools import build_release


class PackagingTests(unittest.TestCase):
    def build(self, root, eol):
        folder = root / "skills" / "demo"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_bytes(b"---\nname: demo\ndescription: demo\n---\n".replace(b"\n", eol))
        (folder / "LICENSE").write_bytes(b"Example" + eol)
        (folder / "part.step").write_bytes(b"original\r\nCAD\r\n")
        (folder / "raw.bin").write_bytes(b"\x00\r\n\xff")
        (folder / "node_modules").mkdir()
        (folder / "node_modules" / "temp").write_bytes(b"ignored")
        (root / "catalog").mkdir()
        for name in ("bundled", "additional"):
            (root / "catalog" / f"{name}.json").write_bytes(b'{"skills":[]}')
        with mock.patch.multiple(build_release, ROOT=root, ORIGINAL={"demo"},
                                 INCLUDE_FILES=(), INCLUDE_DIRS=("skills",)), \
                contextlib.redirect_stdout(io.StringIO()):
            build_release.build("1.0.0", root / "out")
        return root / "out" / "eng-media-skillkit-v1.0.0.zip"

    def test_checkout_line_endings_do_not_change_release_or_normalize_cad_files(self):
        with tempfile.TemporaryDirectory() as temp:
            left = self.build(Path(temp) / "one", b"\n")
            right = self.build(Path(temp) / "two", b"\r\n")
            self.assertEqual(left.read_bytes(), right.read_bytes())
            with zipfile.ZipFile(left) as archive:
                base = "eng-media-skillkit/skills/demo/"
                self.assertEqual(archive.read(base + "part.step"), b"original\r\nCAD\r\n")
                self.assertEqual(archive.read(base + "raw.bin"), b"\x00\r\n\xff")

    def test_ignored_parent_does_not_drop_the_contents_of_the_kit(self):
        with tempfile.TemporaryDirectory() as temp:
            path = self.build(Path(temp) / "node_modules" / "kit", b"\n")
            with zipfile.ZipFile(path) as archive:
                self.assertIn("eng-media-skillkit/skills/demo/SKILL.md", archive.namelist())
                self.assertFalse(any("node_modules" in name for name in archive.namelist()))
