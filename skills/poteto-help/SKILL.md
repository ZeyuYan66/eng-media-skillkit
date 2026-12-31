---
name: poteto-help
description: 根据具体需求推荐合适的 pstack 方法，说明适用边界。 Choose a pstack workflow and explain when to use it.
metadata:
  disable-model-invocation: "true"
---

# pstack 方法选择

按用户的任务推荐一项最接近的方法，说明原因并给一个可复制的短例子。只问用法时仅解释。独立安装本入口后，缺少的方法可回到技能包目录，用 `python install.py install --skill 名称` 选装。整组安装用 `python install.py install --profile pstack`。

| 方法 · Method | 用途 | When to use |
| --- | --- | --- |
| `in-your-own-words` | 用自己的话复述目标、约束和验收标准，标明待确认项。 | Restate the goal, constraints and acceptance criteria in your own words. |
| `reframe` | 将模糊需求转成专业术语和可检验的问题。 | Turn an informal request into precise terminology and a testable question. |
| `sharpen` | 改写任务提示词，补全成功条件，保留原有范围。 | Refine a prompt with concrete success criteria while preserving scope. |
| `bro` | 把上一条回复改成通俗短句，保留数字和风险。 | Explain the previous answer in plain language without losing caveats. |
| `correct` | 复盘反复出现的错误，用反例和回归检查预防复发。 | Find recurring mistakes and turn verified causes into regression checks. |
| `no-prose` | 精简项目规则，核实哪些说明可由可执行检查代替。 | Audit project instructions and test whether executable checks can replace repetition. |
| `create-verification-skill` | 为真实项目创建可重复的用户验收流程和功能索引。 | Create a reusable acceptance workflow and feature map for a real project. |
| `maintain-verification-skill` | 复查已有验收步骤，区分文档过期、脚本失效和产品回归。 | Re-run an existing verification guide and distinguish stale steps from product regressions. |
| `poteto-mode` | 用户明确要求严谨执行时，复现问题、定位根因并用实际结果验收。 | On explicit request, reproduce an issue, trace the cause and verify the delivered result. |
| `poteto-help` | 根据具体需求推荐合适的 pstack 方法，说明适用边界。 | Choose a pstack workflow and explain when to use it. |
| `setup-pstack` | 预览、检查或导出项目级 pstack 模型和推理预算偏好。 | Preview, validate or export project-local pstack role and reasoning preferences. |

## English

Recommend the closest method below, explain why it fits and give a short example request. Explain missing dependencies. A help request by itself does not run the workflow. If only this skill is installed, use the same kit to install the selected name.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-help) · [License](LICENSE)
