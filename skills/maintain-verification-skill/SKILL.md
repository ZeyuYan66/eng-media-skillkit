---
name: maintain-verification-skill
description: 复查已有验收步骤，区分文档过期、脚本失效和产品回归。 Re-run an existing verification guide and distinguish stale steps from product regressions.
metadata:
  disable-model-invocation: "true"
---

# 维护已有验收流程

在当前项目查找已有的 verify-*、验收指南、功能索引和它自带的脚本。优先使用用户指定路径或 .agents/skills 中的项目技能。明确对象后只处理这一份。多个候选且无法区分时再请用户选一个。没有目标时推荐 create-verification-skill，不虚构运行成功。仅询问方法或仅要审查时不要编辑。

1. 核对功能索引和同级文件，检查缺页、死链、重复条目与新增入口。以用户实际操作为单位，逐项找源码入口、文档所述行为、前置条件和最短验证路径。默认单会话完成，必要时按页面状态合并操作。
2. 先核验脚本内容、安全性、启动方法与可用的本地隔离测试数据。每个功能至少走一次真实路径，记录输入、可观察结果和证据位置。复用已健康检查的界面实例，短命令逐次隔离。遇到异常先复查环境，必要时重置本次测试实例。别把启动、截图文件存在或单元测试绿灯当作功能验证。
3. 文档落后于已确认的行为时更新描述。工具失灵时只改验收目录内的脚本、指南和功能表。变更后用原路径再跑一次。产品行为违背要求时保留失败证据，明确报告产品回归，不能改预期来掩盖问题，不顺手修产品。权限、登录或依赖不足时记录尝试过的入口及缺项。
4. 保留证据，只清理本轮自建的进程和临时数据。报告已覆盖数量、未覆盖项、修订内容和复验结果。全部通过且无修改为 clean，已修订并全部复验通过为 changed，未能完成验证为 blocked。仅审查时标明未实测。不要自动发 PR、提交、创建定时任务或连接生产环境。

## English

Locate the requested verification skill. Compare the feature index with current behavior. Exercise the live path using isolated inputs and note each gap. Correct stale instructions or a broken harness within scope and repeat the same test. Never relax an expected result to hide a product failure. Report coverage, evidence and blockers.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/maintain-verification-skill) · [License](LICENSE)
