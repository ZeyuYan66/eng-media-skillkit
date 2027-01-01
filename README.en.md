# Codex Skills for Engineering Students and Light Video Editing

[简体中文](README.md) · English · [94 installable skills](docs/SKILLS.md) · [GitHub repository](https://github.com/ZeyuYan66/eng-media-skillkit)

Turn a dimension sheet into a STEP model, lab readings into a calibration plot, or a shot list into an MP4 with selectable subtitles. Install all **94 skills** offline with one command or pick the ones you need. Modeling, slicing and video export require separate software.

**New to the kit?** Start with the 28 engineering and editing skills. The full collection also covers research writing, programming, design and project verification. [Latest release](https://github.com/ZeyuYan66/eng-media-skillkit/releases/latest) · [Release notes](docs/MAINTAINING.en.md)

## Download and install

1. Choose **[Compact tar.xz](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/eng-media-skillkit-v1.5.0.tar.xz)** (about 1.4 MB) or **[Windows-friendly ZIP](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/eng-media-skillkit-v1.5.0.zip)** (about 3 MB). Each contains all 94 skills. Extract one archive and open a terminal in the `eng-media-skillkit` folder next to `install.py`.
2. With Python 3.10 or newer, choose one installation command below. You can also use `py` on Windows or `python3` on macOS and Linux.
3. In a new Codex chat, type `$engineering-media-studio` or `$lab-demo-edit`. Restart Codex if the skills menu has yet to refresh.

| Install | Command |
| --- | --- |
| Engineering and video essentials, 28 skills | `python install.py install --profile engineering --profile video` |
| Engineering, 21 skills for CAD, electronics, sampling and plotting | `python install.py install --profile engineering` |
| Light editing, 7 skills for subtitles, cuts and GIFs | `python install.py install --profile video` |
| pstack, 11 methods for requirements and verification | `python install.py install --profile pstack` |
| All 94 skills | `python install.py` |

Append `--dry-run` to preview changes and conflicts before installing, updating or uninstalling. The preview leaves the destination untouched. List the editing profile with `python install.py list --profile video` or substitute `engineering` or `pstack` for the other groups.

If your archive tool supports XZ, extract the compact file with `tar -xf eng-media-skillkit-v1.5.0.tar.xz`. The standard ZIP works with a regular ZIP extractor. [Checksums](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/SHA256SUMS.txt) · [Past downloads](https://github.com/ZeyuYan66/eng-media-skillkit/tree/main/downloads)

The default destination is `~/.agents/skills`. If you set `CODEX_HOME`, the installer uses its `skills` directory. Pass `--dest "~/.codex/skills"` if your Codex installation uses that location. To install into a single project, run the installer using its absolute path from the project root with `--dest .agents/skills`.

### Find, select and update skills

Choose a name in the [bilingual index](docs/SKILLS.md) to read its guide. Search works offline by name, category or task in Chinese and English. Searching leaves the installation untouched.

| Task | Run in the extracted folder |
| --- | --- |
| Find captioning or modeling tools | `python install.py list --search captions` or `python install.py list --search CAD` |
| List all available names | `python install.py list` |
| Install just plotting and lab video editing | `python install.py install --skill academic-plotting --skill lab-demo-edit` |
| Check the installation path and status | `python install.py status` |
| Update previously installed skills | `python install.py update` |
| Remove just the lab editing skill | `python install.py uninstall --skill lab-demo-edit` |

**Upgrading from v1.4.0 or earlier?** Extract into a fresh folder. Preview with `python install.py update --dry-run` and run `python install.py update` to update existing managed copies. Add `python install.py install --skill calibration-fit` to install the new calibration tool. Reuse your original `--dest` on all three commands if you set one.

The installer preserves local edits and unrelated skills with the same name. Repeat `--profile` to combine profiles. The option works with `list`, `status`, `update` and `uninstall` as well. Choose either `--profile` or `--skill` per command. Profile removal matches the current list of names, including any installed individually through this kit. Running `python install.py uninstall` removes all unmodified skills installed by the kit.

## Try a workflow

| Task | Prompt to try in Codex | Skills and tools |
| --- | --- | --- |
| CAD and 3D printing | “Use `$engineering-media-studio` to model an enclosure from this dimension sheet, export STEP and STL, and check the mounting holes.” | `cadquery-llm`, `cad`, `engineering-drawing`, `print3d`. Use CadQuery or build123d for modeling and a slicer profile for your printer. |
| PCB, firmware, and robotics | “Use this I/O table to check the sensor wiring, sampling rate, and serial output.” | `embedded-systems`, `pcb`, `easyeda-format-skill`, `ros2`, `tf2-transforms`. Board verification needs the relevant software and hardware. |
| Editable lab diagrams | “Use `$drawio-skill` to diagram the sensor setup, sampling, and data checks as an editable draw.io file.” | `drawio-skill` includes an [editable example](skills/drawio-skill/assets/lab-workflow.drawio) and an offline Python validator. |
| Experiments and measurement | “Randomize a six-run test of three layer heights and two print speeds. Distinguish separate specimens from repeated readings of one specimen.” | `experimental-design`, `statistical-power`, `uncertainty-and-units`, `pandas-pro`, `statistical-analysis`. [Experiment and unit conversion examples](docs/DATA-EXAMPLES.md) |
| Sensor calibration | “Use `$calibration-fit` to fit voltage against load, plot residuals, and flag predictions outside the test range.” | `calibration-fit` runs offline with the Python standard library. |
| Lab figures and presentations | “Use `$academic-plotting` to turn this CSV into a report figure with units, sample counts, and a script I can rerun.” | `academic-plotting`, `literature-review`, `scientific-critical-thinking`, `presenting-conference-talks`. |
| Short demo videos | “Use `$lab-demo-edit` to pick the shots from setup through the final reading and export an MP4 plus an SRT I can import into CapCut.” | `lab-demo-edit`, `ffmpeg`, `video-edit`, `capcut-edit`. Export with FFmpeg or a video editor. Draft editing requires a compatible editor version and the CapCut CLI. |
| Project verification | “Use `$create-verification-skill` to test a 1.000 s cut, then reject 1.001 s without writing a subtitle file.” | `poteto-help`, `create-verification-skill`, `maintain-verification-skill`. [Practice guide](docs/PSTACK.md) |

### Try a sensor log, a PCB file and a video

Run these independent examples from the extracted folder. The sensor log uses Python alone. The PCB example needs Node.js and the video check needs FFprobe.

```sh
python skills/sensor-log-check/scripts/check_log.py skills/sensor-log-check/assets/sensor.csv --expected-hz 100 --value-column load_N
node skills/easyeda-format-skill/validate-source.js skills/easyeda-format-skill/examples/divider.txt --json
python skills/lab-demo-edit/scripts/timeline.py docs/examples/calibration-shots.en.csv --media-dir docs/examples --srt calibration-demo.srt
```

- The [simulated log](skills/sensor-log-check/assets/sensor.csv) has a median period of 10 ms. Look for a repeated timestamp, a clock reversal, a 30 ms interval between lines 5 and 6, and one blank reading. Consult the acquisition notes before attributing the gap to data loss.
- The [voltage divider example](skills/easyeda-format-skill/examples/divider.txt) should return `ok: true`. This checks document structure. Verify connectivity and clearances separately.
- The [English shot list](docs/examples/calibration-shots.en.csv) references the bundled video. Omit `--srt calibration-demo.srt` for a preview. An out point beyond the video track duration will identify the offending row. Use a fresh file name when exporting. [English SRT](docs/examples/calibration.en.srt) · [Chinese shot list](docs/examples/calibration-shots.csv)

### From calibration data to a 7.5-second demo

Generate a new, editable calibration plot with Python. To render the three shots from the bundled MP4, install FFprobe and FFmpeg with libx264. Use new filenames for each run.

```sh
python skills/calibration-fit/scripts/fit.py docs/examples/calibration.csv --x load_N --y voltage_mV --at 10 --at 22 --svg calibration-fit.svg
python skills/lab-demo-edit/scripts/timeline.py docs/examples/calibration-shots.en.csv --media-dir docs/examples --mp4 experiment.mp4 --srt experiment.srt
```

At 10 N the fitted response is 5.101 mV. The 22 N result is an extrapolation. Check rows 3, 8 and 10 for the largest absolute residuals. The MP4 has 180 frames at 24 fps. Turn the subtitle track off to see the original picture.

**Sensor calibration example.** Eleven simulated readings between 0 and 20 N give a fitted slope of 0.500 mV/N. The silent sample has separate Chinese and English subtitle tracks. Switch languages or turn captions off in your player. Both tracks leave a gap from 2.50 to 3.75 seconds so viewers can follow the readings.

[CSV data](docs/examples/calibration.csv) · [Plot](docs/examples/calibration.png) · [7.5-second bilingual sample](docs/examples/calibration.mp4) · [English SRT](docs/examples/calibration.en.srt) · [Chinese SRT](docs/examples/calibration.srt)

**Geometry and animation examples.** Inspect a 30 × 20 × 15 mm sleeve with two open ends, then check the timing of a 2.4-second simulated load gauge. The sleeve should import as one solid with 2 mm walls. [Modeling recipe](skills/cadquery-llm/patterns/common-patterns.md#rectangular-sleeve-for-step-export) · [STEP](docs/examples/sleeve.step) · [STL](docs/examples/sleeve.stl) · [Gauge GIF](docs/examples/load-cell.gif)

For a separate English subtitle example, run this command from the extracted folder. The three sample shots total 7.5 seconds, with a 1.25-second gap between the two subtitles.

```sh
python skills/lab-demo-edit/scripts/timeline.py skills/lab-demo-edit/assets/shots.en.csv --srt demo.srt
```

## Catalog, licenses, and maintenance

The January 1, 2027 inventory includes 130 personal entries, seven system entries, 130 plugin skills listed in the session, 54 other cached entries and 23 reference collections. The 11 pstack methods came from a separate agent skills folder. The download contains **94 installable skills**. Host integrations and external applications are separate. The noncommercial `lead-cinematic-visualization` guide is listed for reference only. The 18 Adobe entries in the catalog require the Adobe service in the host app.

- Check the original installation and host-provided plugins. [Environment inventory](docs/CATALOG.en.md)
- Find pinned upstream revisions and requirements for tools such as MATLAB and Simulink. [Source index](docs/SOURCES.en.md)
- Check licenses, origins, and runtime requirements for the bundled skills. [Third-party skills](THIRD_PARTY.en.md)
- Verify a download, update a skill, or rebuild both archives. [Maintenance and releases](docs/MAINTAINING.en.md) · [SHA-256 checksums](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/SHA256SUMS.txt)

The original scripts, workflows, and package documentation use the MIT license. Third-party skills include their own licenses. Selected workflows include bilingual adaptations. [Original license](LICENSE)
