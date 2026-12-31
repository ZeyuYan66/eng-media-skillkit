"""Match ZIP or tar.xz downloads against checksums and the checkout, then run the kit."""

import argparse
import hashlib
from pathlib import Path
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

if __package__:
    from . import build_release
else:
    import build_release


def check_download(archive):
    match = re.fullmatch(r"eng-media-skillkit-(v[0-9]+\.[0-9]+\.[0-9]+)\.(zip|tar\.xz)", archive.name)
    if not match:
        raise ValueError(f"unexpected release filename: {archive.name}")
    manifest = archive.with_name("SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksums = [line for line in manifest if line.endswith(f"  {archive.name}")]
    if checksums != [f"{digest}  {archive.name}"]:
        raise ValueError(f"incorrect or missing published checksum for {archive.name}")
    for guide in ("README.md", "README.en.md"):
        text = (build_release.ROOT / guide).read_text(encoding="utf-8")
        if f"/releases/download/{match[1]}/{archive.name})" not in text:
            raise ValueError(f"{guide} does not link to {archive.name}")


def check_payload(archive, expected, destination=None):
    """Accept known regular files only. Never let an archive choose a destination path."""
    remaining = set(expected)

    def compare(name, size, mode, stream):
        if name not in remaining:
            raise ValueError(f"unexpected or duplicate member: {name}")
        remaining.remove(name)
        source = expected[name]
        wanted = build_release.release_bytes(source)
        data = stream.read(len(wanted) + 1)
        if size != len(wanted) or data != wanted:
            raise ValueError(f"archive contents differ from checkout: {name}")
        if mode != (0o755 if source.suffix == ".sh" else 0o644):
            raise ValueError(f"unexpected file permissions: {name}")
        if source.suffix == ".sh" and b"\r\n" in wanted:
            raise ValueError(f"shell script needs Unix line endings: {name}")
        if destination is not None:
            target = destination / source.relative_to(build_release.ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as output:
                output.write(data)
            if sys.platform != "win32":
                target.chmod(mode)

    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as bundle:
            for item in bundle.infolist():
                mode = item.external_attr >> 16
                if not stat.S_ISREG(mode):
                    raise ValueError(f"not a regular ZIP member: {item.filename}")
                with bundle.open(item) as stream:
                    compare(item.filename, item.file_size, stat.S_IMODE(mode), stream)
    else:
        with tarfile.open(archive, "r:xz") as bundle:
            for item in bundle:
                if not item.isfile() or item.sparse:
                    raise ValueError(f"not a regular tar member: {item.name}")
                with bundle.extractfile(item) as stream:
                    compare(item.name, item.size, item.mode, stream)
    if remaining:
        raise ValueError(f"archive is missing {len(remaining)} file(s)")


def verify(archive, expected_skills, also=None):
    expected = {
        "eng-media-skillkit/" + path.relative_to(build_release.ROOT).as_posix(): path
        for path in build_release.paths()
    }
    count = build_release.check_skills()
    if count != expected_skills:
        raise ValueError(f"expected {expected_skills} skills, found {count}")
    with tempfile.TemporaryDirectory() as temp:
        kit = Path(temp) / "eng-media-skillkit"
        for package in (archive, also):
            if package is None:
                continue
            check_download(package)
            check_payload(package, expected, kit if package is archive else None)
            print(f"Verified {len(expected)} files and {count} skills in {package.name}.", flush=True)
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=kit, check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--also", type=Path, help="match a second archive before running the suite once")
    parser.add_argument("--skills", required=True, type=int, help="number of skills in this release")
    args = parser.parse_args()
    verify(args.archive, args.skills, args.also)
