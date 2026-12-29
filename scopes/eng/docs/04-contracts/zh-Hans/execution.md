# 运行工程 CLI

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../execution.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

当不同分支的构建输入仍匹配时，可继续使用已安装的 `eng`。解析项目总表的命令要求调用方环境中具备 Git 和 Pkl。[Pytest 执行](pytest.md) 消耗的是已选定的原生环境而非项目总表，需对应的 Python 环境，隔离项目还需 uv。[Node 命令](node.md) 消耗已选定的成员步骤与环境。[.NET 目标](dotnet.md) 使用选定的 SDK、内层构建及原生发现机制；这些均不解析项目总表。详见 [本地设置](../../../../../repo/docs/01-governance/zh-Hans/overview.md#local-checks)。

<a name="repository-checks"></a>

## 仓库检查

[ADR-0010](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision) 会根据选定的检出目录来确定应适用哪些规则及数据。

| 问题 | 输入数据 | 何时采取行动 |
| --- | --- | --- |
| 哪个可执行文件可以运行？ | CLI 的源代码、有效的构建配置及其依赖项，包括其目录之外的共享输入文件 | 复用匹配的已安装版本或直接构建。仅在无匹配版本时，才选择其他制品或重新构建。 |
| 该命令会读取哪些文件？ | 调用方当前的项目总表、模式、导出、项目文件及指引。 | 每次读取项目总表的调用中，均需评估 [类型化导出](catalog-evaluation.md) 并检查相关文件。 |

对于 [ENG-004](../../03-requirements/zh-Hans/first-version.md#eng-004)，调用方选择工具。例如，即使变更仅限于项目注册，已知安装仍可能匹配。若需改变项目总表中某个字段的含义，必须包含所有必要的读取器变更。仅对已编译的确认规则进行本地编辑，就可能导致安装过时。

提交 ID 以及“干净”或“脏”标志可能掩盖不同的本地编辑；共享的包版本及成功的解码也可能掩盖不同的确认逻辑。如果调用方无法建立匹配，应报告该不确定性，或在依赖结果前显式获取匹配的构建。[模型](../../06-acceptance/zh-Hans/verification/README.md#checkout-execution) 假定存在此类证据。在可信的检出中，[仓库任务](../../../../../repo/docs/04-contracts/zh-Hans/bootstrap.md) 可做出选择。它仅重用 [已知直接构建](../../../../../repo/docs/05-design/zh-Hans/bootstrap.md#reuse-profile)，且不检查或修改已安装的副本。

从原始工作目录使用原始参数运行选定的可执行文件。在命令执行期间保持检出稳定。切换检出不会触发构建或安装。报告启动失败时，不得在搜索路径中重试其他可执行文件。

<a name="building-on-demand"></a>

## 按需构建

在开发 `eng` 或准备进行检查时，如果不存在相应的工件，应使用[选定的 SDK](../../../../../global.json)从项目根目录构建相应的 CLI 项目。即使项目总表评估失败，该项目路径也必须能够被正常访问。[仓库构建工具](../../../../../repo/docs/05-design/zh-Hans/bootstrap.md#reuse-profile)会独立于最终输出结果来控制文件的恢复与编译位置。对于手动构建操作，请使用默认的 SDK 配置设置：请先清除诸如 `BaseIntermediateOutputPath` 这类覆盖性配置项。仅使用 `--artifacts-path` 选项并不足以取代所有继承来的配置设置。

为[`dotnet build`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-build)在检出目录之外指定一个全新的私有目录用于 `--artifacts-path`，并为其指定一个新的子目录用于 `--output`，以将本次构建与过期的中间产物隔离。要求构建成功退出并生成预期的程序集。将选定的程序集路径传递给 `dotnet`。保持构建日志独立，并在失败时停止。在移除输出之前，可复用该输出以匹配检查。已安装的工具保持完整。

例如，从仓库根目录中选择一个未使用的目录来替代 `../eng-build`。以下命令会执行一次构建并重复使用构建结果。

```sh
mise exec -- dotnet build scopes/eng/src/eng.csproj -c Release -p:RestoreLockedMode=true --artifacts-path ../eng-build --output ../eng-build/app
mise exec -- dotnet ../eng-build/app/eng.dll context scopes/eng/tests/Eng.Tests/Eng.Tests.csproj
mise exec -- dotnet ../eng-build/app/eng.dll verify catalog
```

从其他目录运行时，请使用绝对路径。上下文参数相对于调用方而言仍然是相对路径。

在 CI 中，验证确切候选对象，必要时包含合并修订版。对于该作业，使用已知匹配的工件或仅执行一次构建。对于直接验证 CLI，仓库工作进程和模型工作进程是同一作业中的两个消费者，而非两个构建作业。同一选择机制还监督每个项目的 [pytest 执行](pytest.md)、每个选定成员检查的 [Node 执行](node.md) 以及每个测试目标的 [.NET 执行](dotnet.md)。再次使用它进行 [整体尝试评估](assessment.md)。在运行器特定环境之外建立单一选择。在使用前，每个工作进程必须匹配入口路径和完整记录的有效负载。失败或缺失的选择无法通过在工作进程中重新构建来修复。继续独立检查。故意不同的测试包和原生测试项目的构建不提供此选择。

记录正在测试的修订版、启动路径以及所用工具文件的摘要，包括入口程序集、运行时配置和依赖项。[两种安装](../../06-acceptance/zh-Hans/verification/README.md#execution-probe) 可能具有相同的启动器但运行不同的程序集。将检查本身的变更纳入 [独立评审](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)。

<a name="installation"></a>

## 安装过程

为了明确测试[ENG-003](../../03-requirements/zh-Hans/first-version.md#eng-003)，请使用[`dotnet pack`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-pack)命令，结合新鲜的构建产物以及仅包含所需包的本地仓库源进行操作。从该源中[安装](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install)这些包到一个新的 `--tool-path` 目录中，然后运行相应的可执行文件。在不同的目录中重复这一过程，以构建相同版本的第二个版本。通过观察固定示例中的变化，可以确认原始安装版本仍然能够正常构建。此过程无需进行发布或就地更新操作，它将包的交付过程与仓库检查过程分开进行了测试。

对于 [eng.csproj](../../../src/eng.csproj) 中的版本，请使用新的目录替代 `../eng-install`。在 Windows 上，启动程序为 `eng.exe`。

```sh
mise exec -- dotnet pack scopes/eng/src/eng.csproj -c Release -p:RestoreLockedMode=true --artifacts-path ../eng-install/build --output ../eng-install/feed
mise exec -- dotnet tool install eng --version 0.1.0 --source ../eng-install/feed --tool-path ../eng-install/tools
mise exec -- ../eng-install/tools/eng verify catalog
```

[交付测试](../../../tests/test_eng_delivery.py) 同样隔离了安装缓存。它对比已安装的库与包，并验证两种版本的确认规则。
