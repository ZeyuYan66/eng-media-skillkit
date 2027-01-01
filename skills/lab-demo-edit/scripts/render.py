"""Render verified local cuts to H.264 with optional AAC and selectable captions."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def tool(command, timeout):
    try:
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError(f"--mp4 needs {command[0]} on PATH") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{command[0]} exceeded {timeout} seconds") from exc
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()[-1000:]
        raise ValueError(f"{command[0]} failed: {detail}")
    return result.stdout


def frame_size(size):
    match = re.fullmatch(r"([0-9]{1,4})x([0-9]{1,4})", size)
    if match:
        w, h = map(int, match.groups())
        if all(16 <= n <= 3840 and not n % 2 for n in (w, h)) and w * h <= 3840 * 2160:
            return w, h
    raise ValueError("use even --size dimensions from 16 to 3840, up to 3840x2160 pixels")


def command(cuts, fps, width, height, local_input, captions, movie):
    # Only numeric parameters enter the graph. Filenames and text stay outside it.
    audio = {}
    for clip in dict.fromkeys(c.clip for c in cuts):
        streams = tool(["ffprobe", "-v", "error", *local_input, "-select_streams", "a:0",
                        "-show_entries", "stream=index", "-of", "json", str(clip)], 30)
        audio[clip] = bool(json.loads(streams).get("streams"))
    sound = any(audio.values())
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", "-copyts",
           "-filter_complex_threads", "1"]
    graph = []
    for i, cut in enumerate(cuts):
        cmd.extend([*local_input, "-threads", "1", "-i", str(cut.clip)])
        start, end = format(cut.start, "f"), format(cut.end, "f")
        # Retain the frame covering the in point even when it started just before it.
        # Clone the last frame for any rounding gap at the end of a shot.
        graph.append(
            f"[{i}:V:0]trim=end={end},setpts=PTS-({start})/TB,tpad=stop_mode=clone:stop_duration=1,"
            f"fps={fps}:start_time=0:round=near,trim=end_frame={cut.frames},"
            f"scale=w='max(2,trunc(min({width},{height}*dar)/2)*2)':"
            f"h='max(2,trunc(min({height},{width}/dar)/2)*2)',setsar=1,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,format=yuv420p,"
            f"settb=1/{fps},setpts=N[v{i}]"
        )
        if sound:
            samples = cut.frames * 48000 // fps
            if audio[cut.clip]:
                chain = (f"[{i}:a:0]atrim=start={start}:end={end},asetpts=PTS-({start})/TB,"
                         "aresample=48000:async=1:first_pts=0,"
                         "aformat=sample_fmts=fltp:channel_layouts=stereo,apad")
            else:
                chain = "anullsrc=sample_rate=48000:channel_layout=stereo,aformat=sample_fmts=fltp"
            graph.append(f"{chain},atrim=end_sample={samples},asetpts=N/SR/TB[a{i}]")
    count = len(cuts)
    graph.append("".join(f"[v{i}]" for i in range(count))
                 + f"concat=n={count}:v=1:a=0,settb=1/{fps},setpts=N[video]")
    if sound:
        graph.append("".join(f"[a{i}]" for i in range(count))
                     + f"concat=n={count}:v=0:a=1,asetpts=N/SR/TB[sound]")
    if captions:
        cmd.extend(["-protocol_whitelist", "file", "-f", "srt", "-i", str(captions)])
    filters = movie.with_suffix(".txt")
    filters.write_text(";\n".join(graph), encoding="ascii")
    # The file form avoids Windows command line limits. FFmpeg 9 removed the legacy flag.
    options = tool(["ffmpeg", "-hide_banner", "-h", "full"], 15)
    graph_flag = "-filter_complex_script" if b"-filter_complex_script " in options else "-/filter_complex"
    cmd.extend([graph_flag, str(filters), "-map", "[video]", "-r", str(fps),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"])
    if sound:
        cmd.extend(["-map", "[sound]", "-c:a", "aac", "-b:a", "160k"])
    if captions:
        cmd.extend(["-map", f"{count}:s:0", "-c:s", "mov_text"])
    cmd.extend(["-map_metadata", "-1", "-map_chapters", "-1", "-movflags", "+faststart", str(movie)])
    return cmd, sound


def verify(movie, frames, fps, sound, captions):
    probe = tool(["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                  "-show_entries", "stream=codec_type,codec_name,nb_frames,duration", "-of", "json",
                  str(movie)], 30)
    tracks = {s["codec_type"]: s for s in json.loads(probe)["streams"]}
    expected = {"video": "h264"}
    if sound:
        expected["audio"] = "aac"
    if captions:
        expected["subtitle"] = "mov_text"
    if {k: v["codec_name"] for k, v in tracks.items()} != expected:
        raise ValueError("unexpected output tracks")
    if tracks["video"].get("nb_frames") != str(frames):
        raise ValueError("unexpected frame count; check source timestamps")
    for key, tolerance in (("video", 0.001), ("audio", 0.024)):
        if key in tracks and abs(float(tracks[key].get("duration", 0)) - frames / fps) > tolerance:
            raise ValueError(f"unexpected {key} duration; check source timestamps")


def export(cuts, subtitles, mp4, srt, fps, size, local_input):
    width, height = frame_size(size)
    if mp4.suffix.lower() != ".mp4":
        raise ValueError("choose a new .mp4 file")
    if srt and mp4.resolve() == srt.resolve():
        raise ValueError("choose separate .mp4 and .srt files")
    for target in (mp4, srt):
        if target and (target.exists() or target.is_symlink() or not target.parent.is_dir()):
            raise ValueError(f"choose a new file in an existing directory: {target}")
    with tempfile.TemporaryDirectory(dir=mp4.parent.resolve()) as folder:
        movie = Path(folder) / "edit.mp4"
        captions = None
        if subtitles:
            captions = Path(folder) / "captions.srt"
            captions.write_text(subtitles, encoding="utf-8", newline="\n")
        cmd, sound = command(cuts, fps, width, height, local_input, captions, movie)
        tool(cmd, 1800)
        verify(movie, sum(c.frames for c in cuts), fps, sound, captions)
        # Only open the requested outputs after a successful encode and probe.
        created = []
        try:
            for src, dst in ((movie, mp4), (captions, srt)):
                if dst:
                    with src.open("rb") as source, dst.open("xb") as out:
                        created.append(dst)
                        shutil.copyfileobj(source, out)
        except OSError:
            for path in created:
                path.unlink(missing_ok=True)
            raise
