import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "lab-demo-edit"


def run_timeline(source, output=None, *options):
    target = ["--srt", str(output)] if output is not None else []
    return subprocess.run(
        [sys.executable, "scripts/timeline.py", str(source), *target, *options],
        cwd=SKILL, capture_output=True,
    )


class TimelineTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffprobe"), "needs FFprobe")
    def test_shipped_calibration_video_and_shot_list_recreate_the_published_captions(self):
        examples = SKILL.parents[1] / "docs" / "examples"
        for suffix in ("", ".en"):
            with self.subTest(language=suffix), tempfile.TemporaryDirectory() as folder:
                output = Path(folder) / "demo.srt"
                shots = examples / f"calibration-shots{suffix}.csv"
                run = run_timeline(shots, output, "--media-dir", str(examples))
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(output.read_text(encoding="utf-8").strip(),
                                 (examples / f"calibration{suffix}.srt").read_text(encoding="utf-8").strip())
                self.assertEqual(len(run.stdout.splitlines()), 3)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
    def test_calibration_video_subtitle_tracks_roundtrip_in_both_languages(self):
        examples = SKILL.parents[1] / "docs" / "examples"
        with tempfile.TemporaryDirectory() as folder:
            movie = Path(folder) / "subtitles.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", "calibration.mp4",
                            "-i", "calibration.srt", "-i", "calibration.en.srt",
                            "-map", "0:v", "-map", "1:s", "-map", "2:s", "-c:v", "copy",
                            "-c:s", "mov_text", str(movie)], cwd=examples, check=True, timeout=30)
            for index, suffix in enumerate(("", ".en")):
                run = subprocess.run(["ffmpeg", "-v", "error", "-i", str(movie), "-map",
                                      f"0:s:{index}", "-f", "srt", "-"], capture_output=True,
                                     encoding="utf-8", check=True, timeout=30)
                self.assertEqual(run.stdout.strip(),
                                 (examples / f"calibration{suffix}.srt").read_text(encoding="utf-8").strip())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg and FFprobe")
    def test_longer_audio_cannot_extend_the_video_cut(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=160x90:r=25:d=1",
                            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=2", "-c:v", "libx264",
                            "-c:a", "aac", "short.mp4"], cwd=folder, check=True, timeout=30)
            source.write_text("source,in,out,caption\nshort.mp4,0,1.500,reading\n", encoding="utf-8")
            run = run_timeline(source, output, "--media-dir", folder)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"exceeds video duration", run.stderr)
            self.assertFalse(output.exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg and FFprobe")
    def test_matroska_video_tag_excludes_start_offset_and_longer_audio(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            subprocess.run(["ffmpeg", "-v", "error", "-itsoffset", "0.24", "-f", "lavfi",
                            "-i", "color=s=160x90:r=25:d=1", "-f", "lavfi",
                            "-i", "anullsrc=r=48000:cl=mono:d=2", "-c:v", "libx264",
                            "-c:a", "pcm_s16le", "reading.mkv"], cwd=folder, check=True, timeout=30)
            for end, valid in [("1.001", False), ("1.000", True)]:
                source.write_text(f"source,in,out,caption\nreading.mkv,0,{end},读数\n", encoding="utf-8")
                run = run_timeline(source, output, "--media-dir", folder)
                self.assertEqual(run.returncode == 0, valid, run.stderr)
                self.assertEqual(output.exists(), valid)
                if valid:
                    self.assertIn("00:00:01,000", output.read_text(encoding="utf-8-sig"))
                else:
                    self.assertIn(b"exceeds video duration", run.stderr)

    def test_uncaptioned_shots_preview_but_do_not_export_empty_srt(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text("source,in,out,caption\nscope.mp4,1,2.25, \n", encoding="utf-8")
            run = run_timeline(source, output)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"no captions", run.stderr)
            self.assertFalse(output.exists())
            preview = run_timeline(source)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertIn(b"00:00:01,250", preview.stdout)

    def test_rejects_text_that_splits_a_single_source_into_two_shots(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text('source,in,out,caption\n"A.mp4\nB.mp4",0,2,readout\n', encoding="utf-8")
            run = run_timeline(source, output)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(output.exists())

    @unittest.skipUnless(shutil.which("ffprobe"), "needs FFprobe")
    def test_video_end_is_inclusive_for_an_out_point_but_one_ms_beyond_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            media = Path(folder) / "实验 clips"
            media.mkdir()
            examples = SKILL.parents[1] / "docs" / "examples"
            clip = media / "标定 sample.mp4"
            shutil.copyfile(examples / "calibration.mp4", clip)
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            for end in ("7.501", "7.500"):
                source.write_text(f"source,in,out,caption\n{clip.name},0,1,setup\n"
                                  f"{clip.name},2.5,{end},reading\n", encoding="utf-8-sig")
                run = run_timeline(source, output, "--media-dir", str(media))
                if end == "7.501":
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn(b"CSV line 3", run.stderr)
                    self.assertIn(b"7.500", run.stderr)
                    self.assertFalse(output.exists())
                else:
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertIn("00:00:06,000", output.read_text(encoding="utf-8"))
                    before = output.read_bytes()
                    self.assertNotEqual(run_timeline(source, output).returncode, 0)
                    self.assertEqual(output.read_bytes(), before)

    def test_media_checks_reject_missing_and_outside_sources_before_probing(self):
        with tempfile.TemporaryDirectory() as folder:
            media = Path(folder) / "clips"
            media.mkdir()
            (Path(folder) / "outside.mp4").touch()
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            for clip in ("../outside.mp4", r"..\outside.mp4", "missing.mp4", "https://example.org/file"):
                with self.subTest(clip=clip):
                    source.write_text(f"source,in,out,caption\n{clip},0,2,readout\n", encoding="utf-8")
                    run = run_timeline(source, output, "--media-dir", str(media))
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn(b"CSV line 2", run.stderr)
                    self.assertNotIn(b"Traceback", run.stderr)
                    self.assertFalse(output.exists())

    def test_redirected_timeline_keeps_non_ascii_filenames(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text("source,in,out,caption\n采样①.mp4,0,1.2,读数稳定\n",
                              encoding="utf-8-sig")
            run = subprocess.run(
                [sys.executable, "scripts/timeline.py", str(source), "--srt", str(output)],
                cwd=SKILL, env={**os.environ, "PYTHONIOENCODING": "cp1252"}, capture_output=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("采样①.mp4", run.stdout.decode("utf-8"))
            self.assertIn("读数稳定", output.read_text(encoding="utf-8"))

    def test_documented_examples_keep_the_silent_shot(self):
        for guide in ("SKILL.md", "references/guide.en.md"):
            with self.subTest(guide=guide), tempfile.TemporaryDirectory() as folder:
                project = Path(folder) / "实验 demo"
                project.mkdir()
                dest = Path(folder) / "skills"
                installed = dest / SKILL.name
                installer = [sys.executable, str(SKILL.parents[1] / "install.py"),
                             "--dest", str(dest), "--skill", SKILL.name]
                subprocess.run([*installer, "install"], check=True, capture_output=True)
                command = re.search(
                    r"`python (scripts/timeline\.py [^`]+)`",
                    (installed / guide).read_text(encoding="utf-8"),
                )
                self.assertIsNotNone(command)
                args = [arg.replace("<project-dir>", str(project))
                        for arg in shlex.split(command.group(1))]
                output = project / "demo.srt"
                run = subprocess.run([sys.executable, *args], cwd=installed, capture_output=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                status = subprocess.run([*installer, "status"], capture_output=True, check=True)
                self.assertIn(b"lab-demo-edit: current", status.stdout)
                self.assertEqual(len(run.stdout.splitlines()), 3)
                cues = output.read_text(encoding="utf-8").strip().split("\n\n")
                self.assertEqual([cue.splitlines()[:2] for cue in cues], [
                    ["1", "00:00:00,000 --> 00:00:02,500"],
                    ["2", "00:00:03,750 --> 00:00:07,500"],
                ])

    def test_unclosed_caption_rejects_the_entire_shot_list(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text(
                'source,in,out,caption\nfirst.mp4,0,1,"open caption\n'
                'second.mp4,0,2,closing shot\n', encoding="utf-8",
            )
            run = run_timeline(source, output)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(output.exists())

    def test_valid_multiline_caption_and_quoted_comma(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text(
                'source,in,out,caption\nrecording.mp4,8,9.25,"Line one,\nline two"\n',
                encoding="utf-8",
            )
            run = run_timeline(source, output)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(output.read_text(encoding="utf-8"),
                             "1\n00:00:00,000 --> 00:00:01,250\nLine one,\nline two\n\n")


if __name__ == "__main__":
    unittest.main()
