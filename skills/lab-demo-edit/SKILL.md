---
name: lab-demo-edit
description: 用实验记录、样机演示或课程答辩镜头表做硬切，导出带可选字幕的 MP4 和剪映可用的 SRT。Cut local clips from a shot list and export MP4 and SRT.
---

# 实验演示剪辑

[English workflow](references/guide.en.md)

先确认目标时长、横竖屏、要留的现场声音和必须可读的仪表或屏幕。对已有素材记录文件名、时长及可用的入点和出点。口播内容以用户给出的台词或实际听到的原声为准。只要镜头表时可用文字素材完成。

1. 把同一次实验的操作、测量条件和结果对应起来。保留足够观察读数的时间。横竖屏裁切前，逐镜标出不能裁掉的标尺、曲线图例或指示灯。
2. 按实际播放顺序制作 UTF-8 CSV 镜头表，列名和填写示例见 [shots.csv](assets/shots.csv)。`in`、`out` 是**源文件秒数**，最多三位小数，每行代表一个正常速度、硬切的镜头。`caption` 可留空，空行字幕对应的镜头仍占时间。字幕属于整个镜头，需要逐句对齐时拆成多行。
3. 把 `<project-dir>` 换成技能目录之外已存在的项目文件夹绝对路径，在此技能目录运行 `python scripts/timeline.py assets/shots.csv --srt "<project-dir>/demo.srt"`。字幕保存在项目里，便于后续更新技能。处理自己的镜头时，将 `assets/shots.csv` 换成实际镜头表路径，并指定新的输出文件名。按命令列出的剪后入点和出点剪切，在时间线零点导入 UTF-8 字幕。变速、交叠转场和分离音轨的项目应按编辑器的最终时间线重新对齐。
4. 若用户要成片，使用实际可用的编辑器或 FFmpeg 导出到新文件。逐段检查读数、同期声和字幕。在有 FFprobe 的环境中可用以下命令读回时长、画面尺寸和音视频流，然后抽看第一帧、关键读数和最后一个镜头。

```sh
ffprobe -v error -show_entries format=duration:stream=codec_name,codec_type,width,height -of json demo.mp4
```

示例镜头表使用虚构文件名和文案，可以直接试算字幕。剪成实际视频时替换为真实素材，核对每段出点在相应文件长度内。

## 用实际素材核对镜头

在技能目录运行以下命令，把路径换成自己的镜头表和素材目录。仅预览时间线时省略 `--srt`。整张表都没填字幕时省略 `--srt`，仍可导出视频。

```sh
python scripts/timeline.py "/project/shots.csv" --media-dir "/project/clips" --srt "/project/cut.srt"
```

使用 `--media-dir` 时，`source` 填素材目录内的相对路径。脚本用本机 FFprobe 读取第一条视频轨道的时长。若素材缺失、无法确认视频时长或出点越界，先修正报错行再导出。较长的音轨不能延长画面。这一步只核对时间范围，逐帧剪切还需在编辑器中检查。

对于 FFmpeg 写出的 MKV 或 WebM，如果视频流缺少直接时长，脚本会从该轨道的 `DURATION` 标签减去画面起始偏移。剪辑点相对画面起点计时。缺少可信的轨道时间信息时先核对素材，不用整段音频时长代替。

## 剪成 MP4

本机需要 FFprobe 和支持 libx264 的 FFmpeg。准备好本地素材，在已有项目文件夹选择新文件名。这个命令只读取镜头表和本地素材，不改剪映草稿。

```sh
python scripts/timeline.py "/project/shots.csv" --media-dir "/project/clips" --mp4 "/project/edit.mp4" --srt "/project/edit.srt"
```

默认 1280×720、24 帧/秒，等比缩放，空白处补黑。竖屏可加 `--size 1080x1920 --fps 30`。输出帧率可选 24、25、30、50、60。尺寸需为偶数，每边 16 至 3840 像素，总像素不超过 3840×2160。

剪辑点按累计时长对齐到最近输出帧，字幕跟随切点，精确到毫秒。只导出 SRT 时保留原表毫秒时间。字幕非空时内嵌为可开关的字幕轨，`--srt` 另存可编辑文本。自动保留各片段的第一条音轨，缺音处补静音，全程无声时省略音轨。完成后回读帧数和音画时长。逐镜检查画面与同期声，尤其注意快速变化的读数。
