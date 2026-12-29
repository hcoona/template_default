# 监督 Node 成员命令的执行

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../node.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [工程权责](../../../../../repo/docs/02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision)、[运行时平台 Node 或 Node.js 的原生覆盖](../../../../../repo/docs/03-requirements/zh-Hans/ci.md#ci-001) 和 [作业工具选择](first-version.md#eng-004)。

## ENG-011

在完成原生发现后，调用方可以在目标运行时克隆环境中运行所选定的 pnpm 成员检查命令。系统会记录哪些命令已执行完成、它们的原生退出状态，以及作业可获取到的具体机器输出结果。要确认命令确实执行完毕，需要满足检出目录、运行时环境、成员对象、工具以及命令输入参数等条件。如果选择的对象已过期、使用不同的目录检出了相同的代码树、启动命令虽然成功但缺乏必要的输出结果，或者获取到的数据不完整，那么都无法判断命令是否真正执行完成。

失败的命令仍会生成完整的执行回执。即使报告缺失，也必须记录这一失败情况。切勿对已启动的检查进行重试，也不得更换已安装的读取器。此次[交接](../../04-contracts/zh-Hans/node.md)并不能说明所有用例均已通过，也不能证明项目成员名单齐全。请参阅[验收](../../06-acceptance/zh-Hans/node.md#eng-011)流程。
