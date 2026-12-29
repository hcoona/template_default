# 执行前两条命令

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../first-version.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[本地查找](../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge) 需要所有可能的主张信息，但不需要进行涉及整个检出目录范围的查询。这两种命令路径正是体现了这一区别。

<a name="projects-and-dependencies"></a>

## 项目及其依赖关系

[eng.csproj](../../../src/eng.csproj)用于构建[私有的 .NET 工具](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#decision)。[Eng.Tests.csproj](../../../tests/Eng.Tests/Eng.Tests.csproj)引用了该工具，并在构建过程中运行[MSTest](../../../../../repo/docs/02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)，但测试结果不会被包含在生成的包中。这两个项目都属于[eng](../../../../../repo/repoCatalog.pkl)项目组。

遵循项目文件中的 [版本策略](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_03_dependency-version-management.md)。提交 [应用](../../../src/packages.lock.json) 和 [测试](../../../tests/Eng.Tests/packages.lock.json) 的锁定文件，并使用 [锁定还原](https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files#restore-behavior-with-lock-file) 进行检查。查看 [解析器探针](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#file-format-parsers) 以了解所选依赖项的行为。

<a name="c-boundaries"></a>

## C# 边界条件

[Program.Main](../../../src/Program.cs) 解析命令并拥有标准输出及进程退出控制权。`RunAsync` 接收原始工作目录以及可注入的进程和文件系统操作，以便测试能够模拟失败。

| 操作 | 输入参数与返回值 | 允许出现的效应 |
| --- | --- | --- |
| `Checkout.OpenAsync` | 调用方目录（即工作树根目录）及调用方位置，或诊断信息。 | 向 Git 查询根目录。保持父进程的工作目录不变。 |
| `CatalogReader.ReadAsync` | 检出目录 → 已接受的项目总表或评估失败。 | 运行一次 [类型化导出](../../04-contracts/zh-Hans/catalog-evaluation.md#evaluation-result)。 |
| `ProjectInspector.Inspect` | 文件字节及相关观测结果 → 角色、身份证据、显式测试声明及诊断信息 | 在内存中解析。将注册操作排除在分类之外。 |
| `Checkout.ReadClaims` | [注册](../../../src/Registration.cs) → 主要观测结果 | 为便于理解，请先阅读已注册的候选项及其支持文件，无需执行检出目录操作。 |
| `Checkout.ReadLocal` | 项目总表、主要观测结果及原始参数 → 路由、文件证据、本地测试目录及使用指南 | 检查请求的位置、相关祖先文件及支持性文件。 |
| `Checkout.ReadInventoryAsync` | 项目总表 → 文件观测结果、已注册目录及枚举覆盖率 | 枚举检出目录，并检查其与已注册路径的并集。 |
| `Ownership.Context` | 主张与本地观测结果 → 命令结果 | 纯函数。其签名不包含项目枚举列表参数。 |
| `Ownership.Verify` | 主张与项目枚举列表 → 命令结果 | 纯函数：将扫描发现与目录失败信息合并处理。 |

决策方法实现 [`LocalResponse` 和 `VerifyResponse`](../../../specs/CommandProtocol.tla)。两者均使用相同的 [注册与身份规则](../../../specs/CatalogOwnership.tla)。分别对查询的声明或完整项目枚举列表应用 [`CheckPlacement`](../../../specs/ContextPaths.tla)。验证过程从项目枚举列表中推导身份主张，包括读取失败的情况。切勿基于一次读取构建碰撞索引，却用于验证不同的观测结果。对于上下文查询，在复用主要观测结果（包括读取失败的情况）之前，必须先验证调用方的路由。

### 这些观测结果反映了……的情况

- [作用域](../../../src/Registration.cs)为每个责任主体提供了根级、明确且直接的项目列表。[RepositoryScope](scopes.md#navigation)仅作为导航根节点存在，而非项目责任主体。唯有 `RegisteredScope` 才能注册项目，而 `ComponentScope` 才会拥有直接的 `GroupScope` 引用。`JointContractScope` 仅用于存储引用关系，而非成员信息。对于无效的子节点结构，应将其以边界形式保留显示。在[CheckParticipants](../../../src/Ownership.cs)环节中，需在处理冲突的根节点、身份标识以及非法嵌套结构后，确定各元素的唯一标识符。任何引用关系都不会衍生出其他身份标识或指令路径。

- 在 [段落遍历](../../04-contracts/zh-Hans/checkout-access.md#checkout-and-path) 完成前，保留原始参数。通过斜杠分隔的拼写表示已解析的 `RepoPath`，并对比完整片段；负责主体相关的 `ProjectPath` 需单独处理。针对组件组成员，须仅针对该组件组进行一次解析；针对项目成员，须仅针对其所属负责主体进行一次解析。解析后的路径应使用序数相等性进行比较；根目录与标准化 ID 冲突则分别维护独立的 `OrdinalIgnoreCase` 索引表。
- 保留所有项目总表声明，包括无效的责任主体。将根节点、类型化的责任主体身份及声明文件路径索引至**列表**形式的主张中。在检查其身份前，优先选择最深层的已声明边界。项目主张保留其责任主体声明、相对路径及主标志。[身份规则](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity) 适用于主项目。返回生态系统的 ID，包含 Python 名称规范化处理。保持比较键的内部性。
- [`Location`](../../../src/Paths.cs) 记录路径及任何遍历失败情况。[`Inspection`](../../../src/ProjectInspector.cs) 记录文件的角色或诊断信息。缺失的映射条目表示未知。对于主项，需将 [身份证据](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity) 单独保存为名称、确认缺乏 ID 或未知主张。仅最后一种情况会在接受导出后使 [`CompleteClaims`](../../../specs/CatalogInputs.tla) 为假。

<a name="choosing-a-manifest-or-lockfile-reader"></a>

### 选择声明文件或锁文件读取器

首先基于命令所需事实进行选择。若生态系统在 [执行契约](../../04-contracts/zh-Hans/execution.md) 中提供了该事实，则优先选用其只读 API 或结构化命令输出。检查操作应局限于允许的路径内，切勿通过执行项目代码、恢复依赖或修改检出目录来获取答案。

例如，已安装包列表无法确定某个部署文件是否仍与其锁定的摘要匹配。若接口存在缺口，请予以记录并仅读取该观测结果所需的字段。在受控输入下，将结果与 [原生工具](../../06-acceptance/zh-Hans/verification/native-discovery.md) 进行比对。XML、JSON、TOML 和 YAML 解析器用于确立语法；[分类规则](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity) 决定仓库如何利用证据。

<a name="reading-the-checkout"></a>

### 检出目录中的内容

检查整个 [导出文件](../../04-contracts/zh-Hans/catalog-evaluation.md#exported-data)（使用 [严格 JSON 设置](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#reader-behavior)），并对映射值和列表元素进行显式校验。在检查文件之前，若项目总表无效则直接拒绝。

在文本解码前，将 [部署记录](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures) 与原始字节进行匹配。对于 APM，需包含一个 YAML 文档并校验其 [已消费字段](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity)。

将 [项目标准](../../03-requirements/zh-Hans/first-version.md#project-declarations) 应用于候选文件。向 [`ProjectRootElement.Create`](https://learn.microsoft.com/en-us/dotnet/api/microsoft.build.construction.projectrootelement.create) 传入内存 XML 读取器，禁止 DTD 处理并禁用外部解析。读取构建模型中的直接 SDK 声明、显式 SDK 导入及无条件属性。若导入或其所属组件组不满足条件，则该导入无法单独建立测试声明。使用 [`SdkReference.TryParse`](https://learn.microsoft.com/en-us/dotnet/api/microsoft.build.framework.sdkreference.tryparse) 解析 SDK 引用。不得评估项目、加载导入或解析 SDK。

使用 `System.Text.Json` 读取 Node.js 元数据。在将同一文本读入 `TomlTable` 之前，先用 `SyntaxParser.ParseStrict(text, validate: true)` 验证 TOML。为诊断信息，需区分无效、不支持及无法读取的输入。

按 NUL 字节分割 [Git 输出](../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)，保留截断记录前的空白、换行及完整名称。报告 [扫描间隙](../../04-contracts/zh-Hans/checkout-access.md#completeness) 时不得丢弃发现结果。

<a name="eng-001-guidance-refinement"></a>

## ENG-001 精细化指导

[用户可见的结果](../../04-contracts/zh-Hans/command-results.md#context)源自一次稳定的检出。在[ContextPaths](../../../specs/ContextPaths.tla)中，目录是路径段的序列。将成功解析的查询映射至其最终目录，并将访问过的目录映射至 `via`。在 `Checkout.ReadLocal` 中，读取文件或测试前缀均无外部可见效应。祖先集合对应于 `Instructions`；测试套件 README 对应于 `SuiteGuidance`。`Ownership.Context` 保留有序路径及选定的责任主体。[发布](../../02-architecture/zh-Hans/command-protocol.md#mapping-to-a-single-result)即抽象提交。发布前的读取操作表现为静默步。未能解析责任主体时，不得生成父级答案。

[GuidanceOracle](../../../verification/GuidanceOracle.tla)仅针对成功快照进行演练，不模拟变化的文件系统，也不保证挂起评估器的完成。[协议模型](../../../verification/CheckProtocol.tla)将发布单独处理；`Refines` 本身不足以证明指导顺序或 C# 实现的一致性。

## 从收集到发布

| [协议步骤](../../02-architecture/zh-Hans/command-protocol.md#mapping-to-a-single-result) | 实施边界 |
| --- | --- |
| `Init` | 每个命令对应一个调用方目录以及一次全新的调用状态。 |
| `Collect` | 在成功导出后，收集该命令的[观测结果](#c-boundaries)。诊断信息用于完成失败的观测。顺序检查已足够。 |
| `Publish` | 私下序列化一个不可变的结果。写入并刷新文档，然后返回基于相同[状态](../../04-contracts/zh-Hans/command-results.md#process-boundary)推导出的退出码。 |
| `Finished` | 进程已退出。无额外输出、重试或持久化状态。 |

使用 `ProcessStartInfo.ArgumentList` 和显式的工作目录启动 Git 和 Pkl。[并发地清空两个重定向流](https://learn.microsoft.com/en-us/dotnet/api/system.diagnostics.processstartinfo.redirectstandardoutput)。在接收子进程输出前，使用 `WaitForExitAsync` 等待两个流完成。若启动失败，立即以启动错误完成观测结果。将根目录查找失败映射为 `checkout-unavailable`，将导出失败映射为 `catalog-evaluation`。保持 stderr 独立。有效的导出可附带一条信息性 Pkl 消息，Git 警告可能表示有文件被省略。测试两种[完成顺序](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#process-completion)。

调用方在获得完整文档、文件结束符及匹配进程退出后，才观测到抽象的 `Commit`。向管道写入字节并退出并非原子操作；崩溃、管道断裂或写入中断可能导致无可用结果。写入失败后不得追加另一文档。全新调用会重新读取检出目录。并发调用不共享任何可变状态。[稳定的检出目录与进度假设](../../02-architecture/zh-Hans/command-protocol.md)依然适用。

## 构建选择集并进行测试

对于 [ENG-004](../../04-contracts/zh-Hans/execution.md#repository-checks)，调用方在依赖结果之前，必须针对两种比较方式均持有证据。

1. 对于 [`SameTool`](../../../specs/CheckoutExecution.tla)，需将有效的 SDK、构建选项及解析后的依赖项标识与构建过程保持一致。通过逻辑路径和内容摘要对比编译后的源代码、项目文件及有效导入项，并包含新增和移除的输入。仅修改项目总表（catalog）会导致 `CatalogReader` 的输入发生变化。
2. 通过相对路径和内容摘要对比所选文件与该构建的输出，涵盖入口程序集及其依赖项。匹配的 [启动器](../../06-acceptance/zh-Hans/verification/README.md#execution-probe) 无法建立此类对比。即使构建源自其他修订版，也须将原始检出目录和参数传递给所选工具。

开发人员或作业可通过构建为全新构建确立这两种比较方式，并在输入输出已知时复用该构建。若证据缺失，则报告不确定性。[仓库初始化](../../../../../repo/docs/05-design/zh-Hans/bootstrap.md) 涵盖特定 SDK 配方。任意 MSBuild 输入的自动发现及共享缓存管理仍属开放问题。

请使用[测试指南](../../06-acceptance/zh-Hans/tests/README.md)来运行自动化检查。

| 需要获取的证据 | 检查落实情况 |
| --- | --- |
| [ENG-001 与 ENG-002 的产出结果](../../06-acceptance/zh-Hans/verification/README.md#command-protocol) | 将有限场景输入决策方法，并将结果与独立声明的预期进行对比，包括项目路径、测试根目录、保留的发现及退出状态。 |
| [本地工作范围与故障边界](../../06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict) | 在测试中记录尝试读取的操作。若在查找期间访问项目枚举列表失败、在导出被拒绝后进行检查时失败，或读取操作跨越了被阻止的数据段，则判定为失败。 |
| [契约流程](../../06-acceptance/zh-Hans/first-version.md#command-results) | 在包含受控子节点的临时工作树中执行这两个命令。需独立检查标准输出、标准错误及退出状态，包括中断情况。 |
| [ENG-003 安装](../../06-acceptance/zh-Hans/first-version.md#eng-003) 与 [ENG-004 重用](../../06-acceptance/zh-Hans/first-version.md#eng-004) | 对比打包文件与运行文件，观察其行为，并统计在编辑和切换过程中的构建与安装次数。 |

最终助手响应 `c703d10f-a3e2-52d2-9c2f-6390b17f9144` 的第 8 节（见 [工作流导出](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)）说明了从模型状态到 C# 数据、效果及错误处理的映射。[作用域与意图](../../01-governance/zh-Hans/README.md#intent-and-constraints) 约束这些命令。
