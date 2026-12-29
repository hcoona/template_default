# .NET 测试用例

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../dotnet.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-012

通过 [RunAsync](../../../src/DotnetExecution.cs) 细化 [ENG-012](../../03-requirements/zh-Hans/dotnet.md#eng-012)。与原始内部目标匹配，保留其槽位，在两次数据耗尽后发布原生退出结果及报告摘要。

TLA+: [Publish](../../../specs/DotnetTarget.tla) → [ExactTarget](../../../verification/DotnetOracle.cfg)

[执行实际命令](../../../tests/test_dotnet_execution.py)。对比 MTP 与 VSTest，包括它们不同的固定参数列表。使用为其他框架、宿主、SDK、工具、项目、依赖项、运行器、发现机制或密封请求构建的同名程序集进行测试，确保所有这些配置在相同条件下保持一致，唯有 MSBuild 的目标设置可以不同。路径中已存在的非可执行文件不得覆盖所选的宿主。尝试使用没有启动标记的报告文件，以及没有报告文件的标记文件。排除仅用于构建的辅助工具。检查那些在有无输出、是否中断、是否能够成功启动以及日志输出是否正常的情况下都会失败的任务。需要注意的是，原生程序退出状态为零并不意味着任务成功完成。

请使用已安装的直接工具进行测试。在完成交接之前，请将测试结果与 [作业控制](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-008) 及实际锁定的测试套件进行对比。
