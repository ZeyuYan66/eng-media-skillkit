# 工科生与轻量剪辑 · Codex 一站式技能包

简体中文 · [English](README.en.md) · [94 个可安装技能](docs/SKILLS.md) · [GitHub 独立仓库](https://github.com/ZeyuYan66/eng-media-skillkit)

从尺寸表生成 STEP 模型，把实验 CSV 画成标定曲线和残差图，或把镜头表剪成带可选字幕的 MP4。用一条命令离线安装全部 **94 个技能**，也可以按需选装。建模、切片和视频导出所需的软件需另装。

**第一次使用**可以从工科和剪辑常用的 28 个技能开始。完整包还有科研写作、编程、设计和项目验收工具。[最新发布](https://github.com/ZeyuYan66/eng-media-skillkit/releases/latest) · [本次更新](docs/MAINTAINING.md)

## 下载与安装

1. 任选一个完整包下载。**[省流量版 tar.xz](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/eng-media-skillkit-v1.5.0.tar.xz)** 约 1.4 MB，**[通用 ZIP](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/eng-media-skillkit-v1.5.0.zip)** 约 3 MB，均包含 94 个技能。解压后在含有 `install.py` 的 `eng-media-skillkit` 目录打开终端。
2. 使用 Python 3.10 或更新版本，选择下表中的一条安装命令。Windows 也可用 `py`，macOS 和 Linux 也可用 `python3`。
3. 在 Codex 新会话中输入 `$engineering-media-studio` 或 `$lab-demo-edit`。如果技能菜单还没刷新，重启 Codex。

| 安装范围 | 命令 |
| --- | --- |
| 工科与剪辑常用的 28 个 | `python install.py install --profile engineering --profile video` |
| 工科 21 个，涵盖建模、电子、采样与绘图 | `python install.py install --profile engineering` |
| 轻量剪辑 7 个，涵盖字幕、剪切与 GIF | `python install.py install --profile video` |
| 需求、验收与复盘 11 个方法 | `python install.py install --profile pstack` |
| 全部 94 个 | `python install.py` |

在命令末尾加 `--dry-run` 可预览安装、更新或卸载，核对变更和冲突，不写入安装目录。用 `python install.py list --profile video` 查看剪辑清单，换成 `engineering` 或 `pstack` 查看其他组。

有支持 XZ 的解压工具时，可运行 `tar -xf eng-media-skillkit-v1.5.0.tar.xz`。在 Windows 也可以直接下载 ZIP，右键选择“全部解压缩”。[校验清单](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/SHA256SUMS.txt) · [历史下载](https://github.com/ZeyuYan66/eng-media-skillkit/tree/main/downloads)

默认安装到用户目录下的 `.agents/skills`。如果设置了 `CODEX_HOME`，则使用该变量指向的目录下的 `skills`。已有安装位于 `~/.codex/skills` 时，可以通过 `--dest "~/.codex/skills"` 指定原目录。团队可以在项目根目录设置 `--dest .agents/skills` 并使用安装脚本的绝对路径。

### 查找、选装与更新

在[双语清单](docs/SKILLS.md)点技能名可以查看用法。解压后也能按技能名称、类别或用途离线搜索，搜索不会安装或删除技能。

| 想做什么 | 在解压目录运行 |
| --- | --- |
| 找到字幕或建模工具 | `python install.py list --search 字幕` 或 `python install.py list --search CAD` |
| 列出全部可安装名称 | `python install.py list` |
| 只安装实验绘图和剪辑 | `python install.py install --skill academic-plotting --skill lab-demo-edit` |
| 查看实际安装目录和状态 | `python install.py status` |
| 用新包更新已有技能 | `python install.py update` |
| 只卸载实验剪辑 | `python install.py uninstall --skill lab-demo-edit` |

**从 v1.4.0 或更早版本升级**时，把新包解压到新目录。先运行 `python install.py update --dry-run`，核对后运行 `python install.py update`。更新只处理本包已管理的技能。要补装本次新增的标定工具，再运行 `python install.py install --skill calibration-fit`。如果原来用过 `--dest`，三条命令都要指定原路径。

安装器保留其他来源的同名技能和本地改动。`--profile` 可以重复使用，也可用于 `list`、`status`、`update` 和 `uninstall`。一次选择 `--profile` 或 `--skill` 其中一种。卸载按当前清单中的名称匹配，包含以前单独安装的同名包内技能。直接运行 `python install.py uninstall` 会移除本包安装且未改动的全部技能。

## 从任务开始

| 任务 | 在 Codex 中可以这样说 | 常用技能和工具 |
| --- | --- | --- |
| 建模和 3D 打印 | 「用 `$engineering-media-studio` 按这份尺寸表建外壳，导出 STEP 和 STL，并核对孔位。」 | `cadquery-llm`、`cad`、`engineering-drawing`、`print3d`。建模需 CadQuery 或 build123d，切片需适合打印机的切片器和配置。 |
| PCB、固件和机器人 | 「按这份 I/O 表核对传感器接线、采样频率和串口输出。」 | `embedded-systems`、`pcb`、`easyeda-format-skill`、`ros2`、`tf2-transforms`。实际验板需要相应软件和硬件。 |
| 可编辑实验流程图 | 「用 `$drawio-skill` 画出传感器安装、采样和数据核对流程，交付可编辑的 draw.io 文件。」 | `drawio-skill`。附 [可编辑示例](skills/drawio-skill/assets/lab-workflow.drawio)，可用 Python 离线做结构校验。 |
| 实验设计和测量 | 「比较 3 档层高和 2 档打印速度，随机安排 6 组试验。分清独立样件与同一样件的重复读数。」 | `experimental-design`、`statistical-power`、`uncertainty-and-units`、`pandas-pro`、`statistical-analysis`。[试验和单位换算示例](docs/DATA-EXAMPLES.md) |
| 传感器标定 | 「用 `$calibration-fit` 拟合载荷和电压的关系，标出残差最大的行，检查哪些结果属于外推。」 | `calibration-fit` 只需 Python 标准库，可离线出图。 |
| 实验图表与答辩报告 | 「用 `$academic-plotting` 把实测 CSV 画成论文图，给出单位、样本数和复现脚本。」 | `academic-plotting`、`literature-review`、`scientific-critical-thinking`、`presenting-conference-talks`。 |
| 演示短视频 | 「用 `$lab-demo-edit` 选出从操作到稳定读数的镜头，导出 MP4 和剪映可导入的 SRT。」 | `lab-demo-edit`、`ffmpeg`、`video-edit`、`capcut-edit`。本地导出需 FFmpeg 或视频编辑器，编辑剪映草稿需兼容版本和另装的 CLI。 |
| 项目验收 | 「用 `$create-verification-skill` 验证一秒的素材能剪到 1.000 秒，剪到 1.001 秒时要报错且不生成字幕。」 | `poteto-help`、`create-verification-skill`、`maintain-verification-skill`。[实操示例](docs/PSTACK.md) |

### 检查传感器日志、PCB 文件和演示视频

从解压目录试跑以下三个独立示例。传感器检查只需 Python。PCB 示例需要 Node.js，带素材校验的剪辑命令还需要 FFprobe。

```sh
python skills/sensor-log-check/scripts/check_log.py skills/sensor-log-check/assets/sensor.csv --expected-hz 100 --value-column load_N
node skills/easyeda-format-skill/validate-source.js skills/easyeda-format-skill/examples/divider.txt --json
python skills/lab-demo-edit/scripts/timeline.py docs/examples/calibration-shots.csv --media-dir docs/examples --srt calibration-demo.srt
```

- [模拟采样记录](skills/sensor-log-check/assets/sensor.csv)的典型间隔为 10 ms。脚本会定位一次相邻时间戳重复、一次倒序、第 5 到 6 行之间的 30 ms 长间隔和一个空读数。长间隔的原因还需对照实验记录。
- [分压器示例](skills/easyeda-format-skill/examples/divider.txt)应返回 `ok: true`。此处检验整份源文档结构，电路连通性和间距需另行检查。
- [中文镜头表](docs/examples/calibration-shots.csv)引用包内视频，省略 `--srt calibration-demo.srt` 可只预览。出点超过视频轨道时长会报出行号。导出时请使用新文件名。[英文镜头表](docs/examples/calibration-shots.en.csv) · [英文字幕](docs/examples/calibration.en.srt)

### 从标定数据到 7.5 秒演示短片

第一条命令只用 Python 就能生成可编辑的标定图。第二条按镜头表剪出视频，需要 FFprobe 和支持 libx264 的 FFmpeg。每次运行请换用新文件名。

```sh
python skills/calibration-fit/scripts/fit.py docs/examples/calibration.csv --x load_N --y voltage_mV --at 10 --at 22 --lang zh --svg calibration-fit.svg
python skills/lab-demo-edit/scripts/timeline.py docs/examples/calibration-shots.csv --media-dir docs/examples --mp4 experiment.mp4 --srt experiment.srt
```

10 N 对应的估计电压约为 5.101 mV，22 N 会标明外推。最大绝对残差并列出现在第 3、8、10 行。MP4 为 24 帧/秒，共 180 帧，播放时可关闭字幕查看原画。

**传感器标定示例**用 11 组模拟数据展示从实验记录到答辩短片的过程。载荷从 0 增至 20 N，拟合斜率为 0.500 mV/N。无声样片含中文和英文两条独立字幕轨，播放时可切换或关闭。2.50–3.75 秒留空字幕，方便观察读数。

[数据 CSV](docs/examples/calibration.csv) · [标定图](docs/examples/calibration.png) · [7.5 秒双语样片](docs/examples/calibration.mp4) · [中文 SRT](docs/examples/calibration.srt) · [英文 SRT](docs/examples/calibration.en.srt)

**可复核的示例文件**包括 30 × 20 × 15 mm 的双端开口套筒和 2.4 秒的模拟载荷动图。用 CAD 软件打开套筒时，检查是否为一个实体、壁厚是否为 2 mm。[建模方法](skills/cadquery-llm/patterns/common-patterns.md#rectangular-sleeve-for-step-export) · [STEP](docs/examples/sleeve.step) · [STL](docs/examples/sleeve.stl) · [载荷表盘 GIF](docs/examples/load-cell.gif)

在解压目录运行以下命令，把三段镜头转换为字幕。示例时长 7.5 秒，其中保留 1.25 秒无字幕画面。

```sh
python skills/lab-demo-edit/scripts/timeline.py skills/lab-demo-edit/assets/shots.csv --srt demo.srt
```

## 清单、授权与维护

截至 2027-01-01，环境盘点包括 130 个个人入口、7 个系统入口、130 个会话中列出的插件技能、54 个其他插件缓存条目和 23 个参考集合。另一个技能目录中的 11 个 pstack 方法已适配打包。**下载包提供 94 个可安装技能。** 系统、插件和专业软件由相应宿主提供。`lead-cinematic-visualization` 受非商业学习与研究许可限制，只列用途。 目录中的 18 项 Adobe 功能需要宿主中的 Adobe 服务。

- 查看盘点时的本机技能和插件状态，部分条目由宿主提供。[环境盘点目录](docs/CATALOG.md)
- 查找本机条目对应的上游固定版本或宿主。[来源索引](docs/SOURCES.md)
- 查看随包技能的许可证、固定版本与工具依赖。[第三方技能](THIRD_PARTY.md) · [补充来源](docs/ADDITIONAL-SOURCES.md)
- 校验下载、更新技能、重建安装包并运行测试。[维护与版本](docs/MAINTAINING.md) · [SHA-256](https://github.com/ZeyuYan66/eng-media-skillkit/releases/download/v1.5.0/SHA256SUMS.txt)

原创脚本、工作流和包文档采用 MIT 许可。各上游技能的许可证附在相应技能目录中。部分工作流提供了双语适配版。[原创许可](LICENSE)
