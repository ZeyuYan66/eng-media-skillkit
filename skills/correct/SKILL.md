---
name: correct
description: 复盘反复出现的错误，用反例和回归检查预防复发。 Find recurring mistakes and turn verified causes into regression checks.
metadata:
  disable-model-invocation: "true"
---

# 防止重复错误 · correct

针对用户指出的错误，先修正当前理解。仅在要求排除复发或已有重复证据时深入。查目标项目中相关的故障、回退、评审和测试记录，两个独立实例才能说反复出现。用事实区分代码根因和流程疏漏。

优先消除多处维护同一状态或错误调用入口，然后依次考虑类型约束、能指出改法的静态检查、外部行为测试。已有大量历史问题时可先阻止新增。最后才考虑只靠判断的文档。若有修改授权，在最小范围落实，用历史反例验证检查确实会失败，再用修复后的路径验证通过，报告实际执行结果。仅要求分析时列出可执行方案即可。

输出错误类别、证据、选择该约束的原因及验证命令，可附规则与检查的对应表。不要自动改全局规则、提交代码、关闭工单或添加例外。仅在用户要求维护项目规则时更新对应文件。

## English

Correct the immediate misunderstanding. Compare independent instances before calling it recurrent. Identify the first wrong state, reproduce it, and prefer a narrow enforceable check. Show it failing on the old behavior and passing on the corrected case. Keep one valid neighboring case.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/correct) · [License](LICENSE)
