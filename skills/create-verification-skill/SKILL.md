---
name: create-verification-skill
description: 为真实项目创建可重复的用户验收流程和功能索引。 Create a reusable acceptance workflow and feature map for a real project.
metadata:
  disable-model-invocation: "true"
---

# 生成项目验收流程 · create-verification-skill

在指定项目中确认已有验证入口、主要用户界面、文档约定的启动方式、可用测试工具、可观察结果、并行运行条件。先查仓库，缺少关键运行条件时再询问。单次验收优先用已有测试或界面工具。用户要复用的项目验收能力时，沿用项目已有的 Codex 约定，默认使用项目根目录下的 `.agents/skills/verify-<app>/SKILL.md`。名称用小写短横线，描述中写清适用项目、目标行为和自然触发条件。仅要求方案时只交付草案。先核对同名入口，保留用户已有内容，不把某项目的命令写进全局。

1. 写清运行前提、隔离数据与端口、启动、健康检查、驱动方式、成功判据、证据目录、失败诊断和清理。用项目真实命令与稳定选择器。网页和桌面实操使用项目已有的获授权测试工具。测试只能操作获准的本地测试数据。避免共享实例、真实发送、真实支付和写生产库，检查所谓试运行究竟会产生哪些副作用。
2. 在 `features/README.md` 中索引主要功能，起步覆盖最关键的 3 到 5 个或全部更少的功能。每个功能写明子功能、用户入口、如何驱动、容易踩坑的条件与可观察的终态。把失败条件留在记录中。可按需参考 [功能表样例](references/feature-map-example/README.md)。
3. 至少按新说明亲自跑通一条真实路径，记录操作前后状态和副作用。出错也只清理本次创建的进程和临时数据，确认清理后仍保留证据。无法运行、使用替身或只测试部分路径时，指出剩余缺口，未实测的部分标作草案。用户已要求持续维护时再读 维护方法 (`maintain-verification-skill`)，不依据参考资料自动分派代理或创建计划任务。

## English

Find the actual entry points. Record prerequisites, isolation, launch and health checks, the actions a user takes, expected visible state, evidence and cleanup. Cover representative features in a small index. Run at least one real path in an authorized test environment before calling it verified. [Example map](references/feature-map-example/README.md).

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/create-verification-skill) · [License](LICENSE)
