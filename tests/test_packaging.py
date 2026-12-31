"""Exercise the ZIP writer against small simulated Git checkouts."""

import contextlib
import hashlib
import io
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from unittest import mock
import zipfile

from tools import build_release, verify_release


class PackagingTests(unittest.TestCase):
    def build(self, root, eol, **options):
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
            build_release.build("1.0.0", root / "out", **options)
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

    def test_compact_archive_matches_zip_including_modes_and_checksums(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = self.build(root / "a", b"\n", xz=True)
            second = self.build(root / "b", b"\r\n", xz=True)
            compact = archive.with_suffix(".tar.xz")
            self.assertEqual(compact.read_bytes(), second.with_suffix(".tar.xz").read_bytes())
            sums = archive.with_name("SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
            self.assertEqual(sums, [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name
                                    for p in (archive, compact)])
            with zipfile.ZipFile(archive) as first, tarfile.open(compact, "r:xz") as other:
                self.assertEqual(first.namelist(), other.getnames())
                for member in other:
                    self.assertTrue(member.isfile())
                    self.assertEqual(first.read(member.name), other.extractfile(member).read())
                    self.assertEqual(first.getinfo(member.name).external_attr >> 16 & 0o777, member.mode)

    def test_rejects_hidden_local_config_before_replacing_a_release(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = self.build(root, b"\n")
            original = archive.read_bytes()
            (root / "skills/demo/.env.local").write_text("TEST=1", encoding="utf-8")
            with mock.patch.multiple(build_release, ROOT=root, ORIGINAL={"demo"}, INCLUDE_FILES=(),
                                     INCLUDE_DIRS=("skills",)), self.assertRaisesRegex(ValueError, "local"):
                build_release.build("1.0.0", root / "out")
            self.assertEqual(archive.read_bytes(), original)

    def test_compact_validator_rejects_links_duplicates_and_unlisted_names(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "note.txt"
            source.write_bytes(b"ok")
            name = "eng-media-skillkit/note.txt"
            expected = {name: source}
            for kind in ("ok", "link", "duplicate", "outside", "missing", "changed"):
                path = root / (kind + ".tar.xz")
                with tarfile.open(path, "w:xz", preset=0) as bundle:
                    item = tarfile.TarInfo("../note.txt" if kind == "outside" else name)
                    if kind == "link":
                        item.type = tarfile.SYMTYPE
                        item.linkname = "../note.txt"
                        bundle.addfile(item)
                    elif kind != "missing":
                        item.size = 2
                        bundle.addfile(item, io.BytesIO(b"no" if kind == "changed" else b"ok"))
                        if kind == "duplicate":
                            bundle.addfile(item, io.BytesIO(b"ok"))
                with self.subTest(kind=kind):
                    if kind == "ok":
                        verify_release.check_payload(path, expected)
                    else:
                        with self.assertRaises(ValueError):
                            verify_release.check_payload(path, expected)

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_build_from_git_rejects_untracked_work_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.build(root, b"\n")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "-c", "core.autocrlf=false", "add", "skills"], cwd=root, check=True)
            with mock.patch.multiple(build_release, ROOT=root, ORIGINAL={"demo"}, INCLUDE_FILES=(),
                                     INCLUDE_DIRS=("skills",)):
                list(build_release.paths())
                (root / "skills/demo/notes.txt").write_text("local draft", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "untracked"):
                    list(build_release.paths())

    def test_include_file_links_are_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            doc = root / "README.md"
            doc.write_text("example", encoding="utf-8")
            with mock.patch.multiple(build_release, ROOT=root, INCLUDE_FILES=(doc.name,), INCLUDE_DIRS=()), \
                    mock.patch.object(Path, "is_symlink", return_value=True), \
                    self.assertRaisesRegex(ValueError, "links"):
                list(build_release.paths())
