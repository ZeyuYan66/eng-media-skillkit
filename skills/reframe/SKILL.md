---
name: reframe
description: 将模糊需求转成专业术语和可检验的问题。 Turn an informal request into precise terminology and a testable question.
metadata:
  disable-model-invocation: "true"
---

# 专业术语重述 · reframe

从原始需求、界面或代码提取现象。若有两三种可能的解释，先给区分它们的可观察信号，说明最可能的解释。只有单个交互或概念时先给最贴切的短答和必要的区别。只在用户希望深入重构描述时展开完整方法。

完整重构时，把最影响设计的术语排在前面。通常选 8 到 12 个，每个说明含义、对应的原话、可核验的实际用例及链接、可用该术语提出的具体要求。打开并检查引文是否真这样使用该词，删去未能核实的引用。没有足够证据就收窄范围。再从两三个相邻领域各选一个有帮助的类比，指出可借鉴的部分和类比失效的条件。补上关键遗漏，最后给出一段可以直接复制的新版描述，保留原需求的边界。

## English

Map each important everyday phrase to a domain term. Define it in the user’s language, include units where relevant and identify a measurable outcome. Give one revised brief. Identify where a borrowed term would imply a stronger requirement than the user made.

[pstack · Lauren Tan · MIT](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/reframe) · [License](LICENSE)
