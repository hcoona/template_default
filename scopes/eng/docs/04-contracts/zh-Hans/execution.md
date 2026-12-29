# 运行工程 CLI

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../execution.md) · 简体中文机器译本，请以原文为准。

当不同分支的构建输入仍然相同时，继续使用已安装的 `eng` 即可。那些需要解析目录清单的命令要求调用方的环境中必须包含 Git 和 Pkl 文件。[pytest 执行过程](pytest.md)则直接使用经过处理的原生选择结果，而非目录清单；它需要相应的 Python 环境，而对于独立开发的项目而言，还额外需要 uv 工具。[Node 命令](node.md)会使用所选的目标和环境来执行相应的操作。而[.NET 目标](dotnet.md)则会利用所选的 SDK、内部构建机制以及原生发现功能来完成相关任务。这两种方式都不会解析目录清单。详情请参见[本地配置指南](../../../../../repo/docs/01-governance/zh-Hans/overview.md#local-checks)。

<a name="repository-checks"></a>

## 仓库检查

[ADR-0010](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision)会使用所选出的检出目录来确定应适用哪些规则和数据。

| 问题 | 输入数据 | 何时采取行动 |
| --- | --- | --- |
| 哪个可执行文件可以运行呢？ | 该 CLI 的源代码、有效的构建配置以及其所依赖的所有组件，包括其目录之外的共享资源 | 重用现有的匹配产物或直接进行构建。只有在没有合适的匹配产物时，才选择其他产物或进行构建操作。 |
| 该命令会读取哪些文件呢？ | 调用方当前的目录清单、模式、导出文件、项目文件及相关指导资料 | 在每次读取目录清单时，都需要评估[类型化导出功能](catalog-evaluation.md)并检查相关文件。 |

对于[ENG-004](../../03-requirements/zh-Hans/first-version.md#eng-004)来说，调用方需要选择相应的工具。例如，即使仅对项目注册信息进行修改，已知的安装配置仍然能够保持有效；然而，如果目录清单中某个字段的含义发生了变化，那么相关读取器的设置也必须进行相应的调整。此外，仅仅对编译后的验证规则进行局部修改，就可能导致原有的安装配置失效。

提交 ID 以及“干净”或“脏”的标志可以用来掩盖不同的本地修改内容；共享的软件包版本及成功的解码过程也可以用来掩盖不同的验证逻辑。如果调用方无法确认这些信息是否一致，就应该报告这种不确定性，或者在依赖最终结果之前，明确获取一个匹配的构建版本。[该模型](../../06-acceptance/zh-Hans/verification/README.md#checkout-execution)正是基于这些证据来进行运行的。在受信任的检出目录中，[仓库任务](../../../../../repo/docs/04-contracts/zh-Hans/bootstrap.md)可以执行相应的选择操作。它仅会重用那些[已知可以直接使用的构建结果](../../../../../repo/docs/05-design/zh-Hans/bootstrap.md#reuse-profile)，而不会检查或修改已安装的副本。

从原始工作目录中使用原有的参数运行选中的可执行文件。在执行该命令的过程中，必须保持检出目录的稳定性。切换检出目录不会触发构建或安装操作。如果启动过程中出现故障，应直接报告错误情况，而不要尝试在搜索路径中选择其他可执行文件来重新执行操作。

<a name="building-on-demand"></a>

## 按需构建

在开发 `eng` 或准备进行检查时，如果不存在相应的产物，就需要使用[选定的 SDK](../../../../../global.json)从根目录开始构建专门的 CLI 项目。即使目录清单评估失败，该项目路径也必须能够被正常访问。[仓库构建工具](../../../../../repo/docs/05-design/zh-Hans/bootstrap.md#reuse-profile)会独立于最终输出结果来控制产物的恢复与编译过程。进行人工构建时，请使用默认的 SDK 输出设置：首先清除诸如 `BaseIntermediateOutputPath` 这类路径覆盖设置。仅使用 `--artifacts-path` 这一选项并不足以取代所有继承来的设置。

在执行[`dotnet build`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-build)时，应为 `--artifacts-path` 指定一个位于检出目录之外的新私有目录，并为 `--output` 指定一个新的子目录，这样就能将当前构建过程与之前产生的过期中间产物隔离开来。必须确保构建过程成功完成，并生成预期的程序集文件。随后，需要将生成的程序集路径传递给 `dotnet` 命令。此外，应保持构建日志的独立性，一旦构建失败，应立即停止整个流程。在删除这些文件之前，请先将其内容用于匹配检查。已安装的工具本身不会受到影响，依然可以继续使用。

例如，从仓库根目录中选择一个未使用的目录来代替 `../eng-build`。以下命令会执行一次构建操作，然后重复使用构建结果。

```sh
mise exec -- dotnet build scopes/eng/src/eng.csproj -c Release -p:RestoreLockedMode=true --artifacts-path ../eng-build --output ../eng-build/app
mise exec -- dotnet ../eng-build/app/eng.dll context scopes/eng/tests/Eng.Tests/Eng.Tests.csproj
mise exec -- dotnet ../eng-build/app/eng.dll verify catalog
```

当从其他目录运行时，请使用绝对路径进行调用。上下文参数相对于调用方而言仍然是相对路径。

在 CI 过程中，需要验证具体的候选版本，必要时还需确认相应的合并修订版本。对于该作业而言，应使用已知匹配的产物或一次构建结果来进行验证。对于直接使用的 CLI 工具来说，仓库和模型工作进程实际上属于同一个作业中的两个使用方，而非两个独立的构建作业。对于每个项目，相同的选择机制也会用于[pytest 执行过程](pytest.md)；对于每个被选中的成员检查，该机制会应用于[Node 执行](node.md)；而对于每个测试目标，则会使用[.NET 运行环境](dotnet.md)。对于[整体执行尝试评估](assessment.md)，也请再次使用相同的机制。需要在这些特定于运行器的环境之外，建立一个统一的选择机制。在使用之前，每个工作进程都必须确保其入口路径与记录中的完整数据相匹配。如果选择错误或数据缺失，无法通过重新构建工作进程来修复这些问题，因此需要继续进行独立检查。此外，原生测试项目中不同版本的测试包及构建结果也不适用于这种选择机制。

记录正在测试的修订版本、启动路径以及所使用的工具文件的详细信息，包括入口汇编文件、运行时配置及依赖关系。[两个安装环境](../../06-acceptance/zh-Hans/verification/README.md#execution-probe)可能使用相同的启动程序，但运行不同的汇编文件。对于检查规则本身所做的任何修改，都应纳入[独立评审](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)的范围中。

<a name="installation"></a>

## 安装指南

为了明确测试[ENG-003](../../03-requirements/zh-Hans/first-version.md#eng-003)，请使用[`dotnet pack`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-pack)工具，结合全新的产物以及仅包含所需包的本地仓库来进行构建。从该仓库中[安装](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install)相关组件到一个新的 `--tool-path` 目录中，然后运行相应的可执行文件。在不同的目录中重复这一过程，即可构建出相同版本的第二个版本。观察在固定示例上发生的变更，确认原始安装版本仍然能够正常进行构建。这个过程不需要进行任何发布操作或就地更新，它将包的交付过程与仓库检查过程分开进行。

对于[eng.csproj](../../../src/eng.csproj)中的版本，应使用一个新的目录来替代 `../eng-install`。在 Windows 系统中，启动程序为 `eng.exe`。

```sh
mise exec -- dotnet pack scopes/eng/src/eng.csproj -c Release -p:RestoreLockedMode=true --artifacts-path ../eng-install/build --output ../eng-install/feed
mise exec -- dotnet tool install eng --version 0.1.0 --source ../eng-install/feed --tool-path ../eng-install/tools
mise exec -- ../eng-install/tools/eng verify catalog
```

[交付测试](../../../tests/test_eng_delivery.py)也会将安装缓存单独隔离出来。该测试会将已安装的库与包文件进行对比，并根据验证规则检查这两个版本是否一致。
