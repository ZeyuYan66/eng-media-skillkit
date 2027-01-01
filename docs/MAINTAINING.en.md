# Maintenance and releases

[简体中文](MAINTAINING.md) · English

## v1.5.0 · 2027-01-01

[tar.xz](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/eng-media-skillkit-v1.5.0.tar.xz) · [ZIP](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/eng-media-skillkit-v1.5.0.zip) · [SHA-256](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/SHA256SUMS.txt) · [94 skills](SKILLS.md)

- Fit a line to sensor readings with [calibration-fit](../skills/calibration-fit/references/guide.en.md). The SVG includes residuals and highlights ties. The JSON flags extrapolation.
- [sensor-log-check](../skills/sensor-log-check/references/guide.en.md) reads nanosecond clocks, bracketed units, TSV and semicolon exports. A conflicting `tick_ns --unit us` now stops with an error.
- [lab-demo-edit](../skills/lab-demo-edit/references/guide.en.md) renders H.264 MP4s with optional AAC and selectable subtitles. Rounding each cumulative cut time keeps video, sound and subtitles aligned. Local FFmpeg and FFprobe are required for rendering.
- Engineering now has 21 skills. The video profile has 7. The full collection has 94. The 18 new Adobe entries in the [catalog](CATALOG.en.md) require a separate service.

