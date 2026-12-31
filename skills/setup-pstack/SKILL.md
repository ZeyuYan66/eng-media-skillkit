---
name: setup-pstack
description: 预览、检查或导出项目级 pstack 模型和推理预算偏好。 Preview, validate or export project-local pstack role and reasoning preferences.
metadata:
  disable-model-invocation: "true"
---

# 项目偏好 · Project preferences

在项目目录中运行以下命令。示例假设技能位于 `setup-pstack` 子目录，也可替换为实际脚本路径。无参数时显示默认值，未设置的角色继承当前会话。`--budget` 支持 `inherit`、`small`、`medium` 和 `large`。`--role` 可按需重复，`--help` 列出角色。预览不写文件。用户明确要求导出时指定项目工作目录中的新文件，避免写入安装目录。

Run from the project folder using the installed script path. The examples below assume a copy of the skill at `setup-pstack`. Without `--output`, the script only prints JSON. Use `--help` for the role list. A role inherits the current session unless explicitly set. The script checks identifiers locally and never contacts a model service.

```sh
python setup-pstack/scripts/preferences.py
python setup-pstack/scripts/preferences.py --budget medium --role bug-fix=inherit-parent
python setup-pstack/scripts/preferences.py --budget medium --role bug-fix=inherit-parent --output project-prefs.json
python setup-pstack/scripts/preferences.py --input project-prefs.json --role review=inherit-parent
```

只在用户指定的任务中参考此文件。它不切换宿主模型、不替用户授权外部调用，也不保证费用上限。更新时用 `--input` 读原文件，`--output` 指向另一个新文件。

## English

Read the user’s chosen file only. Show the proposed settings first. Export only when requested, to a new file. These preferences are hints. They cannot change an active model, enforce a spending limit or authorize background work.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/setup-pstack) · [License](LICENSE)
