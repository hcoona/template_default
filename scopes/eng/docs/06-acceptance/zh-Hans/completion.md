# 检查完成证据

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../completion.md) · 简体中文机器译本，请以原文为准。

## ENG-015

通过 [InspectAsync](../../../src/AgentStatus.cs) 细化 [ENG-015](../../03-requirements/zh-Hans/completion.md#eng-015)。同意当前[计划](../../../src/Planning.cs)及[已作出的决策](../../../src/AgentEvidence.cs)，继续将相关独立引脚用于现有用途，同时将评审结果作为另一项观测结果予以保留。

TLA+: [Describe](../../../specs/CompletionEvidence.tla) → [ExactStatus](../../../verification/CompletionOracle.cfg)

将[CLI 观测结果](../../../tests/test_completion.py)与有限的[模型](verification/README.md#completion-feedback)进行对比。区分闲置的检出目录、验证后的修改操作，以及基于同一代码树的新的提交操作。在不对代码进行重新分阶段处理的情况下，直接对修改内容进行提交并恢复可正常运行的代码版本。即使没有实际的差异，也要在 HEAD 状态下保留文件的路径、当前责任主体以及相关的需求信息。将磁盘上被删除的分阶段添加操作记录下来，但无需声明已经验证了其内容。可以将文件替换为目录，反之亦然。要确保删除操作与新的文件路径能够被清晰区分，并能够检测到对子文件的后续修改。对于那些已经通过评审的作业，要在其旁边显示人工分配的编号以及评审间隔时间。对于那些出现故障或存在评审间隔的作业，应将其一并报告出来。重新选择执行尝试后，可以尝试延迟交付、使用不同的合并方案或评审流程、修改回执内容，或者使用缺失、损坏、符号链接或硬链接的文件。请将所有汇总报告中的失败记录或异常信息删除，但务必将这些信息保留在观测结果中。即使得到了新的汇总数据，也要坚决拒绝任何自相矛盾的情况。在计划失败时，切勿从报告中推断出作用域。应检查已安装的工具以及[宿主边界](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-011)设置。
