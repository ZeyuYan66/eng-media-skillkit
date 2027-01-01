"""Build the bilingual index from the offline bundle, independent of the host inventory."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = {
    "engineering-media-studio": (
        "串联课程设计、建模、实验记录和答辩演示，核对交付文件。",
        "Plan an engineering project from CAD and lab data through the final presentation.",
    ),
    "lab-demo-edit": (
        "按实验镜头表剪出 MP4，核对音画时长，导出剪映可用的 SRT 字幕。",
        "Cut an MP4 from a shot list, check audio and video timing and export SRT subtitles for CapCut.",
    ),
    "calibration-fit": (
        "用实验 CSV 做线性标定，绘制拟合线和残差图，标记超出量程的预测。",
        "Fit a calibration line to sensor readings, plot residuals and flag predictions outside the measured range.",
    ),
    "sensor-log-check": (
        "检查传感器和串口 CSV、TSV 的采样率、纳秒时间戳、间隔和缺失读数。",
        "Check sensor CSV and TSV logs for sampling rates, nanosecond timestamps, gaps and missing readings.",
    ),
}

GROUPS = {
    "课程设计与演示 · Project workflows":
        "engineering-media-studio lab-demo-edit drawio-skill",
    "机械建模与 3D 打印 · CAD and 3D printing":
        "cad cadquery-llm engineering-drawing fea print3d render",
    "电子与机器人 · Electronics and robotics":
        "easyeda-format-skill embedded-systems pcb robot-perception robot-simulation ros2 tf2-transforms",
    "实验与数据分析 · Experiments and data analysis":
        "sensor-log-check calibration-fit experimental-design statistical-power uncertainty-and-units "
        "pandas-pro statistical-analysis sql-pro",
    "视频剪辑与动效 · Video editing and motion":
        "capcut-edit ffmpeg video-edit slack-gif-creator openmotion-bilingual-captions "
        "openmotion-caption-styling openmotion-storyboard-to-motion gsap-core gsap-performance",
    "科研、报告与笔记 · Research, reports and notes":
        "academic-plotting literature-review scientific-critical-thinking scientific-writing "
        "presenting-conference-talks baoyu-format-markdown humanizer research json-canvas obsidian-bases obsidian-markdown",
    "编程与测试 · Programming and testing":
        "cpp-pro python-pro code-review codebase-design diagnosing-bugs domain-modeling "
        "improve-codebase-architecture prototype software-engineering-guides spec-miner tdd webapp-testing web-performance",
    "学习和团队协作 · Study and teamwork":
        "grill-me grill-with-docs grilling handoff scaffold-exercises setup-matt-pocock-skills "
        "teach to-questionnaire triage wait-what writing-for-agents",
    "需求、验收与复盘 · pstack workflows":
        "in-your-own-words reframe sharpen bro correct no-prose create-verification-skill "
        "maintain-verification-skill poteto-mode poteto-help setup-pstack",
    "网页与视觉设计 · Web and visual design":
        "brandkit design-taste-frontend-v1 design-taste-frontend-v2-experimental emil-design-eng "
        "figma-designer frontend-design gpt-taste high-end-visual-design image-to-code "
        "imagegen-frontend-mobile imagegen-frontend-web industrial-brutalist-ui landing-page-design "
        "minimalist-ui stitch-design-taste",
}


def read_catalog(name):
    return json.loads((ROOT / "catalog" / f"{name}.json").read_text(encoding="utf-8"))


def entries():
    translations = read_catalog("english")
    summaries = dict(ORIGINAL)
    for source in ("bundled", "additional"):
        for row in read_catalog(source)["skills"]:
            name = row["name"]
            english = translations[source][name]
            summaries[name] = (row["description_zh"], english[0] if source == "bundled" else english)

    index = {}
    for group, names in GROUPS.items():
        for name in names.split():
            if name in index or name not in summaries:
                raise ValueError(f"Duplicate or unknown skill in index: {name}")
            index[name] = (group, *summaries[name])
    missing = summaries.keys() - index.keys()
    if missing:
        raise ValueError(f"Ungrouped skills: {sorted(missing)}")
    return index


def render():
    index = entries()
    files = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
    if files != index.keys():
        raise ValueError(f"Index and on-disk skills differ: {sorted(files ^ index.keys())}")
    # The installer is also usable by itself. Import its profile definitions only
    # while rendering this page, never when searching the index from install.py.
    spec = importlib.util.spec_from_file_location("installer", ROOT / "install.py")
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    profiles = {}
    for profile, members in installer.PROFILES.items():
        for member in members:
            if member not in index or member in profiles:
                raise ValueError(f"Unknown or duplicate profile member: {member}")
            profiles[member] = profile
    lines = [
        f"# {len(index)} 个可安装技能 · {len(index)} installable skills",
        "",
        "[中文安装说明](../README.md) · [English setup](../README.en.md)",
        "",
        "按 Ctrl+F 或 ⌘F 查用途，点技能名查看说明。选装列的 engineering 表示工科，video 表示剪辑，pstack 表示需求与验收。"
        "标为「—」的技能可单独安装或随全包安装。"
        "部分任务还需安装对应软件，参见[工具依赖](../THIRD_PARTY.md)。",
        "",
        "Use Ctrl+F or ⌘F to find a task. The pstack profile covers requirements and verification. Entries marked “—” "
        "are available individually or with the full kit. Some workflows need "
        "[additional software](../THIRD_PARTY.en.md).",
        "",
        "```sh",
        "python install.py list --search 字幕",
        "python install.py list --search CAD",
        "python install.py list --profile engineering",
        "python install.py list --profile video",
        "python install.py list --profile pstack",
        "python install.py install --profile engineering --profile video --dry-run",
        "python install.py install --skill academic-plotting --skill lab-demo-edit",
        "```",
        "",
    ]
    for group, names in GROUPS.items():
        lines.extend([f"## {group}", "", "| Skill | 用途 | Purpose | 选装 · Profile |", "| --- | --- | --- | --- |"])
        for name in names.split():
            _, zh, en = index[name]
            lines.append(f"| [{name}](../skills/{name}/SKILL.md) | {zh} | {en} | {profiles.get(name, '—')} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = ROOT / "docs" / "SKILLS.md"
    content = render()
    if args.check:
        if not doc.is_file() or doc.read_text(encoding="utf-8") != content:
            parser.exit(1, "Run python tools/skill_index.py to refresh docs/SKILLS.md\n")
    else:
        doc.write_text(content, encoding="utf-8", newline="\n")
