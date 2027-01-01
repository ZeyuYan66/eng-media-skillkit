"""Verify provenance and build offline ZIP and optional compact tar.xz packages."""

import argparse
from contextlib import ExitStack
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import subprocess
import tarfile
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = {"engineering-media-studio", "lab-demo-edit", "sensor-log-check", "calibration-fit"}
INCLUDE_DIRS = ("catalog", "docs", "skills", "tests", "tools")
INCLUDE_FILES = (
    "install.py", "LICENSE", "README.md", "README.en.md",
    "THIRD_PARTY.md", "THIRD_PARTY.en.md",
)
IGNORED = {".git", ".DS_Store", "node_modules", "__pycache__"}
TEXT_TYPES = {".csv", ".drawio", ".js", ".json", ".jsonl", ".md", ".py", ".sh",
              ".srt", ".txt", ".yaml", ".yml"}


def release_bytes(path):
    """Use LF for UTF-8 sources even in existing CRLF checkouts. Preserve assets verbatim."""
    data = path.read_bytes()
    if path.suffix.lower() in TEXT_TYPES or path.name in {"LICENSE", "NOTICE"}:
        if b"\r\n" in data and b"\0" not in data:
            data.decode("utf-8")
            return data.replace(b"\r\n", b"\n")
    return data


def check_skills():
    folders = {path.name: path for path in (ROOT / "skills").iterdir() if path.is_dir()}
    entries = []
    for name in ("bundled", "additional"):
        path = ROOT / "catalog" / f"{name}.json"
        entries.extend(json.loads(path.read_text(encoding="utf-8"))["skills"])
    upstream = {entry["name"] for entry in entries}
    if len(upstream) != len(entries) or set(folders) != ORIGINAL | upstream or ORIGINAL & upstream:
        raise ValueError("skills and provenance inventories disagree")
    for name, folder in folders.items():
        headline = (folder / "SKILL.md").read_text(encoding="utf-8-sig").split("---", 2)[1]
        if not re.search(rf"^name:\s*['\"]?{re.escape(name)}['\"]?\s*$", headline, re.M):
            raise ValueError(f"skill name differs from folder: {name}")
        if not re.search(r"^description:", headline, re.M):
            raise ValueError(f"missing skill description: {name}")
        if not any(file.is_file() for file in folder.glob("LICENSE*")):
            raise ValueError(f"missing license: {name}")
    return len(folders)


def paths():
    """Inspect roots as well as children. Never descend into links or local dependencies."""
    tracked = None
    if (ROOT / ".git").exists():
        tracked = set(subprocess.check_output(
            ["git", "ls-files", "-z", "--", *INCLUDE_FILES, *INCLUDE_DIRS], cwd=ROOT,
        ).decode("utf-8").split("\0"))

    def visit(path):
        if path.name in IGNORED or path.suffix.lower() in {".pyc", ".pyo"}:
            return
        info = path.lstat()
        rel = path.relative_to(ROOT).as_posix()
        if path.is_symlink() or getattr(info, "st_file_attributes", 0) & 1024:
            raise ValueError(f"links are unsupported: {rel}")
        if (path.name.startswith(".") or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}
                or path.name.lower().endswith((".local.json", ".local.toml"))):
            raise ValueError(f"unexpected local file: {rel}")
        if stat.S_ISDIR(info.st_mode):
            for child in path.iterdir():
                yield from visit(child)
        elif stat.S_ISREG(info.st_mode):
            if tracked is not None and rel not in tracked:
                raise ValueError(f"untracked release file: {rel}")
            yield path
        else:
            raise ValueError(f"unsupported file type: {rel}")

    for name in (*INCLUDE_FILES, *INCLUDE_DIRS):
        yield from visit(ROOT / name)


def write_archives(files, archive, compact):
    seen = set()
    with ExitStack() as stack:
        bundle = stack.enter_context(zipfile.ZipFile(archive, "w"))
        if compact:
            tar = stack.enter_context(tarfile.open(compact, "w:xz", format=tarfile.PAX_FORMAT, preset=6))
        for path in files:
            name = "eng-media-skillkit/" + path.relative_to(ROOT).as_posix()
            if name.casefold() in seen:
                raise ValueError(f"duplicate filename on case-insensitive filesystems: {name}")
            seen.add(name.casefold())
            entry = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            mode = 0o755 if path.suffix == ".sh" else 0o644
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | mode) << 16
            data = release_bytes(path)
            bundle.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            if compact:
                member = tarfile.TarInfo(name)
                member.size = len(data)
                member.mode = mode
                member.mtime = 1767225600
                tar.addfile(member, io.BytesIO(data))


def build(version, output, xz=False):
    files = sorted(paths(), key=lambda path: path.relative_to(ROOT).as_posix())
    count = check_skills()
    output.mkdir(parents=True, exist_ok=True)
    digest_file = output / "SHA256SUMS.txt"
    if digest_file.is_symlink():
        raise ValueError("checksum list must not be a link")
    previous = digest_file.read_text(encoding="utf-8").splitlines() if digest_file.exists() else []
    with tempfile.TemporaryDirectory(dir=output) as temp:
        archive = Path(temp) / f"eng-media-skillkit-v{version}.zip"
        compact = archive.with_suffix(".tar.xz") if xz else None
        write_archives(files, archive, compact)
        packages = [archive, compact] if compact else [archive]
        checksums = [line for line in previous if not any(line.endswith(f"  {p.name}") for p in packages)]
        for package in packages:
            digest = hashlib.sha256(package.read_bytes()).hexdigest()
            checksums.append(f"{digest}  {package.name}")
        pending = Path(temp) / digest_file.name
        pending.write_text("\n".join(checksums) + "\n", encoding="utf-8", newline="\n")
        for package in packages:
            size = package.stat().st_size
            package.replace(output / package.name)
            print(f"{package.name}: {count} skills, {len(files)} files, {size} bytes")
        pending.replace(digest_file)
        print("\n".join(checksums[-len(packages):]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--xz", action="store_true", help="also build a compact tar.xz with the same files")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("use a numeric version (for example, 1.0.0)")
    build(args.version, args.output, xz=args.xz)


if __name__ == "__main__":
    main()
