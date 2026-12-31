---
name: no-prose
description: 精简项目规则，核实哪些说明可由可执行检查代替。 Audit project instructions and test whether executable checks can replace repetition.
metadata:
  disable-model-invocation: "true"
---

# 精简项目规则 · no-prose

只检查用户指定范围的规则和说明。区分已由程序强制的重复描述、可以改为类型或自动检查的规则、仍需人类判断的约定、必须保留的安全与运行条件。先列出文件位置、重复或失效证据、拟替代检查、预期影响和保留理由。日常精简文字、概括文章不启动这套流程。

改动需在授权范围内。先让替代检查在反例上失败，在正确路径通过，再提出精简补丁。涉及删除文件、移除技能、跨项目改规则等操作必须有明确授权。不得仅凭文本重复、字数、模型建议删掉关键规则或用户偏好。

如需实验，参考 [验证设计](references/eval.md)。预先确定一两个真实任务、客观评分和淘汰门槛。比较现状、只保留领域规则、最少通用说明三种隔离条件。正式盲测每组至少三次独立运行，控制代码和环境一致，汇报中位数、波动、检查通过率与大小。只有运行环境和授权都允许才启动独立评估，不自行派生代理或消耗外部额度。无实验条件时清楚标为静态审查，保留不确定项。

## English

Inventory overlapping rules in the requested scope. Keep constraints that protect user preferences, data and access. Demonstrate the proposed replacement against a failing and a passing example. Distinguish a static review from a measured experiment. Preserve the original when evidence is inconclusive. See the [comparison guide](references/eval.md).

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/no-prose) · [License](LICENSE)
