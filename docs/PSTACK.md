# 用 pstack 验收一段实验视频 · Verify a lab clip with pstack

[安装说明](../README.md) · [English setup](../README.en.md) · [11 个方法 · Method index](../skills/poteto-help/SKILL.md)

## 先看一次真实验收 · Run a check

要求是让一秒画面可以剪到结尾，超出一毫秒就报错。即使音频更长，也不能把音频尾部当成画面。以下命令在解压目录运行，不用安装技能或登录剪辑软件。视频检查需要 FFmpeg、FFprobe 和可用的 libx264 编码器。

A one-second video should accept an out point at 1.000 s and reject 1.001 s. Longer audio must not extend the shot. Run these commands from the extracted kit. The clip check requires FFmpeg with libx264 and FFprobe. No editor login is needed.

```sh
python -m unittest discover -s tests -p test_timeline.py -k matroska -v
python -m unittest discover -s tests -p test_sensor_log.py -k double_rate -v
python -m unittest discover -s tests -p test_pstack.py -v
```

| 试验 · Test | 通过条件 · Expected result |
| --- | --- |
| `matroska` | 画面延迟 240 ms，长 1 秒，音频长 2 秒。1.000 秒生成字幕，1.001 秒拒绝且不写文件。The 240 ms offset and 2 s audio leave exactly 1 s of video. Only the valid cut produces SRT. |
| `double_rate` | 指定 100 Hz，输入 0、5、10、15 ms。实测 200 Hz，出现 3 个短间隔，严格模式返回 1。At a nominal 100 Hz the 5 ms steps yield 200 Hz, three short intervals and strict exit status 1. |
| `test_pstack.py` | 在独立临时目录安装、检查、卸载，并确保没有改写现有偏好。Install, check and remove the profile in isolation. Existing preferences survive a conflicting write. |

看到 `skipped` 时请核对缺少的依赖。测试使用临时文件，不接触个人草稿。A skipped test means that path was not exercised. The checks use temporary files.

## 从要求到验收 · From request to acceptance

1. `$in-your-own-words`　“复述剪辑边界和失败时的行为。” / “Restate the cut boundary and the expected behavior on failure.”
2. `$create-verification-skill`　“按上面的样例写一份可复现验收，记录实际命令、返回码和字幕文件。” / “Create a reproducible check with commands, exit codes and SRT evidence.”
3. `$maintain-verification-skill`　“重新运行旧步骤，区分产品回归和说明过期。” / “Re-run the documented steps and distinguish a product regression from a stale guide.”

## 项目偏好 · Project preferences

先预览。需要保存时才加 `--output`，指向一个新的项目文件。`--input` 可读取原有文件。文件由用户指定，工具不改变宿主模型或费用额度。

Preview first. Use `--output` for a new file and `--input` to load a previous one. The tool writes only on request and never changes host settings or calls a model.

```sh
python skills/setup-pstack/scripts/preferences.py --budget medium --role bug-fix=inherit-parent
```

[偏好完整示例 · Export examples](../skills/setup-pstack/SKILL.md) · [维护 · Maintenance](MAINTAINING.en.md)
