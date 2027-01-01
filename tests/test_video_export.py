"""Exercise the complete editor CLI with generated clips and the bundled experiment."""
from array import array
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/lab-demo-edit/scripts/timeline.py"
EXAMPLE = ROOT / "docs/examples"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg and FFprobe")
class ExportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="clips ")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.mp4 = self.root / "结果 1.mp4"
        self.srt = self.root / "现场 1.srt"

    def run_tool(self, tool, *args):
        result = subprocess.run([tool, "-v", "error", *args], cwd=self.root, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def shots(self, rows):
        path = self.root / "镜头.csv"
        path.write_text("source,in,out,caption\n" + rows, encoding="utf-8-sig")
        return path

    def export(self, source, *args, success=True):
        sub = subprocess.run([sys.executable, "-S", "-X", "utf8", SCRIPT, source,
                              "--mp4", self.mp4, *args], cwd=self.root, capture_output=True, timeout=90)
        self.assertNotIn(b"Traceback", sub.stderr)
        if not success:
            self.assertNotEqual(sub.returncode, 0)
            return sub.stderr.decode()
        self.assertEqual(sub.returncode, 0, sub.stderr)
        result = self.run_tool("ffprobe", "-show_streams", "-of", "json", self.mp4)
        return {s["codec_type"]: s for s in json.loads(result)["streams"]}

    def test_demo_uses_separate_language_tracks_and_a_clean_picture(self):
        video = EXAMPLE / "calibration.mp4"
        # The space below the axis and above the progress line is reserved for captions.
        # A second, burned-in caption would show through when the language is switched.
        pixels = self.run_tool("ffmpeg", "-i", video, "-vf",
                               "select='eq(n,15)+eq(n,69)+eq(n,149)',crop=1100:60:90:626,setpts=N/(24*TB)",
                               "-pix_fmt", "gray", "-f", "rawvideo", "-")
        self.assertEqual(len(pixels), 3 * 1100 * 60)
        self.assertLess(max(pixels), 90)
        tracks = json.loads(self.run_tool("ffprobe", "-show_streams", "-of", "json", video))["streams"]
        self.assertEqual([s["tags"]["language"] for s in tracks if s["codec_type"] == "subtitle"],
                         ["zho", "eng"])
        for i, suffix in enumerate(("", ".en")):
            text = self.run_tool("ffmpeg", "-i", video, "-map", f"0:s:{i}", "-f", "srt", "-")
            expected = (EXAMPLE / f"calibration{suffix}.srt").read_text(encoding="utf-8").strip()
            self.assertEqual(text.decode().replace("\r\n", "\n").strip(), expected)

    def test_calibration_full_length_and_selectable_captions(self):
        video = EXAMPLE / "calibration.mp4"
        before = video.read_bytes()
        tracks = self.export(EXAMPLE / "calibration-shots.csv", "--srt", self.srt, "--media-dir", EXAMPLE)
        self.assertEqual(before, video.read_bytes())
        self.assertEqual(set(tracks), {"video", "subtitle"})
        v = tracks["video"]
        self.assertEqual((v["codec_name"], v["width"], v["height"], v["nb_frames"]),
                         ("h264", 1280, 720, "180"))
        self.assertAlmostEqual(float(v["duration"]), 7.5)
        self.assertEqual(tracks["subtitle"]["codec_name"], "mov_text")
        embedded = self.run_tool("ffmpeg", "-i", self.mp4, "-map", "0:s:0", "-f", "srt", "-")
        expected = (EXAMPLE / "calibration.srt").read_text(encoding="utf-8").strip()
        self.assertEqual(self.srt.read_text(encoding="utf-8").strip(), expected)
        self.assertEqual(embedded.decode().replace("\r\n", "\n").strip(), expected)

    def test_mixed_aspect_rates_audio_and_silence(self):
        self.run_tool("ffmpeg", "-f", "lavfi", "-i", "color=red:size=180x320:r=25:d=1",
                      "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=1",
                      "-c:v", "libx264", "-c:a", "aac", "竖 屏.mp4")
        self.run_tool("ffmpeg", "-f", "lavfi", "-i", "color=blue:size=320x180:r=30:d=1",
                      "-c:v", "libx264", "blue.mp4")
        source = self.shots('blue.mp4,0,0.500,\n竖 屏.mp4,0.240,0.740,"red, signal"\nblue.mp4,0.500,1,\n')
        tracks = self.export(source, "--media-dir", self.root, "--fps", "30", "--size", "320x180")
        self.assertEqual(set(tracks), {"video", "audio", "subtitle"})
        self.assertEqual(tracks["video"]["nb_frames"], "45")
        a = tracks["audio"]
        self.assertEqual((a["codec_name"], a["channels"], a["sample_rate"]), ("aac", 2, "48000"))
        self.assertAlmostEqual(float(a["duration"]), 1.5, delta=0.024)
        raw = self.run_tool("ffmpeg", "-i", self.mp4, "-map", "0:a", "-ac", "1", "-f", "s16le", "-")
        samples = array("h", raw)
        for part in range(3):
            start = part * 24000 + 4800
            peak = max(map(abs, samples[start:start + 14400]))
            self.assertEqual(peak > 500, part == 1)
        for second, channel in (("0.2", 2), ("0.7", 0), ("1.2", 2)):
            rgb = self.run_tool("ffmpeg", "-ss", second, "-i", self.mp4, "-frames:v", "1",
                                "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
            pos = (90 * 320 + 160) * 3
            self.assertGreater(rgb[pos + channel], 200)
            if channel == 0:
                self.assertLess(max(rgb[:3]), 8)  # pillarbox the portrait clip

    def test_offset_video_uses_its_own_clock_and_short_audio_is_padded(self):
        # Picture starts at 0.24 s on the source clock. Audio starts at 0.49 s.
        self.run_tool("ffmpeg", "-itsoffset", "0.24", "-f", "lavfi", "-i", "color=yellow:s=96x64:r=25:d=1",
                      "-itsoffset", "0.49", "-f", "lavfi", "-i", "sine=sample_rate=48000:duration=0.35",
                      "-c:v", "libx264", "-c:a", "pcm_s16le", "offset.mkv")
        source = self.shots("offset.mkv,0,0.750,reading\noffset.mkv,0.750,1,\n")
        tracks = self.export(source, "--media-dir", self.root, "--fps", "24", "--size", "96x64")
        self.assertEqual(tracks["video"]["nb_frames"], "24")
        raw = self.run_tool("ffmpeg", "-i", self.mp4, "-map", "0:a", "-ac", "1", "-f", "s16le", "-")
        samples = array("h", raw)
        for ms, audible in ((100, False), (300, True), (500, True), (650, False), (850, False)):
            peak = max(map(abs, samples[ms * 48:(ms + 50) * 48]))
            self.assertEqual(peak > 500, audible, ms)

    def test_reordered_cuts_match_source_frames(self):
        self.run_tool("ffmpeg", "-f", "lavfi", "-i", "testsrc2=size=192x108:r=24:d=2.5",
                      "-c:v", "libx264", "-crf", "16", "motion.mp4")
        shots = self.shots("motion.mp4,1.5,2,\nmotion.mp4,0,0.5,\nmotion.mp4,0.75,1.25,\n")
        self.export(shots, "--media-dir", self.root, "--size", "192x108")

        def frames(path):
            raw = self.run_tool("ffmpeg", "-i", path, "-map", "0:v", "-f", "rawvideo", "-pix_fmt", "gray", "-")
            stride = 192 * 108
            return [raw[i:i + stride] for i in range(0, len(raw), stride)]

        original = frames("motion.mp4")
        expected = original[36:48] + original[:12] + original[18:30]
        edited = frames(self.mp4)
        self.assertEqual(len(edited), 36)
        self.assertEqual(len(expected), 36)
        for i, (a, b) in enumerate(zip(edited, expected)):
            # Allow H.264 re-encoding noise while catching changes in motion or order.
            self.assertLess(sum(abs(x - y) for x, y in zip(a, b)) / len(a), 3, i)

    def test_cumulative_rounding_without_blank_caption_track(self):
        source = self.shots("calibration.mp4,0,0.125,\n" * 10)
        tracks = self.export(source, "--media-dir", EXAMPLE, "--fps", "30", "--size", "160x90")
        self.assertEqual(set(tracks), {"video"})
        self.assertEqual(tracks["video"]["nb_frames"], "38")  # 37.5 rounded once, not 10 x 4
        self.assertAlmostEqual(float(tracks["video"]["duration"]), 38 / 30, places=5)

    def test_rejects_conflicts_and_bad_ranges_without_partial_outputs(self):
        source = self.shots("calibration.mp4,0,1,first\n")
        for options in ([], ["--media-dir", EXAMPLE, "--size", "321x181"],
                        ["--media-dir", EXAMPLE, "--fps", "0"]):
            self.export(source, "--srt", self.srt, *options, success=False)
            self.assertFalse(self.mp4.exists() or self.srt.exists())
        for end in ("0.001", "99"):
            source = self.shots(f"calibration.mp4,0,{end},first\n")
            self.export(source, "--media-dir", EXAMPLE, "--srt", self.srt, success=False)
            self.assertFalse(self.mp4.exists() or self.srt.exists())
        source = self.shots("calibration.mp4,0,1,first\n")
        self.srt.write_bytes(b"existing")
        self.export(source, "--media-dir", EXAMPLE, "--srt", self.srt, success=False)
        self.assertEqual(self.srt.read_bytes(), b"existing")
        self.assertFalse(self.mp4.exists())
        self.mp4.write_bytes(b"existing movie")
        self.export(source, "--media-dir", EXAMPLE, success=False)
        self.assertEqual(self.mp4.read_bytes(), b"existing movie")
