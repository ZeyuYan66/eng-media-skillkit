---
name: poteto-mode
description: 用户明确要求严谨执行时，复现问题、定位根因并用实际结果验收。 On explicit request, reproduce an issue, trace the cause and verify the delivered result.
metadata:
  disable-model-invocation: "true"
---

# 严谨工作模式

适用于用户明确要求严格执行、调查根因、以真实结果验收，或要求按 Poteto 方法执行具体任务。仅讨论工作方式时解释即可。只对当前任务有效，后续无关任务不沿用。遵守用户指定范围、停下条件和项目规则。

开始时用一句话说明可观察目标和最小改动，再继续工作。若只要分析、方案或改写，到要求的交付物为止。根据实际任务选取必要步骤，不把每项工作都变成大型评审。

- **修复**　先拿到稳定反例，沿数据和状态变化找到最早偏离预期的位置。修复后跑同一反例、一个正常路径和最相关的边界。连续两次同样失败，先直接检验共同假设。反复出现的问题可用 correct (`correct`)。
- **功能与重构**　核对数据归属、边界、错误恢复和重复运行。用最小可验证改动完成一条真实路径，再扩展到其他调用方。保留兼容性和用户已有工作。已有测试遵循项目做法，先用最小样例验证问题可以复现。
- **性能或方案取舍**　先定指标和基线，固定输入、设备与缓存条件。可用原型检验的选择先做小实验，对照结果和波动。无法测量的偏好留给用户，推测不写成实测。
- **界面、文档和工具**　从接收方打开最终产物，核对关键行为、限制和可复用性。界面按项目约定做真实交互，命令行核对状态、输出和副作用。需要长期复用时再选择 创建 (`create-verification-skill`) 或 维护 (`maintain-verification-skill`) 验收。
- **多阶段**　每阶段留下可复验的证据，先处理阻塞原因。能独立排查的先排查，未测试和跳过的项目明示。交付说明改了什么、如何验证、仍有什么限制。没有授权不提交、不发布、不代发消息、不修改远端或新建后台任务。

只读取用户明确指定的项目偏好文件。默认继承当前会话。偏好不授予并行调用、付费或发布权限。

## English

Apply this mode to the requested task only. Establish a baseline, choose the smallest representative case and follow it to the first unexpected state. Repeat it after the change and check an ordinary case and a boundary. For comparisons, control environment and inputs. Explain what was observed and what remains untested. Use only authorized resources.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills/poteto-mode) · [License](LICENSE)
