# 实现前两条命令

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../first-version.md) · 简体中文机器译本，请以原文为准。

[本地查找](../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge) 需要所有可能的身份验证信息，但不需要进行涉及整个检出目录范围的发现操作。这两种命令路径正好体现了这一区别。

<a name="projects-and-dependencies"></a>

## 项目及其依赖关系

[eng.csproj](../../../src/eng.csproj)用于构建[私有的 .NET 工具](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#decision)。[Eng.Tests.csproj](../../../tests/Eng.Tests/Eng.Tests.csproj)会引用该工具，并运行[MSTest](../../../../../repo/docs/02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)，但测试结果不会被包含在生成的包中。这两个项目都属于[eng](../../../../../repo/repoCatalog.pkl)项目组。

请遵守项目文件中规定的[版本策略](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_03_dependency-version-management.md)。提交[应用程序](../../../src/packages.lock.json)及[测试代码](../../../tests/Eng.Tests/packages.lock.json)的锁定状态，并使用[锁定恢复功能](https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files#restore-behavior-with-lock-file)进行检查。有关所选依赖项的具体行为，请参阅[解析器探针文档](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#file-format-parsers)。

<a name="c-boundaries"></a>

## C# 边界条件

[Program.Main](../../../src/Program.cs) 负责解析命令，并控制标准输出以及进程的退出状态。`RunAsync` 方法接受原始工作目录，以及可被注入的进程操作和文件系统操作功能，这样测试就可以人为制造失败情况。

| 操作流程 | 输入参数与返回值 | 允许出现的效应 |
| --- | --- | --- |
| `Checkout.OpenAsync` | 调用方目录 → 工作树根目录及调用方所在位置，或相应的诊断信息 | 向 Git 请求根目录。保持父进程的工作目录不变。 |
| `CatalogReader.ReadAsync` | 检出目录 → 被接受的目录清单或评估失败 | 运行一次[键入式导出功能](../../04-contracts/zh-Hans/catalog-evaluation.md#evaluation-result)。 |
| `ProjectInspector.Inspect` | 文件字节及相关观测结果 → 角色、身份证据、明确的测试声明及诊断信息 | 在内存中解析数据。将注册操作与分类过程分开处理。 |
| `Checkout.ReadClaims` | [注册](../../../src/Registration.cs) → 主要观测结果 | 为便于理解，请先阅读已注册的候选文件及其配套文件，无需逐一列出这些文件的检出目录。 |
| `Checkout.ReadLocal` | 目录清单、主要观测结果及原始论证资料 → 路径信息、文件证据、本地测试目录及使用指南 | 检查所请求的位置、相关的祖先文件以及支持性文件。 |
| `Checkout.ReadInventoryAsync` | 目录清单中包含了文件观测结果、已注册的目录以及覆盖范围信息。 | 列出检出目录中与已注册路径匹配的文件，并对这些文件进行检查。 |
| `Ownership.Context` | 声明与观测结果 → 命令执行结果 | Pure。它的签名中不包含任何清单参数。 |
| `Ownership.Verify` | 归属声明与清单记录 → 命令执行结果 | Pure：将扫描结果与目录错误信息统一保存在一起。 |

这两种决策方法都采用了[`LocalResponse` 与 `VerifyResponse`](../../../specs/CommandProtocol.tla)，同时使用相同的[注册与身份认定规则](../../../specs/CatalogOwnership.tla)。分别对被查询的声明或全部数据目录应用[`CheckPlacement`](../../../specs/ContextPaths.tla)进行处理。验证过程会从数据目录中提取身份信息，包括那些读取失败的数据记录。切勿仅根据一次读取结果构建碰撞索引，然后再使用不同的观测结果进行验证。对于上下文查询，在重新使用任何一次观测结果之前（包括那些读取失败的结果），都必须先验证调用方的路由信息是否正确。

### 这些观测结果如下所示

- [作用域](../../../src/Registration.cs)为每个责任主体提供了根级、明确且直接的项目列表。[RepositoryScope](scopes.md#navigation)仅作为导航入口，并不属于任何项目责任主体。只有 `RegisteredScope` 才能用于注册项目，而 `ComponentScope` 才会包含直接的 `GroupScope` 引用。`JointContractScope` 仅用于存储引用关系，而不包含实际成员。将无效的子节点保留为边界元素。在[CheckParticipants](../../../src/Ownership.cs)的过程中，需要在索引处理那些存在冲突的根节点、身份信息以及非法嵌套结构之后，确定这些元素的规范标识符。任何引用都不会引入其他身份信息或指令路径。

- 在[段落遍历](../../04-contracts/zh-Hans/checkout-access.md#checkout-and-path)完成之前，保留原始参数。将解析后的 `RepoPath` 用斜杠分隔的形式表示出来，然后对比整个段落内容。负责主体相对的 `ProjectPath` 需要单独处理。对于组件组中的成员，需针对该组件组进行解析；对于项目，则需针对其对应的责任主体进行解析，且此类解析只需进行一次。对于解析后的路径，应使用序数相等性进行比较；而对于根路径或标准化 ID 之间的冲突，则应使用 `OrdinalIgnoreCase` 进行区分处理。
- 保留所有目录清单声明，包括那些无效的责任主体信息。将索引根节点、输入的责任主体身份信息以及清单路径记录到**权利主张列表**中。在验证身份信息之前，应先选择层次最深的声明边界。项目权利主张会保留其责任主体声明、相对路径及主要标识符。[身份识别规则](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity)适用于这些主要标识符。返回生态系统的 ID，同时需要对 Python 名称进行规范化处理。比较键应保持内部使用状态。
- [`Location`](../../../src/Paths.cs)用于记录路径信息以及任何访问失败的情况。[`Inspection`](../../../src/ProjectInspector.cs)用于记录文件的角色或相应的诊断信息。如果映射条目缺失，则表示该信息未知。对于主文件而言，应单独将[身份证据](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity)记录为文件名称、确认不存在的 ID 信息或未知的属性信息。只有当最后一种情况发生时，才能在文件被成功导出后使[`CompleteClaims`](../../../specs/CatalogInputs.tla)的值为假。

<a name="choosing-a-manifest-or-lockfile-reader"></a>

### 选择清单或锁定文件读取工具

首先，需要明确该命令的具体要求。当某个生态系统在[执行契约](../../04-contracts/zh-Hans/execution.md)中明确了这些要求时，应优先选择该生态系统的只读 API 或结构化的命令输出结果。检查操作应仅限于允许的路径范围内进行；切勿执行项目代码、重新安装依赖项，也不得通过修改检出目录来获取所需信息。

例如，已安装软件包的列表无法确定某个已部署的文件是否与其锁定的哈希值仍然匹配。当某个接口存在缺陷时，应记录下来，并仅读取进行该观测所需的相关字段。随后，需在受控输入条件下，将观测结果与[原生工具](../../06-acceptance/zh-Hans/verification/native-discovery.md)的输出进行比较。XML、JSON、TOML 和 YAML 解析器可用于验证数据的语法结构，而[分类规则](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity)则决定了仓库应如何利用这些证据来进行后续处理。

<a name="reading-the-checkout"></a>

### 读取检出目录

请使用[严格的 JSON 格式设置](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#reader-behavior)来检查整个[目录清单](../../04-contracts/zh-Hans/catalog-evaluation.md#exported-data)，同时要对映射值和列表元素进行明确的验证。在检查文件之前，任何无效的目录清单都应被直接拒绝。

在文本解码之前，将[部署记录](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)与原始字节进行比对。对于 APM 而言，需要使用一份 YAML 格式的文档，并验证其中所包含的[字段内容](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity)。

将[项目标准](../../03-requirements/zh-Hans/first-version.md#project-declarations)应用于候选版本文件。使用禁止 DTD 处理且禁用外部解析的内存 XML 读取器，调用[`ProjectRootElement.Create`](https://learn.microsoft.com/en-us/dotnet/api/microsoft.build.construction.projectrootelement.create)函数进行读取操作。从构建模型中直接读取 SDK 声明、显式的 SDK 导入语句以及各种无条件属性。对于某个导入项或其所属的组件组而言，如果满足某些条件，那么该导入项本身将无法生成测试声明。请使用[`SdkReference.TryParse`](https://learn.microsoft.com/en-us/dotnet/api/microsoft.build.framework.sdkreference.tryparse)方法来解析 SDK 引用信息；切勿执行项目编译、加载导入项或解析 SDK 文件。

使用 `System.Text.Json` 读取 Node.js 的诊断信息。在将同一文本读入 `TomlTable` 之前，先使用 `SyntaxParser.ParseStrict(text, validate: true)` 验证其 TOML 格式是否有效。为便于进行诊断分析，应将无效、不受支持或无法读取的输入数据区分开来处理。

将[Git 输出结果](../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)数据在遇到 NUL 字节时进行分割，同时保留分割前的空白字符、换行符以及完整文件名。对于被截断的记录，仍需报告[填补知识空白](../../04-contracts/zh-Hans/checkout-access.md#completeness)相关内容，不得丢弃任何检测结果。

<a name="eng-001-guidance-refinement"></a>

## ENG-001 细化指导方针

[用户可见的结果](../../04-contracts/zh-Hans/command-results.md#context)来源于某个稳定的检出目录。在[ContextPaths](../../../specs/ContextPaths.tla)中，一个目录由一系列路径段组成。将成功解析的查询映射到其最终的目录，将访问过的目录记录在 `via` 字段中。在 `Checkout.ReadLocal` 方法中，读取文件或测试文件前缀并不会产生任何外部可见的效果。祖先集合对应于 `Instructions` 文件；测试套件的 README 文件对应于 `SuiteGuidance` 文件。`Ownership.Context` 记录了路径顺序及被选中的责任主体。[Publication](../../02-architecture/zh-Hans/command-protocol.md#mapping-to-a-single-result)文件实际上就是用于提交摘要信息的文件。在正式发布之前，需要先读取该文件的内容。如果无法确定责任主体，那么就不能生成相应的父级答案。

[GuidanceOracle](../../../verification/GuidanceOracle.tla) 仅能生成成功的快照，它无法模拟处于变化中的文件系统，也无法保证那些陷入僵局的评估过程能够顺利完成。[协议模型](../../../verification/CheckProtocol.tla) 将发布操作视为独立的过程；而 `Refines` 功能本身并不能证明指导顺序的正确性，也不能验证 C# 实现是否符合相关规范。

## 从收集到出版

| [协议步骤](../../02-architecture/zh-Hans/command-protocol.md#mapping-to-a-single-result) | 实现边界 |
| --- | --- |
| `Init` | 每个命令对应一个调用方目录以及全新的调用状态。 |
| `Collect` | 在成功完成导出操作后，需要收集[该命令的观测结果](#c-boundaries)文件。对于那些导出失败的案例，可以通过分析诊断信息来完成后续处理，依次进行检查即可。 |
| `Publish` | 私下生成一个不可变的结果。将文档写入并刷新，然后根据相同的[状态](../../04-contracts/zh-Hans/command-results.md#process-boundary)返回相应的退出码。 |
| `Finished` | 该进程已经退出。没有额外的输出信息，也不需要重新尝试或保持当前状态。 |

使用 `ProcessStartInfo.ArgumentList` 以及指定的工作目录来启动 Git 和 Pkl 程序。[同时处理这两个被重定向的流数据](https://learn.microsoft.com/en-us/dotnet/api/system.diagnostics.processstartinfo.redirectstandardoutput)。在接收子进程的输出之前，先使用 `WaitForExitAsync` 等待这两个进程结束。如果启动过程中出现错误，应立即根据错误信息完成相应的观测记录。将根查找失败的情况映射到 `checkout-unavailable`，将导出操作失败的情况映射到 `catalog-evaluation`。同时要确保标准错误信息被单独处理。有效的导出操作可以附带一条信息性 Pkl 消息，而 Git 警告则可能表明有文件被遗漏。需要分别测试[完工通知单](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#process-completion)这两种情况。

调用方收到完整文档、EOF 和匹配的进程退出状态后，即可观测到抽象操作 `Commit`。向管道写入字节与退出无法合成原子操作。崩溃、管道断开或写入中断都可能导致没有可用结果。写入失败后不要追加另一份文档。重新调用会再次读取检出目录。并发调用不会共享任何可变状态。[稳定的检出目录及执行进度假设](../../02-architecture/zh-Hans/command-protocol.md)依然适用。

## 构建选择与测试

对于[ENG-004](../../04-contracts/zh-Hans/execution.md#repository-checks)来说，调用方在依赖某项结果之前，需要为这两种比较提供相应的证据。

1. 对于[`SameTool`](../../../specs/CheckoutExecution.tla)而言，应确保在构建过程中使用相同的 SDK、构建选项以及已解析的依赖项信息。通过逻辑路径和内容摘要来对比编译后的源代码文件、项目文件以及实际导入的依赖项。同时，还需要注意那些在构建过程中被添加或删除的输入文件。仅对目录清单进行修改，就会导致输入文件被更改为 `CatalogReader` 类型。
2. 将选定的文件与该构建版本的输出结果进行比较，比较依据包括相对路径、摘要信息以及入口模块和依赖关系。普通的[启动程序](../../06-acceptance/zh-Hans/verification/README.md#execution-probe)无法完成这种比较。即使该构建版本来源于另一个修订版本，也应当将原始的检出目录及相关参数传递给所选用的工具进行比较操作。

开发人员或作业可以在新构建过程中预先进行这两种比较，并在这些输入和输出信息已知的情况下重复使用这些结果。如果缺乏必要的证据，应说明其中存在的不确定性。[仓库引导程序](../../../../../repo/docs/05-design/zh-Hans/bootstrap.md)提供了针对特定 SDK 的实现方法；而对于如何自动识别任意 MSBuild 输入参数以及如何管理共享缓存，目前仍需进一步研究和完善。

请使用[测试指南](../../06-acceptance/zh-Hans/tests/README.md)来执行自动化检查。

| 需要获取的证据 | 检查实施情况。 |
| --- | --- |
| [ENG-001 与 ENG-002 项目的成果](../../06-acceptance/zh-Hans/verification/README.md#command-protocol) | 将这些有限场景输入决策方法中，然后将结果与事先设定的预期进行对比，包括项目发展路径、测试结果、所得结论以及退出状态等内容。 |
| [本地工作范围与故障边界](../../06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict) | 记录测试过程中尝试进行的读取操作。如果在查找清单信息时无法访问数据，或者在尝试导出数据被拒绝后仍继续进行检查，又或者试图读取被屏蔽的数据段，那么这些操作都会被视为失败。 |
| [契约流程](../../06-acceptance/zh-Hans/first-version.md#command-results) | 在包含受控子节点的临时工作树中，分别执行这两个命令。需要独立检查标准输出、标准错误以及程序的退出状态，包括在程序被中断的情况下也要进行检测。 |
| [ENG-003 安装指南](../../06-acceptance/zh-Hans/first-version.md#eng-003) 与 [ENG-004 重用方法](../../06-acceptance/zh-Hans/first-version.md#eng-004) | 比较打包后的文件与运行时的文件，观察其行为变化，并统计在各种编辑操作及切换环境过程中发生的构建与安装次数。 |

在[工作流导出结果](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)中，最终辅助响应 `c703d10f-a3e2-52d2-9c2f-6390b17f9144` 的第 8 节详细说明了模型状态与 C# 数据之间的映射关系，以及相应的效果处理和错误处理机制。而[作用域与用途](../../01-governance/zh-Hans/README.md#intent-and-constraints)则决定了这些命令的具体使用规则。
