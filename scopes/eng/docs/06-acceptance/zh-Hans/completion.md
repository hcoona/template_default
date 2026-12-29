# 检查完成证据

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../completion.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-015

通过 [InspectAsync](../../../src/AgentStatus.cs) 细化 [ENG-015](../../03-requirements/zh-Hans/completion.md#eng-015)。将当前的 [计划](../../../src/Planning.cs) 与 [已做出的决策](../../../src/AgentEvidence.cs) 关联至使用中的独立引脚，并将评审结果作为独立的观测结果予以保留。

TLA+: [Describe](../../../specs/CompletionEvidence.tla) → [ExactStatus](../../../verification/CompletionOracle.cfg)

将 [CLI 观测结果](../../../tests/test_completion.py) 与有限的 [模型](verification/README.md#completion-feedback) 进行比对。区分闲置的检出目录、验证后的修改以及基于同一代码树的新提交。对修改进行暂存并恢复工作区字节，而无需取消暂存。针对 HEAD，即使无净差异，也保留路径、当前责任主体及关联需求。记录在磁盘上被移除但尚未验证其内容的暂存新增。允许将文件替换为目录，反之亦然。必须区分删除与新路径，并检测子项的后续变更。保持通过评审的作业的手动 ID 与评审间隙可见。报告故障与间隙。在重新选择执行尝试、采用不同的合并或评审、修改执行回执，或文件缺失、损坏、为符号链接或硬链接时，尝试交付。从所有摘要中移除故障或间隙，但保留在密封的观测结果中。即使拥有新鲜摘要，也拒绝矛盾。切勿在计划失败时从报告中推断作用域。同时检查已安装的工具及 [主机边界](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-011)。
