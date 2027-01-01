"""Convert straight cuts in source seconds to a continuous edit, SRT or local MP4."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
import re
import subprocess
import sys
from pathlib import Path, PureWindowsPath
from typing import NamedTuple


LOCAL_INPUT = ["-protocol_whitelist", "file", "-format_whitelist",
               "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,flv,mpeg,mpegts"]


class Cut(NamedTuple):
    clip: Path
    start: Decimal
    end: Decimal
    frames: int


def milliseconds(value):
    value = (value or "").strip()
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,3})?", value):
        raise ValueError(f"invalid source time {value!r} (use seconds, up to 3 decimals)")
    seconds, _, fraction = value.partition(".")
    return int(seconds) * 1000 + int(fraction.ljust(3, "0"))


def timestamp(value):
    seconds, ms = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def video_info(path):
    """Read the video track only. A longer audio track cannot extend a shot."""
    try:
        probe = subprocess.run(
            ["ffprobe", "-v", "error", *LOCAL_INPUT,
             "-select_streams", "V:0", "-show_entries",
             "stream=duration,start_time:stream_tags=DURATION:format=format_name",
             "-of", "json", str(path)],
            stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=30,
        )
    except FileNotFoundError as exc:
        raise ValueError("--media-dir needs ffprobe on PATH") from exc
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"ffprobe could not read video: {path.name}") from exc
    try:
        info = json.loads(probe.stdout)
        track = info["streams"][0]
        start = Decimal(track.get("start_time", "0"))
        if not start.is_finite():
            raise ValueError
        if track.get("duration") not in (None, "N/A"):
            length = Decimal(track["duration"])
        elif "matroska" in info["format"]["format_name"].split(","):
            # FFmpeg writes a Matroska track end timestamp, including its start offset.
            stamp = track["tags"]["DURATION"]
            parts = re.fullmatch(r"([0-9]+):([0-5][0-9]):([0-5][0-9](?:\.[0-9]{1,9})?)", stamp)
            if not parts:
                raise ValueError
            hours, minutes, seconds = parts.groups()
            if "start_time" not in track or start < 0:
                raise ValueError
            length = int(hours) * 3600 + int(minutes) * 60 + Decimal(seconds) - start
        else:
            raise ValueError
        if not length.is_finite() or length <= 0:
            raise ValueError
        return length, start
    except (InvalidOperation, ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
        raise ValueError(f"no usable video track duration: {path.name}") from exc


def video_seconds(path):
    return video_info(path)[0]


def media_path(root, source):
    # Treat both slash styles consistently when sharing a CSV across platforms.
    relative = PureWindowsPath(source)
    if relative.anchor or ".." in relative.parts or ":" in source:
        raise ValueError(f"use a relative filename inside --media-dir: {source}")
    clip = root.joinpath(*relative.parts).resolve()
    if not clip.is_relative_to(root) or not clip.is_file():
        raise ValueError(f"expected a file inside --media-dir: {source}")
    return clip


def read_timeline(path, media_dir=None, fps=None):
    shots, subtitles, cuts = [], [], []
    videos = {}
    if fps and media_dir is None:
        raise ValueError("--mp4 requires --media-dir")
    if media_dir is not None:
        media_dir = media_dir.resolve()
        if not media_dir.is_dir():
            raise ValueError(f"missing media directory: {media_dir}")
    cursor = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != ["source", "in", "out", "caption"]:
            raise ValueError("expected CSV header: source,in,out,caption")
        for row in reader:
            try:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError("expected four fields (quote captions containing commas)")
                if any(ord(ch) < 32 for ch in row["source"]):
                    raise ValueError("source filename contains a control character")
                source = row["source"].strip()
                start, end = milliseconds(row["in"]), milliseconds(row["out"])
                if not source or end <= start:
                    raise ValueError("provide a source and an out point after the in point")
                next_cursor = cursor + end - start
                begin_ms, finish_ms = cursor, next_cursor
                if media_dir is not None:
                    clip = media_path(media_dir, source)
                    if clip not in videos:
                        videos[clip] = video_info(clip)
                    duration, offset = videos[clip]
                    if end > duration * 1000:
                        raise ValueError(f"out point {row['out']} s exceeds video duration "
                                         f"{duration} s for {source}")
                    if fps:
                        # Round cumulative boundaries so many fractional cuts cannot drift.
                        first = (cursor * fps + 500) // 1000
                        last = (next_cursor * fps + 500) // 1000
                        if first == last:
                            raise ValueError("shot has no output frame; extend it or increase --fps")
                        begin_ms, finish_ms = first * 1000 // fps, last * 1000 // fps
                        cuts.append(Cut(clip, offset + Decimal(start) / 1000,
                                        offset + Decimal(end) / 1000, last - first))
                interval = f"{timestamp(begin_ms)} --> {timestamp(finish_ms)}"
                shots.append(f"{interval}  {source} [{timestamp(start)} - {timestamp(end)}]")
                caption = "\n".join(line.strip() for line in row["caption"].splitlines() if line.strip())
                if caption:
                    subtitles.append(f"{len(subtitles) + 1}\n{interval}\n{caption}\n\n")
                cursor = next_cursor
            except (ValueError, OSError, RuntimeError) as exc:
                raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
    if not shots:
        raise ValueError("no shots found")
    return shots, "".join(subtitles), cuts


def timeline(path, media_dir=None):
    shots, subtitles, _ = read_timeline(path, media_dir)
    return shots, subtitles


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--srt", type=Path, help="new subtitle file to create (omit for preview)")
    parser.add_argument("--media-dir", type=Path, help="check cuts against local video files with ffprobe")
    parser.add_argument("--mp4", type=Path, help="render a new H.264 MP4 with FFmpeg")
    parser.add_argument("--size", help="even output dimensions for --mp4 (default 1280x720)")
    parser.add_argument("--fps", type=int, choices=(24, 25, 30, 50, 60), help="output frame rate (default 24)")
    args = parser.parse_args()
    if not args.mp4 and (args.size is not None or args.fps is not None):
        parser.error("--size and --fps require --mp4")
    # Redirected Windows output can use a legacy code page that loses filenames.
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    try:
        fps = (args.fps or 24) if args.mp4 else None
        shots, subtitles, cuts = read_timeline(args.csv, args.media_dir, fps)
        if args.srt and not subtitles:
            raise ValueError("no captions to export; omit --srt for a timeline preview or video")
        if args.mp4:
            sys.dont_write_bytecode = True
            from render import export
            export(cuts, subtitles, args.mp4, args.srt, fps, args.size or "1280x720", LOCAL_INPUT)
        elif args.srt is not None:
            with args.srt.open("x", encoding="utf-8", newline="\n") as output:
                output.write(subtitles)
    except (OSError, ValueError, RuntimeError, csv.Error) as exc:
        parser.exit(1, f"{exc}\n")
    print("\n".join(shots))


if __name__ == "__main__":
    main()
