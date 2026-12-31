# Edit a lab demo

[简体中文](../SKILL.md)

Confirm the target duration and orientation, which live audio to retain, and which instruments or screens need to stay readable. Record the filename, duration, and usable in and out points for existing clips. Use the user's script or the audible recording for spoken lines.

1. Match the action, measurement conditions, and result from the same trial. Leave enough screen time to read the instrument. Before cropping to a different orientation, mark rulers, plot legends, and indicators that need to remain visible.
2. Create a UTF-8 CSV in playback order using [the sample shot list](../assets/shots.en.csv). Each row represents one straight cut at normal speed. The `in` and `out` columns are times in the source clip, in seconds with up to three decimal places. Leave `caption` blank for silent sections. Split a clip into multiple rows if each spoken line needs its own cue.
3. Replace `<project-dir>` with the absolute path to an existing project folder outside the skill. From the skill directory, run `python scripts/timeline.py assets/shots.en.csv --srt "<project-dir>/demo.srt"`. Saving the SRT in your project keeps the installed skill ready for updates. Use a new output name for each run. Cut clips against the printed edit times, then import the UTF-8 SRT at time zero in CapCut or another editor. For overlaps, speed changes, or detached audio, resync against the editor's final timeline.
4. If the user requests a rendered video, export to a new file with the available editor or FFmpeg. Check readings, live audio, subtitles, and duration on the export. FFprobe can report basic stream and duration information.

```sh
ffprobe -v error -show_entries format=duration:stream=codec_name,codec_type,width,height -of json demo.mp4
```

The sample creates captions without media files. With real footage, use the actual filenames and keep each out point within its source clip.

## Check cuts against local footage

Run this command from the skill folder with your own paths. Omit `--srt` to preview the timeline. If every caption is blank, the script explains how to preview and leaves the output path unused.

```sh
python scripts/timeline.py "/project/shots.csv" --media-dir "/project/clips" --srt "/project/cut.srt"
```

With `--media-dir`, each `source` must be a relative path inside that directory. FFprobe checks the duration of the first video track. Fix missing files, unknown video durations and out-of-range cuts before exporting. A longer audio track does not extend the picture. Check frame boundaries in your editor.

When FFmpeg stores a Matroska or WebM video end time in the track’s `DURATION` tag, the checker subtracts the video start offset if a direct duration is unavailable. Measure cuts from the start of the picture. A 1.000 s video allows an out point of 1.000 s and rejects 1.001 s even with a two-second audio track.
