# Node 执行用例

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../node.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-011

通过 [RunAsync](../../../src/NodeExecution.cs) 细化 [ENG-011](../../03-requirements/zh-Hans/node.md#eng-011)。在发布前，需检查成员步骤及运行时状态，确保其能独立退出、输出数据流并生成所需结果。

TLA+: [Publish](../../../specs/NodeStep.tla) → [ExactStep](../../../verification/NodeOracle.cfg)

遵循[流程控制](../../../tests/test_node_execution.py)执行操作。遍历全部五个步骤，包括有无测试输入的类型检查。在另一运行时及具有相同树结构的不同候选项下重复该用例。替换声明文件、选定列表、可执行文件、pnpm 下的运行时或输出位置。在变更获准执行前予以拒绝。测试无启动标记的现有报告，以及有标记但缺失报告的用例。避免在参数中包含任意用例文本。对比已完成的失败测试与缺失或变更的报告。遍历两种数据流顺序及日志目标丢失的情况。将不可执行文件置于 PATH 上两个程序之前。要求使用选定的可执行文件。若脚本声明的交付文件与实际文件不符，须在启动前拒绝；随后恢复匹配的顺序。

将直接使用的 CLI 与已安装的 CLI 及 [作业消费者](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-006) 进行对比。原生版本在不将 Node 作为模板依赖项的情况下，即可执行该协议。在切换环境前，需单独检查实际被锁定的工作区。