Upgrading an existing selection? Run `python install.py update`, then `python install.py install --skill calibration-fit` if you want the new skill. Reuse the original `--dest` if applicable. See the [worked examples](../README.en.md#from-calibration-data-to-a-75-second-demo).

## v1.4.0 · 2026-12-31

[tar.xz](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.4.0/eng-media-skillkit-v1.4.0.tar.xz) · [ZIP](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.4.0/eng-media-skillkit-v1.4.0.zip) · [SHA-256](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.4.0/SHA256SUMS.txt) · [93 skills](https://github.com/ZeyuYan66/eng-media-skillkit/blob/v1.4.0/docs/SKILLS.md) · [pstack](https://github.com/ZeyuYan66/eng-media-skillkit/blob/v1.4.0/docs/PSTACK.md)

- Install 11 bilingual pstack methods individually or as a profile. Humanizer is now at 5.0.2. The 22 existing entries with additional front matter use Codex metadata and retain explicit invocation controls where applicable.
- A 5 ms interval at a nominal 100 Hz is flagged as `short_interval`. Custom timestamp suffixes must agree with the requested unit.
- For FFmpeg Matroska and WebM clips, the shot checker can use the video track tag. It excludes the video start offset and any longer audio tail.
- Installer flags must be spelled out. Builds reject untracked inputs in Git, hidden configuration and links. ZIP and tar.xz contain the same 93 skills, examples, tests and licenses. Choose one.
- The license for `lead-cinematic-visualization` restricts redistribution. It appears only in the inventory. Private preferences, account data and local runtimes are excluded.

Older ZIP links on `main` have moved to the [archive index](https://github.com/ZeyuYan66/eng-media-skillkit/tree/main/downloads). To fetch only the latest source tree, use `git clone --depth 1 https://github.com/ZeyuYan66/eng-media-skillkit.git`.

## v1.3.0 · 2026-12-29

[Download v1.3.0 ZIP](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.3.0/eng-media-skillkit-v1.3.0.zip) · [82 installable skills](https://github.com/ZeyuYan66/eng-media-skillkit/blob/v1.3.0/docs/SKILLS.md) · [Installation and upgrades](../README.en.md)

- Choose 20 engineering skills, seven editing skills, or both. Preview installs, updates and removals with `--dry-run`. An uninstall leaves a missing destination untouched. Incomplete search indexes now prompt a fresh extraction.
- [sensor-log-check](../skills/sensor-log-check/references/guide.en.md) checks adjacent timestamps and selected channels in recording order. Use seconds, milliseconds or microseconds and optionally supply the nominal sampling rate.
- [lab-demo-edit](../skills/lab-demo-edit/references/guide.en.md) previews cuts and optionally checks them against local video tracks with FFprobe. Blank captions no longer create an empty SRT. Bilingual shot lists and subtitles accompany the 7.5-second example.
- The EasyEDA format skill now uses the Chinese upstream 1.5.0 release, including the full document validator. A divider example exercises both checks. The kit retains fixes for record separators, line endings and type mismatches.
- The inventory adds 17 personal entries and checks 89 domain modules. Packaged text now uses LF. Media and CAD files retain their exact bytes. A few older skills may show updates solely because of line endings.

## v1.2.0 · 2026-12-14

- The kit now lives in its own public repository, [eng-media-skillkit](https://github.com/ZeyuYan66/eng-media-skillkit). Previous downloads remain available through the archive index. [v1.2.0 ZIP](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.2.0/eng-media-skillkit-v1.2.0.zip)
- Browse the [81 installable skills](https://github.com/ZeyuYan66/eng-media-skillkit/blob/v1.2.0/docs/SKILLS.md) by task or run `python install.py list --search CAD` to search names, categories and bilingual descriptions offline.
- Ten additions cover experiment design, statistical power, diagnostics, uncertainty and units, pandas, SQL, requirement discovery, software engineering, web performance and Markdown formatting. The [engineering examples](DATA-EXAMPLES.md) cover optional dependencies and reproducible checks.
- Redirected installer output preserves Unicode paths. A mistyped skill name leaves the destination untouched. Empty updates suggest checking the path. Generated files and dependencies in the source no longer trigger updates. Local changes in installed skills remain protected.
- The Chinese and English editing examples each produce a 7.5-second timeline and save subtitles in the project. The installed skill stays `current`. If an older example left `demo.srt` inside an installed skill, move it to your project and check the status again.
- Tested the diagram checker with a two-page sensor calibration workflow. It detects blank IDs and infinite coordinates and preserves Chinese page names in redirected UTF-8 diagnostics.

## v1.1.3 · 2026-12-13

- Checked primitive dimensions, selectors, workplane origins and shell openings with CadQuery 2.8. Three modeling methods produce a 3 mm through-hole. The [sleeve STEP](examples/sleeve.step) imports as one solid with a volume of 2,760 mm³.
- The OrcaSlicer helper checks preset types and inheritance cycles and resolves every material before writing. Synthetic JSON fixtures exercise the file handling.
- Report checks now handle UTF-8 BOM files, Chinese reference titles, repeated URLs and common percentage symbols.
- CapCut scripts keep overlays within the clip and handle quotes in paths and titles. A 1.5-second test draft exercises overlay timing, animation validation and source preservation.
- Export previews and full-size GIFs from the same frames. Optimization preserves pauses and validation adds the individual frame delays. [Gauge GIF](examples/load-cell.gif) · [v1.1.3 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/f271109ece48a747e4970024a54eeabac63f2ef5/downloads/eng-media-skillkit-v1.1.3.zip)

## v1.1.2 · 2026-12-12

- Plotting templates now create output folders, accept `Path` objects, and export both PDF and 300 DPI PNG files. [Calibration plot](examples/calibration.png)
- The draw.io validator identifies the page containing an incomplete connector or missing graph root. Combining `--json` and `--score` returns one valid JSON report.
- The EasyEDA validator handles literal `||` in silkscreen text, record endings, and conflicting object types. The three traces of a 3.3 V divider exercise the record format. Check connectivity and clearances separately in your EDA software.
- Redirected timeline output preserves Chinese filenames on Windows. Updated FFmpeg recipes keep portrait dimensions even and preserve duration when combining clips with different frame rates and audio layouts. [Sample video](examples/calibration.mp4) · [v1.1.2 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/f271109ece48a747e4970024a54eeabac63f2ef5/downloads/eng-media-skillkit-v1.1.2.zip)

## v1.1.1 · 2026-12-03

- Running `update` refreshes only the skills you installed. The installer can recover if writing the transaction plan was interrupted.
- The subtitle tool reports an unclosed quote in a shot list. The Chinese example now opens the bundled sample.
- On macOS and Linux the installer makes the bundled shell scripts executable, including the CapCut fade-in and fade-out helpers, even when the ZIP extractor drops their executable permissions.
- Running the `scientific-writing` command-line tools keeps the skill's status at `current`. If an older version shows `modified` after running these tools, move its `scripts/__pycache__` outside the skill directory for safekeeping. Run `status` again to check for other edits.
- Download and checksum links work from the extracted guides. CI tests the published ZIP directly. [v1.1.1 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/f271109ece48a747e4970024a54eeabac63f2ef5/downloads/eng-media-skillkit-v1.1.1.zip)

## v1.1.0 · 2026-12-01

Refreshed the installation snapshot and pinned revisions for five personal entries and six domain modules. The pack now installs 71 skills, including `drawio-skill` with a bilingual guide, an editable lab workflow, and offline validation. The plugin catalog includes Figma Weave workflows. [v1.1.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/f271109ece48a747e4970024a54eeabac63f2ef5/downloads/eng-media-skillkit-v1.1.0.zip)

The installer now retries brief Windows rename failures. It reports an error if the destination is occupied or the failure persists, preserving existing content.

## v1.0.1 · 2026-11-24

Added English installation, catalog, source, licensing, and maintenance pages, plus English guides and a subtitle sample for the original workflows. Both languages use the same offline package. [v1.0.1 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/f271109ece48a747e4970024a54eeabac63f2ef5/downloads/eng-media-skillkit-v1.0.1.zip)

## v1.0.0 · 2026-11-24

Initial release. Inventoried 98 personal skill entries along with system skills, plugins, and reference collections. Added offline installation and a shot-list tool for generating SRT subtitles. [v1.0.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/f271109ece48a747e4970024a54eeabac63f2ef5/downloads/eng-media-skillkit-v1.0.0.zip)

## Update a skill

1. Find the currently pinned revision and license. Review changes to the entry point, scripts, and resources. Keep relative paths, license files, notices, and descriptions of local adaptations.
2. Update `catalog/bundled.json` or `catalog/additional.json` along with the English descriptions in `catalog/english.json`. If the installation snapshot has changed, update `catalog/inventory.json` and `catalog/sources.json` as well.
3. Regenerate the catalog and source pages, run the installer tests, and build the release ZIP. Run the relevant task example after making changes that affect an external application or runtime.
4. Refresh the task groups, both READMEs, archive index, version and skill count in the workflow. Review and stage all intended inputs before building from a Git checkout. Commit the checksum list, keeping the two binary archives in GitHub Releases. After the platform checks pass, attach both packages and `SHA256SUMS.txt` to the tagged commit. Tag checks download both assets and verify their contents.

```sh
python tools/render_catalog.py
python tools/render_sources.py
python tools/render_english.py
python tools/skill_index.py
python -m unittest discover -s tests -v
python tools/build_release.py 1.5.0 --output downloads --xz
python tools/verify_release.py downloads/eng-media-skillkit-v1.5.0.zip --also downloads/eng-media-skillkit-v1.5.0.tar.xz --skills 94
```

To verify a download, run `Get-FileHash eng-media-skillkit-v1.5.0.zip -Algorithm SHA256` on Windows or `shasum -a 256 eng-media-skillkit-v1.5.0.zip` on macOS or Linux. Compare the result with the published [SHA-256 checksums](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/SHA256SUMS.txt). For the compact download, substitute the `.tar.xz` filename.

## Resolve installation conflicts

- `unmanaged` means the destination already has a skill with the same name. Use `--skill` to select other entries or `--dest` to choose a separate location.
- `modified` means an installed skill has local edits. Back up the changes before merging the new version.
- `update available` means the pack contains a newer version. Run `update` with the same destination to upgrade managed, unmodified copies.
- If an operation was interrupted, rerun install, update, or uninstall with the same destination. If the error persists, keep the destination and transaction files for troubleshooting.

For install, update, and uninstall, exit code `0` indicates success, `1` indicates a conflict or error, and `2` indicates invalid arguments. When reporting an issue, include the pack, Codex, OS, and relevant runtime versions plus a copy of the error with account details and personal paths removed.
