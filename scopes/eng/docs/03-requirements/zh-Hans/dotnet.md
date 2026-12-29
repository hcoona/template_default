# 监督 .NET 测试目标的运行

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../dotnet.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [工程权责](../../../../../repo/docs/02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision)、[锁定的原生测试套件](../../../../../repo/docs/06-acceptance/zh-Hans/tests/README.md#native-net-suites) 以及 [作业工具标识](first-version.md#eng-004)。

## ENG-012

已构建并发现测试目标的人员或作业可 [运行该目标](../../04-contracts/zh-Hans/dotnet.md)，并识别其进程及交付的数据量。两种框架可能在文件名相同的程序集中发现相同的用例，但任一程序集均不可替代另一者。启动前必须确保选定的检出目录、工具、宿主环境、项目、恢复的框架、内层构建、测试负载、运行器及发现机制符合要求。辅助工具不属于测试目标。

在选定槽位中最多启动一次。成功的交接意味着进程以原生方式退出，包含两个数据流及一个新的 TRX 文件。失败的进程亦可完成交接。缺失的输出不得掩盖该失败事实。执行回执不主张用例覆盖或作业通过。参见 [验收](../../06-acceptance/zh-Hans/dotnet.md#eng-012)。
