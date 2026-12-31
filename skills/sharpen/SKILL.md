---
name: sharpen
description: 改写任务提示词，补全成功条件，保留原有范围。 Refine a prompt with concrete success criteria while preserving scope.
metadata:
  disable-model-invocation: "true"
---

# 打磨提示词 · sharpen

保留原任务、受众、交付格式与范围。先找出专家会额外核对的一件事、最接近事实的一手材料、具体方法与工具、独立可测的成功标准。若用户只要最终提示词，把这些体现在改写中即可。

交付可直接复制的提示词。能通过实测选定的方案要求先做小实验并据结果推荐，偏好和产品取舍留给用户。相关材料不全时用清楚的占位符，避免增加新功能、虚构环境或替用户选择偏好。只要求改写时不要开始执行提示词。

## English

Identify one ambiguity most likely to change the result. Make the inputs, deliverable, constraints, verification and stopping point explicit. Return a copyable prompt. Do not run the embedded task, add deliverables or grant new permissions.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/sharpen) · [License](LICENSE)
