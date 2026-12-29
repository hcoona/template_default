# 目录清单归属关系检查

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../verification/README.md) · 简体中文机器译本，请以原文为准。

[CatalogOwnership](../../../../specs/CatalogOwnership.tla) 文档介绍了针对某个稳定检出目录进行的发现、验证及查询操作。[ContextPaths](../../../../specs/ContextPaths.tla) 规定了如何将归属关系应用于路径查询。具体每种配置的预期状态数量或可能出现的违规情况，请参阅[pytest 参数](../../../../../../repo/tests/test_ownership.py)。

<a name="verified-scope-view"></a>

## 经过验证的作用域视图

[ENG-005](../scopes.md#eng-005)将[48 个测试套件](../../../../verification/ScopeViewOracle.tla)的结果与实际的 CLI 进行了对比。这些测试涵盖了不同的状态、是否选择参与测试以及三种不同的测试场景。对于那两个[阴性对照实验](../../../../tests/test_eng_cli.py)，需要让 `ExactView` 的初始状态发生异常。详情请参阅[测试套件设计](../../../05-design/zh-Hans/scopes.md)及[CLI 契约](../../../04-contracts/zh-Hans/scopes.md)。

<a name="scope-tree"></a>

## 作用域树

[ENG-006](../scopes.md#eng-006) 使用[ScopeTreeOracle](../../../../verification/ScopeTreeOracle.tla)来实现组件组的分组、嵌套结构、辅助功能的启用与否、目标受众以及参与方式的独立控制。在[CLI 对比分析](../../../../tests/test_scope_tree.py)中，该方案需要使用 32 种状态以及所有 32 种不同的输入参数。[FlattenMembers](../../../../verification/FlattenMembers.cfg)功能会用父组件组直接替代其子组件组。[CountDescendants](../../../../verification/CountDescendants.cfg)则能够让某个祖先组件组获取其所有子组件组所包含的项目列表。这两种情况在初始状态下都必须违反 `ExactRelations` 规则。这是成功完成验证后的结果，并非用于选择具体的物理布局或验证 Git 数据的完整性的规则。

<a name="guidance-oracle"></a>

## 判定器指南

[ENG-001](../../../03-requirements/zh-Hans/first-version.md#guidance)将 `Lookup` 指定为观测结果。[该测试夹具](../../../../verification/GuidanceOracle.tla)从一个组件组中选取了六个查询实例，这些查询实例可以是父查询与嵌套子查询的组合，同时这些查询实例可以单独应用本地规则或测试套件使用说明，也可以不应用这些规则或说明。在记录观测结果之前，[配置文件](../../../../verification/GuidanceOracle.cfg)会检查这些查询实例的原始责任主体以及相关的指导性规定。这些行包含了基于 1 的查询参数、两个标志位、责任主体位置、README 标识位以及有序的执行指令位置。请将这 24 行组成的输入数据与[真实的 CLI 版本](../../../../tests/test_eng_cli.py)进行对比，其中需包括通过 `docs/..` 目录进行的路径导航，以及非测试套件的 `tests-old` 文件。任何缺失或重复的行都会导致对比结果不成立。无论是反向操作建模得到的链结构，还是反向处理 C# 代码中的枚举类型，这两种操作都必然会失败。这些测试用例只是对下面列出的那些会导致失败或产生歧义的情况进行了补充，而非替代它们。

<a name="path-queries"></a>

## 路径查询

[CheckPaths](../../../../verification/CheckPaths.tla) 将 [ENG-001](../../../03-requirements/zh-Hans/first-version.md#path-boundaries) 应用于 `Checkout`、`Orders` 和 `Rules` 目录下的文件和目录。路径是由目录名和文件名组成的序列。示例中的各行分别为每个查询提供了独立的检测要求。指令所在的位置表示包含 `AGENTS.md` 文件的目录。测试根目录或测试套件的 README 文件由其对应的责任主体目录来表示。路径结构中的 `tests` 部分实际上指的是被解析后的本地测试套件，而非用于检查磁盘是否使用小写字母这一规则。`Tests` 这个名称究竟是指哪个具体的测试套件，还是指另一个不同的测试套件，这一结论需要通过观测结果来确定。[BoundaryTests](../../../../tests/Eng.Tests/BoundaryTests.cs)既测试了这两种解释方式，也检查了回复中的拼写错误。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `BlockedPaths` 会对于那些无法访问的路径，不显示任何提示信息。 | [CheckLeafOnly](../../../../verification/CheckLeafOnly.cfg)会忽略那些被阻塞的祖先节点。[DropVisited](../../../../verification/DropVisited.cfg)在简化 `..` 路径表达式时，会遗漏那些被阻塞的目录。 |
| `NearestOwner` 会检查本地的责任主体以及测试根目录。 | [SkipInvalidChild](../../../../verification/SkipInvalidChild.cfg) 会在确定边界之前忽略那些存在问题或存在争议的子节点。 |
| `InheritedGuidance` 会检查指令的执行顺序以及相应的测试套件 README 文件。 | [ReverseGuidance](../../../../verification/ReverseGuidance.cfg)优先考虑子规则；[AlwaysShowReadme](../../../../verification/AlwaysShowReadme.cfg)会在源查询中添加测试套件相关提示。 |

[配置文件](../../../../verification/CheckPaths.cfg)用于调整查询条件、子节点注册设置、本地测试套件的使用规则、目录结构或文件访问限制，以及相关说明文档和阅读指南的内容。该配置文件会将用户访问过的目录、被阻断的文件路径段以及所提供的操作指南作为观测结果进行记录，但不会对原始文件路径进行解析，也不会对文件类型进行分类。请使用[路径测试场景](../first-version.md#path-boundaries)在 CLI 中验证这些观测结果是否正确。

<a name="filesystem-observations"></a>

### 文件系统观测结果

使用一个一次性检出目录 `Orders/Rules/owner.txt`，并在其外部再设置另一个检出目录 `owner.txt`。为这两个目录中的文件设置不同的内容，然后依次用 `Orders/alias` 指向这两个目录。使用[.NET LinkTarget](https://learn.microsoft.com/en-us/dotnet/api/system.io.filesysteminfo.linktarget)检查这些别名及其对应的文件内容，最后将[绝对路径](https://learn.microsoft.com/en-us/dotnet/api/system.io.path.getfullpath)所指向的内容与实际被读取的文件内容进行比较。

在 SDK 11.0.101 中，WSL 中的目录符号链接与 Windows 上的连接点会产生相同的结果。无论是哪种方式，相对于检出目录而言，这两个路径最终都指向 `Orders/alias/owner.txt` 文件。不过，只有前者会显示该链接的目标文件；而直接读取该文件内容时，则会得到子文件的内容或外部文件的实际内容。

添加 `Orders/owner.txt`，然后比较 `Path.GetFullPath` 对于 `Orders/alias/../owner.txt`、`Orders/missing/../owner.txt` 以及普通的 `Orders/Rules/../owner.txt` 的返回结果。这两款宿主对所有这三个路径都生成了相同的结果；只有简化后的路径格式才会导致区分效果消失。在 Windows 磁盘上，通过 `orders` 来查找 `Orders` 文件是可行的，但在 WSL 文件系统中则会失败。

在 WSL 中，可以将 `Orders.csproj` 文件放在外部目录中，这样就可以将其视为一个独立的控制项。[目录清单模式](../../../../../../repo/verification/catalog/Catalog.pkl)允许将 `alias/Orders.csproj` 视为 `Orders` 项目的主要项目文件。然而，使用相对路径来指定文件位置是无法确定文件实际所在位置的。

<a name="case-collisions"></a>

## 大小写冲突

[CheckCollisions](../../../../verification/CheckCollisions.tla) 通过改变第二个组件的根节点 ID 以及第一个责任主体的类型，来检测[案例冲突](../first-version.md#case-collisions)。该[配置方案](../../../../verification/CheckCollisions.cfg)会提供与磁盘上存储的拼写内容不同的比较键值对。`UniqueClaims` 功能会同时进行验证操作，并处理所有受影响的查找请求，同时会保留第三个责任主体作为备用选项。[CompareRootSpelling](../../../../verification/CompareRootSpelling.cfg)和[CompareIdSpelling](../../../../verification/CompareIdSpelling.cfg)这两种方法都采用了精确匹配的方式，因此会遗漏一些冲突情况。实际上，根据真实路径和原生名称来构建键值对，仍然属于验收环节中需要执行的检查内容。

<a name="catalog-boundaries"></a>

## 目录清单的边界范围

[CheckBoundaries](../../../../verification/CheckBoundaries.tla)会独立于物理目录来调整所指定的组件组设置。[配置文件](../../../../verification/CheckBoundaries.cfg)则会改变组件的放置位置、路径以及发现结果。而[CLI 使用案例](../first-version.md#catalog-boundaries)则是从目录清单文件开始，按照相同的规则进行操作。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `CatalogAgreement` 用于检查成员资格、是否存在冲突的根目录，以及受影响的查找操作。 | [IgnoreMembership](../../../../verification/IgnoreMembership.cfg)允许某个组件组脱离其所属的组件组。[AllowSuiteRoots](../../../../verification/AllowSuiteRoots.cfg)允许在测试套件根目录处设置第二个责任主体。[AllowSuiteChildren](../../../../verification/AllowSuiteChildren.cfg)允许在测试套件内部再设置一个责任主体。 |
| `SuiteRoundTrip` 会检查父目录的答案、该目录及其 README 文件，同时也会查看那些存在冲突的子目录中的相关说明。 | [AdvertiseClash](../../../../verification/AdvertiseClash.cfg) 广告中宣传的测试目录存在冲突。 |

<a name="test-locations"></a>

## 测试位置

[CheckTestLocations](../../../../verification/CheckTestLocations.tla) 会独立于这些目录中的文件来检查[本地测试目录](../../../03-requirements/zh-Hans/first-version.md#test-locations)的结构。同一个 `Support.csproj` 文件既可以用来描述辅助工具，也可以明确指定一个测试项目。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `ExactLocations` 会检查直接的测试源代码位置以及变量声明的位置。 | [EveryDirectory](../../../../verification/EveryDirectory.cfg)用于推广数据目录。[RequireRunner](../../../../verification/RequireRunner.cfg)会忽略某些人工制作的测试套件。[AcceptMisplaced](../../../../verification/AcceptMisplaced.cfg)则会接受那些位置错误的测试项目。 |
| `TestVerdict` 会将验证结果与明示的声明进行对比。 | [GuessFromName](../../../../verification/GuessFromName.cfg) 将文件名视为测试声明来处理。 |
| `OrdinaryPaths` 会检查指定的文件、同级数据以及嵌套的组件。 | [HideSiblings](../../../../verification/HideSiblings.cfg) 会因为附近存在同名文件而阻止查询的执行。 |

[配置](../../../../verification/CheckTestLocations.cfg)会因位置、内容、子元素的注册状态（有效、无效或未注册）以及发现结果的不同而有所差异。该模型假定项目声明已被正确识别。请使用[放置示例](../first-version.md#test-locations)来核对实际文件的情况。

<a name="candidate-evidence"></a>

## 候选版本的证据

[CheckEvidence](../../../../verification/CheckEvidence.tla)流程始于一个已存在的文件。其[配置方案](../../../../verification/CheckEvidence.cfg)涉及注册操作以及四项观测结果。该清单必须具备可用性，同时符合原生声明的[标准要求](../../../03-requirements/zh-Hans/first-version.md#project-declarations)，并且需要拥有证明该项目实际被使用的独立证据，此外还需配置相关的共享工具。对于工作区根目录下包含导出文件的包而言，可以同时设置 `declaration` 和 `configuration` 两项内容。

该模型以有效的锁的[部署记录](../../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)作为从项目相对文件路径到记录的摘要值的映射关系。不同情况下，哪些路径包含记录会有所不同，记录的内容也可能会发生变化，甚至可能缺少其中一个或两个摘要值。位于 `tests/fixtures/` 目录下的 `.csproj` 文件不包含任何记录。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `ExactOrigin` 需要完整的路径以及两个匹配的、已知的摘要信息。 | [TrustSameContent](../../../../verification/TrustSameContent.cfg) 会接受路径不同的记录。[IgnoreDrift](../../../../verification/IgnoreDrift.cfg) 会忽略内容发生的变化。[TrustEmptyDigests](../../../../verification/TrustEmptyDigests.cfg) 会将两个无法获取的摘要视为匹配的证据。 |
| `FindingsMatchEvidence` 类在忽略注册状态的情况下对文件进行分类，并从两个方向来验证分类结果是否正确。 | [TrustFixturePath](../../../../verification/TrustFixturePath.cfg)可按目录范围排除某些候选版本；[TrustConfiguration](../../../../verification/TrustConfiguration.cfg)在配置工具的同时也会隐藏相关项目；[TrustCopiedName](../../../../verification/TrustCopiedName.cfg)会将副本中的声明视为有效证据；而[GuessFromCatalog](../../../../verification/GuessFromCatalog.cfg)在存在注册信息的情况下，也会接受那些不确定的证据。 |
| 对于那些尚未解决的问题文件，`LookupNeedsEvidence` 功能会隐藏其对应的责任主体信息。 | [ReturnUnresolved](../../../../verification/ReturnUnresolved.cfg)会在存在不确定性的情况下仍完成注册操作。 |
| `SeparateAbsence` 能够区分在完整扫描过程中存在的一个文件与另一个缺失的文件。 | [SuppressMissing](../../../../verification/SuppressMissing.cfg) 会在第一个文件无法被解析时隐藏那些缺失的文件。 |

这些检查根据观测结果来验证相应的[归属关系](../../../03-requirements/zh-Hans/first-version.md#discovery)。[原生探针](native-discovery.md)和[验收用例](../first-version.md#candidate-evidence)说明了真实文件如何为这些证据提供支持或与之产生矛盾。[APM 探针](native-discovery.md#apm)则专门用于验证原生归属关系的正确性。在完成冻结安装后，[`test_deployment_records`](../../../../tests/test_eng_cli.py)会在不包含 APM 的搜索路径中运行 CLI。它会依次检查[路径与摘要匹配](../first-version.md#deployment-records)到[`Deployments.Match`](../../../../src/Deployments.cs)。即使 Git 忽略了被修改过的文件，直接查询也能发现这些修改；通过追踪清单文件，这些被修改的文件最终会被纳入清单管理系统中。位于未记录路径上的相同软件包仍然需要进行注册。

评审者会检查测试夹具的使用情况。[MSBuild 测试](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/component-layout.md#shared-properties-and-package-versions)会针对那些不符合候选版本文件名规则的模板进行测试。

<a name="checkout-inventory"></a>

## 检出目录文件清单

[CheckInventory](../../../../verification/CheckInventory.tla)通过[CheckoutInventory](../../../../specs/CheckoutInventory.tla)为[发现模型](#declaration-discovery)提供名称以及文件观测结果。[配置设置](../../../../verification/CheckInventory.cfg)会决定名称的来源（是已记录的、新生成的还是被忽略的），以及文件证据、注册信息及覆盖范围的确定方式。还有一个专门的“删除辅助功能”用于检测是否可以报告已知缺失的情况。该模型的命名方式遵循宿主解析的规则。[InventoryTests](../../../../tests/Eng.Tests/InventoryTests.cs)会检测那些过时的 Git 拼写错误是否会导致同一个工作文件被重复记录。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `CurrentFile` 会检查候选路径下的文件内容。 | [SkipAdditions](../../../../verification/SkipAdditions.cfg)会忽略本地的项目；[SkipIgnoredClaims](../../../../verification/SkipIgnoredClaims.cfg)会遗漏那些已被明确标记为应被忽略的注册项；[TrustListing](../../../../verification/TrustListing.cfg)则会将实际上并不存在的文件误认为是存在的。 |
| `ScanCoverage` 会在枚举过程中标记出缺失文件的错误。 | [TrustExitCode](../../../../verification/TrustExitCode.cfg)会忽略那些未被检测到的目录；[SkipUnseen](../../../../verification/SkipUnseen.cfg)则会忽视那些没有观测结果、因此无法确认是否存在的路径。 |

运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_checkout.py`。[Git 探针](../../../../tests/test_checkout.py)会将子目录中的文件列表与根目录中的列表进行比较，从而区分处于待提交状态的文件名称和内容与实际正在使用的文件。权限控制及符号链接功能都是基于 POSIX 规范实现的。

在安装了 Git 2.53.0 的 WSL 环境中，当某个模式为 000 的目录隐藏了新的包时，[列出命令](../../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)会返回 0 值，并在标准错误中发出警告；此外，当该目录的父目录变为符号链接后，系统仍会继续将该路径视为可跟踪路径。[验收检查](../first-version.md#checkout-inventory)要求 CLI 能够检测到这种列举不完整的情况，并在读取数据之前先验证路径的正确性，而这些检查并不依赖于 Git 提供的具体诊断信息。

<a name="declaration-discovery"></a>

## 发现声明

[CheckDiscovery](../../../../verification/CheckDiscovery.tla)修复了与订单相关的主项目代码。该修复涉及嵌套声明、独立包、组件测试以及组件组测试的配置方式。其中，嵌套文件既可以作为辅助文件使用，也可以作为独立子项目的主体代码。在该测试套件中，有两项无效的注册请求分别来自一名参与者和一个其 ID 与组路径相匹配的组件。只有责任主体类型这一区分因素，才能将后一项请求与该组自身的注册操作区分开来。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| [ENG-002](../../../03-requirements/zh-Hans/first-version.md#discovery) · `ExactFindings` 能识别未注册的文件、存在冲突的文件、位置错误的文件以及丢失的文件。 | [AssumeMissing](../../../../verification/AssumeMissing.cfg)在进行部分扫描后会将未检测到的文件视为已删除文件。[IgnoreOwnerType](../../../../verification/IgnoreOwnerType.cfg)会将组件组 `Checkout` 与组件 `Checkout` 混淆。 |
| `AllDeclarationsAccountedFor` 会检查两个方向：每个项目都必须有且仅有一个由正确责任主体进行的注册记录；同时，每个注册记录也必须对应一个项目。 | [TrustParent](../../../../verification/TrustParent.cfg) 允许未注册的子项目被隐藏。[TreatTestsAsFixtures](../../../../verification/TreatTestsAsFixtures.cfg) 会将测试项目视为固定组件而不予处理。[RequireRegistrationForAll](../../../../verification/RequireRegistrationForAll.cfg) 则要求所有配置文件或已安装的副本都必须完成注册手续。 |
| [ENG-001](../first-version.md#project-ownership) · `ExactRegistration` 用于选择文件及其责任主体，同时判断该文件是否提供了组件 ID。 | [TrustParticipant](../../../../verification/TrustParticipant.cfg)以成员身份接受该组件组的测试套件。 |
| [本地查找](../../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge) · `LocalRegistration` 方法验证：仅观察一个文件及其相关数据，所获得的注册结果应与使用相同范围进行扫描所得到的注册结果相同。 | [RequireCleanInventory](../../../../verification/RequireCleanInventory.cfg) 会在整体扫描未完成或检测到无关缺陷时，忽略有效的注册结果。 |
| `OnlyPrimaryProjects` 用于选择用于组件 ID 解析的候选版本。 | [AllProjectsAsPrimary](../../../../verification/AllProjectsAsPrimary.cfg) 为每一个额外的项目分配了一个独立的标识符。 |

[配置文件](../../../../verification/CheckDiscovery.cfg)会影响到被检测文件、声明内容、配置信息、部署相关的证据以及扫描的完整性。该配置文件假定存在本地边界及文件分类规则，但并未规定哪些项目需要执行测试。[检出目录探针](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#probe-for-missed-registrations)与[CLI 使用场景](../first-version.md#discovery)旨在弥补这些设定与实际文件情况之间的差异。

<a name="catalog-inputs"></a>

## 目录清单输入项

[CatalogInputs](../../../../specs/CatalogInputs.tla) 将 [输出符合性检测](../../../04-contracts/zh-Hans/catalog-evaluation.md) 与 [项目检查](../../../04-contracts/zh-Hans/project-inspection.md) 连接到 [归属关系确定](#ownership-and-verification) 的 `complete` 输入环节。[CheckInputs](../../../../verification/CheckInputs.tla) 用于确认第一个主要项目是否有效，会修改第二个主要项目的状态，并添加一个辅助功能；同时它还会检查清单列表是否为空。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| 即使没有任何归属声明记录，`EmptyInventory` 函数也需要返回一个有效的结果。 | [IgnoreEvaluatorFailure](../../../../verification/IgnoreEvaluatorFailure.cfg)允许在程序退出失败后仍接受其产生的输出结果。[IgnoreDocumentBoundary](../../../../verification/IgnoreDocumentBoundary.cfg)能够接受不完整或多份文档作为输入。[TrustMalformedExport](../../../../verification/TrustMalformedExport.cfg)会跳过对模式的有效性检查。 |
| `LookupEvidence` 会检查那些责任主体所持有的主要声明是否存在差异、冲突、缺失、无效、难以理解或未被观察到的情况。 | [AssumeNoIdentity](../../../../verification/AssumeNoIdentity.cfg)认为未知的声明是无害的。[RequireEveryProject](../../../../verification/RequireEveryProject.cfg)则要求对那些与普通查询无关的辅助功能进行观测结果记录。 |
| `VerificationEvidence` 需要一个可用的结果、唯一的标识信息、一个易于阅读的辅助工具，以及一次完整的扫描过程。 | [TrustPartialScan](../../../../verification/TrustPartialScan.cfg)会在枚举完成之前允许程序继续执行。 |

[配置设置](../../../../verification/CheckInputs.cfg)会独立于主要测试结果、辅助测试结果以及扫描结果，影响评估结果的准确性、文档的完整性以及模式是否符合要求。[Pkl 测试](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)和 [.NET 探针](catalog-inputs.md)则用于对模型之外的特定内容进行观测。

<a name="ownership-and-verification"></a>

## 归属关系与验证

[CheckOwnership](../../../../verification/CheckOwnership.tla) 根据输入的 ID、测试根节点以及两个独立的信息来判断相应的注册记录是否有效。`covered` 表示上述发现结果成立；`complete` 则表示所有可能的已注册声明都已被查明。如果读取操作失败，可能会导致某些声明被隐藏，从而使相关判断结果变为错误；如果某个主项目的信息缺失或无效，那么其对应的 ID 也会显示为空值。这些因素共同决定了[查询结果](../../../03-requirements/zh-Hans/first-version.md#lookup-outcomes)的最终形态。

| 需求 | 不变量 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- | --- |
| [ENG-001 · 未完成的目录清单](../../../03-requirements/zh-Hans/first-version.md#eng-001) | `NoFalseOwner` 规定：在输入信息不完整的情况下，不允许给出肯定的答复。 | [TrustPartialCatalog](../../../../verification/TrustPartialCatalog.cfg) 假设所观察到的责任主体在全球范围内是唯一的。 |
| [ENG-002 · 未完成的目录清单](../../../03-requirements/zh-Hans/first-version.md#eng-002) | `VerificationMatchesRules` 会拒绝那些无法被验证的检出目录。 | [AcceptUnreadableCatalog](../../../../verification/AcceptUnreadableCatalog.cfg)在读取失败后会接受一组为空的观测结果。 |
| [ENG-002 · 发现](../../../03-requirements/zh-Hans/first-version.md#discovery) | `VerificationMatchesRules` 要求发现检查必须通过。 | [IgnoreDiscovery](../../../../verification/IgnoreDiscovery.cfg)会忽略发现检查失败的情况，依然接受已注册的声明。 |
| [ENG-001](../../../03-requirements/zh-Hans/first-version.md#eng-001) | `NoFalseOwner` 要求拥有一个唯一的根节点、一个已被确认的身份信息，以及针对该身份信息的一项唯一声明。 | [MatchPathAsId](../../../../verification/MatchPathAsId.cfg)在查询根节点时使用匹配到的 ID 来代替实际的注册信息。 |
| [ENG-002](../../../03-requirements/zh-Hans/first-version.md#eng-002) | `VerificationMatchesRules` 会将判定结果与注册信息以及测试数据进行比对。 | [PerRootConflicts](../../../../verification/PerRootConflicts.cfg) 会忽略在多个责任主体之间共享的 ID。[IgnoreMissingPrimary](../../../../verification/IgnoreMissingPrimary.cfg) 会接受那些主项目尚未解决冲突的情况。[RequireTests](../../../../verification/RequireTests.cfg) 会拒绝那些没有测试套件的责任主体。 |
| [成对查找](../first-version.md#eng-001) | `PairedLookups` 要求每一个责任主体都必须能够被被发现，无论是否进行了测试，即使在其他地方的验证过程中出现了问题，这一要求也同样适用。 | [HideTestRoots](../../../../verification/HideTestRoots.cfg) 会忽略某个测试套件；[RejectOnMissingPrimary](../../../../verification/RejectOnMissingPrimary.cfg) 在缺少另一个主项目时，会隐藏那些具有有效责任主体的测试套件。 |
| [本地查询结果与检出目录判定](../first-version.md#local-answer-and-checkout-verdict) | `LocalAnswer` 的生成取决于身份验证结果以及所请求的测试根路径。 | 当其他地方的发现过程失败时，[RequireCleanScan](../../../../verification/RequireCleanScan.cfg)会拒绝接受有效的答案。 |

<a name="coverage"></a>

### 覆盖范围

两个组件组可以不存在，或者其标识符尚未确定，又或者它们在不同的根目录下声称拥有 `Checkout` 或 `@example/client` 这样的名称。可选的组件组 `Checkout` 可以与某个组件共享名称，但它们的根目录不能相同。测试位置、身份证据（`complete`）以及发现结果（`covered`）可以是相互独立的。

测试根目录表示一个被认可的测试套件存放位置。位于责任主体之外的名为 `tests` 的目录本身并不能说明其具有这样的属性。[组件组模型](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#groups)涵盖了直接成员关系及相关参与者；而[路径模型](#path-queries)则为这种归属关系判断提供了一条判定标准。对于原生名称的解析、副本的识别、读取故障的处理以及具体诊断信息的报告，仍需进行[验收检查](../first-version.md)。[修订版本对比](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#catalog-review)属于另一项独立的评审活动。[ENG-003](../first-version.md#eng-003)要求在实际安装环境中对相关工具进行观测。

<a name="command-protocol"></a>

## 命令协议

[CheckProtocol](../../../../verification/CheckProtocol.tla)将[L5 交互过程](../../../02-architecture/zh-Hans/command-protocol.md)与针对每种情况直接得出的预期结果进行对比。这些检查条款规定了与协议无关的、必须输出的观测结果内容。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `NoEarlyResult` 会等待导出观测结果以及完成所有必要的检查步骤。 | [TrustDocument](../../../../verification/TrustDocument.cfg) 将评估者退出所需步骤这一环节遗漏了。 |
| 在成功导出后，`ScopedWork` 会将检查范围限制在所选命令范围内。 | [ScanDuringLookup](../../../../verification/ScanDuringLookup.cfg)功能用于在本地查询时请求检测目录中的清单信息。 |
| `ExactReply` 会根据具体情况检查归属关系、项目详细信息、对应的测试套件、验证结果、状态以及执行结果。 | [AcceptEnclosingOwner](../../../../verification/AcceptEnclosingOwner.cfg) 为未注册的文件指定一个责任主体。[PromoteHelper](../../../../verification/PromoteHelper.cfg) 将另一个项目标记为主项目。[IgnorePlacement](../../../../verification/IgnorePlacement.cfg) 省略明确的测试位置设置。 |
| `Refines` 功能允许系统以一种直观的方式呈现预期的回复结果。 | [RepeatOutput](../../../../verification/RepeatOutput.cfg) 会生成第二个结果。 |
| `Completion` 模块会在所假设的公平性条件下检查各项工作的进展情况。 | [Stall](../../../../verification/Stall.cfg) 会导致请求永远处于待处理状态，而不会返回任何错误结果。TLC 必须找到一个能够证明这种行为错误的反例。 |

[该配置文件](../../../../verification/CheckProtocol.cfg)将每种命令和查询类型与导出结果相对应，这些结果包括清单、目录证据以及扫描结果。如果导出请求被拒绝，系统会在进行检查之前立即终止当前操作。

[CheckLocal](../../../../verification/CheckLocal.tla)会根据不同的组件组及测试套件证据，使用可读或不可读的形式来表示竞争性主选项。对于已部署的清单和普通副本，其独立使用方式也各不相同。[配置文件](../../../../verification/CheckLocal.cfg)还会在名为 `Checkout` 的组件组和成员下查询 `tests/Unit.csproj`。而[AlwaysComponent](../../../../verification/AlwaysComponent.cfg)则不考虑组件组的类型。[OnlyManifests](../../../../verification/OnlyManifests.cfg)会丢失普通文件对应的[部署证据](../first-version.md#deployment-records)；[IgnoreReadError](../../../../verification/IgnoreReadError.cfg)会将无法读取的路由视为被禁止的路由；[SkipMissingSuite](../../../../verification/SkipMissingSuite.cfg)在父测试树缺失时会忽略存在冲突的子测试用例。这些行为显然都违反了 `ExactReply` 规则。

该模型假设观测结果是固定的，并据此验证其语义正确性。[路径查询](#path-queries)内容会单独进行验证；[流程场景](../first-version.md#catalog-evaluation)则涵盖了实际的输入/输出操作、文档边界界定以及诊断信息的相关处理。

<a name="command-results"></a>

## 命令执行结果

[CommandResults](../../../../specs/CommandResults.tla) 将已确定的答案以及[发现报告](#declaration-discovery)与[结果](../../../04-contracts/zh-Hans/command-results.md)相对应起来。[CheckResults](../../../../verification/CheckResults.tla)则会根据目录清单、查询条件、本地环境、扫描完整性以及其他无关因素来调整处理结果。可选的测试目录以及未包含任何项目的已注册组件组，这些元素都有可能存在、不存在、被禁止使用、无法读取或未被检测到。[常规配置](../../../../verification/CheckResults.cfg)用于检测可用的测试套件，而[无效且未知的路径](../../../04-contracts/zh-Hans/checkout-access.md#directory-evidence)则与 `DirectoryEvidence` 一起用于进行具体的检测工作。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `LocalResult` 用于保存已确定的本地答案，并区分那些尚未完成的答案。 | [DropPartial](../../../../verification/DropPartial.cfg) 会忽略已识别的责任主体；[HideGap](../../../../verification/HideGap.cfg) 会隐藏缺失的上下文信息；[DemandOwner](../../../../verification/DemandOwner.cfg) 会拒绝任何有效的非责任主体角色；[GateLookup](../../../../verification/GateLookup.cfg) 则要求进行彻底扫描才能获得本地答案。 |
| `WholeResult` 能区分那些缺失的、被禁止访问的以及无法读取的目录。 | [AcceptLinkedSuite](../../../../verification/AcceptLinkedSuite.cfg) 和 [HideDirectoryGap](../../../../verification/HideDirectoryGap.cfg) 会将链接错误或读取错误误认为是测试套件缺失。而 [AssumeGroupRoot](../../../../verification/AssumeGroupRoot.cfg) 则会虚构出一个不存在的目录。 |
| 即使存在已知的违规行为，`WholeResult` 报告仍然会显示相关差距。 | [PreferDefect](../../../../verification/PreferDefect.cfg)会在证据不完整的情况下直接作出拒绝决定。 |
| `RetainFindings` 会在部分枚举过程中生成报告文件，而在导出操作失败时则会阻止该报告文件的生成。 | [DiscardPartial](../../../../verification/DiscardPartial.cfg) 会在扫描间隔期间丢失已检测到的结果。 |
| `ProcessExit` 仅允许在任务完成且结果成功的情况下返回零值以表示退出。 | [PassIncomplete](../../../../verification/PassIncomplete.cfg) 表示结果尚未完成，但仍被视为成功。 |

这些案例涉及路径、角色及相关观测结果的处理。在数据序列化之前，它们会验证相应的处理结果。请使用[CLI 案例](../first-version.md#command-results)来测试 JSON 数据、诊断信息、数据流分离机制以及实际的退出码。

<a name="impact-and-planning"></a>

## 影响分析与规划

[ImpactOracle](../../../../verification/ImpactOracle.tla) 在七个责任主体、十一次编辑操作以及三种先前的观测结果背景下对 [ENG-009](../planning.md#eng-009) 进行了检查。[比较](../../../../tests/test_impact.py) 则涉及全部 33 个答案。[模型](../../../../specs/ChangeImpact.tla) 重新使用了追踪引用、封装结构以及 [ID 对比](../../../../../../repo/specs/CatalogReview.tla)。而 [省略关联关系](../../../../verification/SkipRelations.cfg)、[信任一个曾经失败过的人或事物](../../../../verification/TrustPrior.cfg) 和 [仅选择受影响的根节点](../../../../verification/OnlyAffected.cfg) 都违反了 `ExactPlan` 的规定。[PlanConsumers](../../../../verification/PlanConsumers.cfg)会将该计划添加到一次构建完成的交接环节中（涉及 1,878 种状态），而不会替换那些较简单的案例。该模型假定观察到的路径、角色及各项声明都是符合预期的。然而，在实际执行过程中，可能会遇到格式错误的 Git 输入数据、实际的修订版本差异、不同的安装环境，以及那些不符合上述假设的[执行尝试方式](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#verification-planning)。

<a name="trace-qualification"></a>

## 追溯关系核验

[TraceOracle](../../../../verification/TraceOracle.tla)在六个作用域中，使用相同的本地 ID 来执行[ENG-008](../trace.md#eng-008)操作。共有八种测试套件选择、四种链接方式以及五种请求类型（包括一种辅助链接方式），这些组合产生了 160 种状态，其中 70 种状态被认定为有效结果。[回放](../../../../tests/test_trace.py)则通过真实的 Git 系统、Pkl 文件、声明适配器以及 CLI 来执行相关操作。`ExactTrace` 不接受[空字符串 ID](../../../../verification/UnqualifiedId.cfg)、[自行制定的规则](../../../../verification/AcceptProposal.cfg)、[借用的测试套件](../../../../verification/BorrowPeer.cfg)、[无关的指导文档](../../../../verification/InheritParticipants.cfg)以及[缺失的反向引用信息](../../../../verification/DropReverse.cfg)。该模型假定所有文件观测结果都是完整的。[原生测试套件](../../../../tests/Eng.Tests/TraceTests.cs)会分别处理不完整或失败的过程输入数据。

<a name="one-job-build"></a>

## 一次作业构建

[CheckJobTool](../../../../verification/CheckJobTool.tla)会将[ENG-004](../first-version.md#eng-004)应用于单次执行尝试中的所有工作进程。`Prepare` 阶段用于确定构建结果是否合格。每个 `Observe` 步骤都会使用 `SelectBuild` 和 `MayAnswer` 函数，来检测某个工作进程的路径及所携带的数据是否符合要求。只有当两次观测结果都符合条件时，该构建结果才会被认定为合格，从而允许所有使用方进行后续操作。缺失的工作进程将无法获得执行授权。即使构建过程留下了相关文件，也仍需检查这些失败案例。这两种观测结果可以以任意顺序出现。这 78 种状态涵盖了三种构建结果，每种结果都对应一个构建前的状态，以及 25 组“待处理”、“匹配成功”、“状态已改变”、“位置已调整”或“缺失”的观测结果。[TraceConsumers](../../../../verification/TraceConsumers.cfg)会在工作进程测试套件之前添加整个作业的追踪使用方信息。它的 378 个状态包含了所有的观测结果顺序，而不仅仅是驱动程序的顺序，并且这些状态仍然遵循相同的三个不变量规则。

[重新构建操作](../../../../verification/RebuildForWorker.cfg)违反了 `OneBuild` 规则；[在数据包内容发生变化后仍使用相同的路径](../../../../verification/TrustJobPath.cfg)则违背了 `ExactHandoff` 原则。对于[CI-002](../../../../../../repo/docs/06-acceptance/zh-Hans/ci.md#ci-002)而言，`ExactExit` 机制能够区分失败进程与那些因输出结果不可用而实际上已经成功的进程；而[忽略后一种情况导致的退出结果](../../../../verification/ForgetBuildExit.cfg)显然违反了这一不变量规则。退出状态是由构建结果决定的，因此记录构建结果并不会改变状态计数。在准备阶段之前，没有任何代码会被记录下来。这些都属于有界安全性检查。该模型假设在每次使用过程中，检出目录都是稳定的，且私有存储环境也是可信的；但它无法证明构建过程的完整性、构建结果的确定性，也无法验证预安装的可执行文件是否与预期相符。详情请参阅[CI 交接测试](../../../../../../repo/tests/test_ci.py)。

<a name="checkout-execution"></a>

## 检出目录执行

[CheckoutExecution](../../../../specs/CheckoutExecution.tla)将用于检查是否可重用工具以及这些工具所读取文件的[ENG-004](../../../03-requirements/zh-Hans/first-version.md#eng-004)操作分隔开来。[CheckExecution](../../../../verification/CheckExecution.tla)通过规则和依赖关系来表示有效的 CLI 输入。两次提交可能需要相同的工具，而在一次提交中进行的两次编辑则可能分别需要不同的工具。

| 属性 | 故意设置的错误，检查系统必须能够发现它们。 |
| --- | --- |
| `ExactBuild` 允许使用任何可用的匹配工具。 | [RequireRevision](../../../../verification/RequireRevision.cfg) 和 [RequireWorktree](../../../../verification/RequireWorktree.cfg) 禁止在不同提交或工作树之间重复使用这些资源。[RequireLocal](../../../../verification/RequireLocal.cfg) 会拒绝任何尝试使用这些资源的操作。 |
| `ExactBuild` 会拒绝处理那些输入数据不匹配或未知的情况。 | [ReuseDirty](../../../../verification/ReuseDirty.cfg) 将不同的未提交修改视为等同。 [IgnoreDependency](../../../../verification/IgnoreDependency.cfg) 忽视了依赖关系的变化。 [TrustUnknown](../../../../verification/TrustUnknown.cfg) 在没有证据的情况下就认定两者匹配。 |
| `ExactBuild` 要求构建过程必须成功完成，并且必须生成可用的构建结果。 | [FallBackToInstalled](../../../../verification/FallBackToInstalled.cfg)在失败后会重新执行安装操作。[AssumeOutput](../../../../verification/AssumeOutput.cfg)则仅依赖退出码来判断结果。 |
| `OneCheckout` 要求所选的可执行文件能够读取指定的检出目录内容。 | [IgnoreWorktree](../../../../verification/IgnoreWorktree.cfg)、[IgnoreRevision](../../../../verification/IgnoreRevision.cfg)和[MixCheckouts](../../../../verification/MixCheckouts.cfg)会从其他地方接收文件。[TrustPath](../../../../verification/TrustPath.cfg)则可以接受不同的可执行文件。 |

[配置文件](../../../../verification/CheckExecution.cfg)能够独立地调整所需的检出目录、构建来源以及实际的检出结果。该配置文件会对比不同的工作树、修订版本以及本地所做的修改，包括对业务代码、注册信息以及依赖关系的更改。因此，构建状态、产物的类型以及构建结果也会相应地产生差异。

该模型假定所使用的证据是准确的，且检出目录是稳定的。它仅用于判断哪些可执行文件是可以使用的，并不负责发现构建输入信息、统计构建次数，也不涉及[归属关系](#catalog-inputs)的确定。

<a name="execution-probe"></a>

### 执行探针

运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_eng_delivery.py`。这些[测试](../../../../tests/test_eng_delivery.py)会使用本地的包源以及临时的 Git 工作树来进行执行。`eng` 的初始安装内容直接来自检出目录。经过编辑的生产者使用了一个[工作副本](../../../../../../repo/tests/worktrees.py)，其中包含了嵌套的源代码文件、共享的构建配置以及那些未被忽略的新增内容。该副本去掉了原始输入文件、被忽略的构建输出结果以及 Git 元数据；同时，对于那些依赖于这些原始输入文件的构建过程，该副本也无法确保它们能够正常进行。

`test_installed_eng` 用于将已安装的 CLI 库与相应软件包进行对比。这两个命令在发生注册变更时都会使用相同的安装版本，在一次提交操作中则会涉及两个工作树。如果在某个工作树中修改了目录清单，那么这种更改只会影响该工作树本身。

对于某个控件而言，Python 中的名称 `Order.Tools` 与 Node.js 中的一个组件 `order-tools` 发生了冲突。这两种命令都会返回 `identity-conflict` 作为结果。对[Python 规范化处理](../../../../src/ProjectInspector.cs)进行未提交的修改并不会改变其源代码大小或修改时间。而当使用相同版本进行第二次安装时，系统会返回 `order_tools`，并且该修改能够通过验证。在恢复原始规则后，首次安装时这两个命令仍然会报告存在冲突。而这个被修改过的规则仅存在于测试检出目录中。

其他测试使用了临时工具来揭示那些[CLI 结果](../../../04-contracts/zh-Hans/command-results.md)中未提及的执行细节。

- `test_installed_reader_across_commits` 会安装[一个读取器](../../../../tests/fixtures/ReadCatalog.cs.in)，并将该 SDK 命令从系统的搜索路径中移除。两个参数列表必须始终生成相同的模块 ID。该读取器会在每次运行时执行[类型化导出操作](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)；添加一个 Orders 项目时，已导出的键值对不会发生任何变化；而注册该项目后，则会新增一个键值对。重新切换回原来的工作树会删除这些更改。本地所做的编辑以及评估失败仅会影响当前工作树中的内容。
- `test_checkout_with_an_older_installation` 会使得 A 仍然存在于搜索路径中。因此，必须使用版本为 `0.1.0` 的独立安装版本来运行未提交的 B，确保其文件大小和修改时间与 A 相同。探针会报告程序的执行路径，需要将其字节内容与每个已安装版本中对应包内的 `Probe.dll` 文件进行比较。A 必须保持可用的状态；如果出现编译错误，构建过程必须立即停止。
- `test_revision_and_worktree_selection` 会重新使用在独立候选版本上进行的构建结果。由于两个工作树中的本地规则配置不同，因此需要得到不同的测试结果；而返回到第一个工作树后，则会再次使用之前进行的构建结果。

在另一个使用 SDK 11.0.101 的 WSL 环境中，[`dotnet run`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-run) 首先进行了构建。在对代码进行相同规模的修改并恢复修改时间后，无论是正常运行还是使用 `--no-cache` 进行构建，结果都仍然是 A。重新使用之前的产物目录也会得到 A；而使用新的产物目录则会产生 B。该测试要求每次构建都必须得到正确的结果，而不能依赖于该 SDK 的异常行为。

要使用 SDK 11.0.101 在 WSL 中检查启动程序的身份，可将同一工具的 `1.0.0` 版本构建版本分别安装到两个空的目录中。只需修改其中一个 C# 源文件即可。在包含 TOML 和 YAML 依赖项的测试环境中，这两个 `eng` 启动程序的 SHA-256 哈希值完全相同。已安装的 `eng.dll` 文件存在差异，因此每次运行时都会显示相应直接构建版本的模块 ID。上述自动化检查会忽略 SDK 生成启动程序的方式，直接对比这些程序集。

这些交付探针会明确选择可执行文件。如需自动选择方式，请参阅[仓库判定器与启动程序测试](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#checkout-bootstrap)。[CI 交接过程](#one-job-build)具有独立的生命周期。

## 从仓库根目录运行

运行[归属关系检查](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#run-from-the-repository-root)。要查看某个反例，请从 `scopes/eng/verification/` 目录执行以下命令。

```sh
mise exec -- java -XX:+UseParallelGC -DTLA-Library=../specs \
    -cp "$(mise where github:tlaplus/tlaplus)/tla2tools.jar" tlc2.TLC \
    -config MatchPathAsId.cfg CheckOwnership.tla
```

<a name="worker-batches"></a>

## 工作进程批次

[WorkerBatch](../../../../specs/WorkerBatch.tla)扩展了仓库中的[交接](../../../../../../repo/specs/WorkerHandoff.tla)功能。[判定器](../../../../verification/WorkerOracle.tla)在 12 种场景下（共 876 种状态）探讨了三种分配方式，并在这些方式中实现了弱公平性进展。其中包含了五种局部步骤，这些步骤分别用于抽象集合、收集证据、结束会话、完成操作系统相关操作以及清理数据流，同时也会记录观察到的损失情况。将已记录的失败案例、存在的差距以及完成情况与[工作进程案例](../../../../tests/test_execution.py)进行对比。真正的适配器即便没有独立的执行通道，也能完成规模较小的任务批次；或者单独执行某个独立的项目。这两种情况都不会增加并发处理的能力。

IgnoreInvocation、SkipFinish 和 PublishFirstWorker 这三个选项必然违反 ExactBatch 规则。而 RaceConsumers 和 RaceIndependent 则违反了 Isolation 规则：必须确保所有第一波作业都完成，而不仅仅是第一个工具使用方完成的作业。[ExecutionConsumers](../../../../verification/ExecutionConsumers.cfg)除了会按照计划执行作业、进行跟踪记录外，还会通过共享调度或独立调度的方式直接执行[作业工具](../../../../verification/CheckJobTool.tla)，同时还会涉及另外两个原始使用方(46,878 种状态)。这些限制条件并不能用来预测作业的实际执行时间。

<a name="model-enrollment"></a>

## 模型注册

[EnrollmentOracle](../../../../verification/EnrollmentOracle.tla)根据[ModelEnrollment](../../../../specs/ModelEnrollment.tla)收到的 13 份请求，对 381 个家庭的情况进行了核查。普通独立家庭仍被纳入处理批次中；此外，还对其中一户获得批准的家庭和一户未获批准的家庭进行了进一步处理。在任何流程开始之前，就必须驳回那些不合格的提案。准入后检查相同的隔离与公平完成条件，涵盖失败和分区在后期发生变化的情况。将观测到的 [CLI 结果](../../../../tests/test_enrollment.py)与每个终态比较。TrustNewFamily、AnyApproved、StaleEnrollment 和 ChangePartition 都必须违反 NoEarlyLaunch。该模型抽象出了检出目录验证、测试夹具识别以及私有执行过程等环节。但它既无法预测相关成本，也无法在缺乏相应依据的情况下验证测试代码是否会产生副作用。

<a name="second-wave"></a>

## 第二波浪潮

[CompanionOracle](../../../../verification/CompanionOracle.tla)使用第二个非 CLI 插槽实例化了相同的门控机制和工作进程协议。可以测试这两组组合（共 1,173 种状态，包括 6 种拒绝情况和 9 种通过情况）。随后再检查 `Isolation`、`ExactPair`，以及整个流程的最终完成情况。`Emit` 记录可达的并发分派，以及终态的失败和缺口掩码，顺序为 repository、independent、models、companion。与[实际进程](../../../../tests/test_companion.py)核对，不能只看合并后的退出状态。ForgetWave、RaceCompanion 和 CloseBeforeDrain 必须违反 Isolation，PublishWithoutPeer 必须违反 ExactPair。

[CompanionVerdict](../../../../verification/CompanionVerdict.tla)采用了相同的[执行尝试协议](../../../../specs/AttemptVerdict.tla)，并针对三种模型情况进行了测试。最终得到了四种不同的测试结果（涵盖了 1,544 种状态），其中包括一种缺少伴随输出的测试结果，以及在同一执行尝试过程中出现的有序失败情况。其中，“LoseCompanionExit”这一案例违反了“ExactExits”规则。这些测试案例补充了上述三种示例；不过，它们并不能证明相关测试框架具备安全性。

<a name="node-steps"></a>

## Node 步骤

[NodeStep](../../../../specs/NodeStep.tla)重新使用了[交接相关术语](../../../../../../repo/specs/WorkerHandoff.tla)。[NodeOracle](../../../../verification/NodeOracle.tla)研究了单步处理过程中三种通道（退出、标准输出和标准错误）以及输入、处理过程和输出之间的 17 种组合方式，共涵盖了 148 种状态。而[原生命令探测机制](../../../../tests/test_node_execution.py)则将这些结果与实际执行情况进行了对比分析。TrustRuntime、TrustNodeList、ExitFirst 和 AnyOutput 都必须违反 ExactStep。[NodeConsumers](../../../../verification/NodeConsumers.cfg) 在作业工具模型中增加了一次有代表性的成员任务分派（234,378 个状态），没有限定脚本数量。请检查真实作业中的每一次使用。

<a name="dotnet-targets"></a>

## Dotnet 目标

[DotnetTarget](../../../../specs/DotnetTarget.tla) 将发现和执行绑定到同一次内部构建。[DotnetOracle](../../../../verification/DotnetOracle.tla) 探索 21 个涉及输入、槽位和完成情况的场景（120 个状态）。在 [CLI](../../../../tests/test_dotnet_execution.py) 处比较启动、失败和回执闭合情况。IgnoreTarget、ReuseResult 和 CloseOnExit 违反 ExactTarget。[DotnetConsumers](../../../../verification/DotnetConsumers.cfg)为作业-工具模型添加了一个代表性的目标（共 1,171,878 种状态）。实际上，真实的目标并不受该模型的限制。

<a name="assessment"></a>

## 评估

[AttemptVerdict](../../../../specs/AttemptVerdict.tla)在当前请求中使用了该仓库的[CIProtocol](../../../../../../repo/specs/CIProtocol.tla)。[AssessmentOracle](../../../../verification/AssessmentOracle.tla)分析了 19 种场景下的 2,534 种状态。请将[CLI 观测结果](../../../../tests/test_assessment.py)中关于作用域、成功情况、失败原因以及存在的差距与导出的结果进行对比。其中，AssumeScope、ForgetPartial、MissExit、TrustExtras 和 LateAttempt 这些行为均违反了 ExactVerdict 的规定。[调用方](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#assessment-handoff)会在之前的使用方完成作业后，对最终的作业工具及发布结果进行评估；评估过程不会与这些使用方的操作同时进行。

<a name="completion-feedback"></a>

## 完成反馈

[CompletionOracle](../../../../verification/CompletionOracle.tla) 在 58 种不同的状态下观测了[相关性契约](../../../04-contracts/zh-Hans/completion.md)：其中 18 种配置允许在执行尝试前进行后续编辑或重新执行尝试，这些配置共产生了 20 组观测结果。在公平性条件较弱的情况下，为了确保读取操作的终止，需要使用 `Eventually` 和 `ExactStatus` 这两个机制。将旧的执行尝试视为当前的尝试结果，忽略检出目录中的差异，仅依赖退出状态或借用其他报告的评审结果，这种行为违反了 `ExactStatus` 规则（包括 `AdoptRetry`、`TrustSource`、`TrustJobExit` 和 `BorrowReview` 等选项）。

将[实际状态](../../../../tests/test_completion.py)与终端元组进行对比。这种对比仅是对现有证据进行的有限范围观测，并不代表对新工作的评估或审批结果的确认。应分别测试文件系统错误和传输错误。关于交付截止时间，请参考[宿主反馈](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#agent-completion)。
