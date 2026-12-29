# .NET 测试用例

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../dotnet.md) · 简体中文机器译本，请以原文为准。

## ENG-012

通过 [RunAsync](../../../src/DotnetExecution.cs) 细化 [ENG-012](../../03-requirements/zh-Hans/dotnet.md#eng-012)。与原始目标相匹配，保留其位置，在两次数据消耗完成后，发布原生退出结果及报告摘要。

TLA+: [Publish](../../../specs/DotnetTarget.tla) → [ExactTarget](../../../verification/DotnetOracle.cfg)

[执行实际命令](../../../tests/test_dotnet_execution.py)。对比 MTP 与 VSTest，包括它们在固定参数列表方面的差异。请使用为其他框架、宿主、SDK、工具、项目、依赖项、运行器、发现机制或密封请求生成的同名汇编文件进行替换测试。确保所有内容与同级元素保持一致，只有 MSBuild 的原始目标存在差异。PATH 路径中较早存在的非可执行文件不得覆盖选定的宿主。可以尝试使用没有启动标记的报告文件，或者使用没有报告文件的标记文件进行测试。对于仅用于构建的辅助工具，应予以拒绝。检查在有无输出、有无中断、是否无法启动以及日志排放是否失败的情况下，测试结果是否仍然为失败。如果原生程序未能正常退出，其返回值也不会为零。

请使用已安装的直接工具进行测试。在完成交接之前，务必将测试结果与[作业控制标准](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-008)以及实际锁定的测试套件进行对比。
