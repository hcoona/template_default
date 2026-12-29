# 项目总表归属关系检查

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../verification/README.md) · [术语表](../../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[CatalogOwnership](../../../../specs/CatalogOwnership.tla) 部分介绍了针对某个稳定检出目录进行的发现、验证及查询操作。[ContextPaths](../../../../specs/ContextPaths.tla) 则将归属关系应用于路径查询。具体每种配置的预期状态数量或违规情况，请参阅[pytest 参数](../../../../../../repo/tests/test_ownership.py)。

<a name="verified-scope-view"></a>

## 已验证的作用域视图

[ENG-005](../scopes.md#eng-005) 将 [48 个投影](../../../../verification/ScopeViewOracle.tla) 与实际 CLI 进行对比。这些用例涵盖不同的状态、可选加入机制以及三个直接测试套件。对于两个 [阴性对照](../../../../tests/test_eng_cli.py)，要求初始状态违反 `ExactView`。请参阅 [投影设计](../../../05-design/zh-Hans/scopes.md) 和 [CLI 契约](../../../04-contracts/zh-Hans/scopes.md)。

<a name="scope-tree"></a>

## 作用域树

[ENG-006](../scopes.md#eng-006)利用[ScopeTreeOracle](../../../../verification/ScopeTreeOracle.tla)来实现组件组的灵活分组、嵌套结构、辅助功能的启用与否，以及受众范围和参与方式的多样化配置。在[CLI 对比分析](../../../../tests/test_scope_tree.py)中，这些配置需要涵盖 32 种状态及所有 32 种不同的输入组合。[FlattenMembers](../../../../verification/FlattenMembers.cfg)功能会用父组件组直接替代其下的子组件组，而[CountDescendants](../../../../verification/CountDescendants.cfg)功能则会将某个祖先组件组的所有子项目归入该祖先组件组。在初始状态下，这两种功能都必须违反 `ExactRelations` 规则。这种设计属于验证通过后的结果呈现方式，并非用于选择具体的物理布局结构或验证 Git 数据的完整性。

<a name="guidance-oracle"></a>

## Guidance oracle 判定器

[ENG-001](../../../03-requirements/zh-Hans/first-version.md#guidance) 将 `Lookup` 命名为观测结果。[测试夹具](../../../../verification/GuidanceOracle.tla) 从组件组中选取六个查询，涵盖父级、嵌套子级及本地规则，并独立处理测试套件 README 的存缺情况。[配置](../../../../verification/GuidanceOracle.cfg) 在记录观测结果前，需核对原始责任主体与指导规范。行数据编码了基于 1 的查询序号、两个标志位、责任主体位置、README 位标记及有序指令位置。需将完整的 24 行输入产物与 [真实 CLI](../../../../tests/test_eng_cli.py) 进行比对，包括经过 `docs/..` 的路径跳转及非套件目录 `tests-old` 的情况。缺失或重复的行无法满足比对要求。无论反转建模链还是 C# 祖先枚举，均必须失败。这些快照是对下方故意设置的失败与歧义案例的补充，而非替代。

<a name="path-queries"></a>

## 路径查询

[CheckPaths](../../../../verification/CheckPaths.tla) 将 [ENG-001](../../../03-requirements/zh-Hans/first-version.md#path-boundaries) 应用于 `Checkout`、`Orders` 和 `Rules` 下的文件与目录。路径由目录名和文件名构成的序列组成。示例行数据为每种查询提供独立的预期结果。指令位置指代包含 `AGENTS.md` 的目录。测试根目录或测试套件 README 由其责任主体目录表示。路径中的 `tests` 片段及放置模型指代解析后的本地测试套件，而非检测磁盘是否使用小写字母的规则。`Tests` 指代该测试套件还是独立的同级目录，属于主机观测结果。[BoundaryTests](../../../../tests/Eng.Tests/BoundaryTests.cs) 涵盖这两种解释并校验回复中的拼写。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `BlockedPaths` 针对不可用路径保留答案。 | [CheckLeafOnly](../../../../verification/CheckLeafOnly.cfg) 会忽略被阻塞的祖先节点；[DropVisited](../../../../verification/DropVisited.cfg) 在简化 `..` 时可能遗漏被阻塞的目录。 |
| `NearestOwner` 检查本地责任主体及测试根目录。 | [SkipInvalidChild](../../../../verification/SkipInvalidChild.cfg) 在定位边界前舍弃损坏或有争议的子节点。 |
| `InheritedGuidance` 检查指令顺序及适用的测试套件 README。 | [ReverseGuidance](../../../../verification/ReverseGuidance.cfg) 将子规则置于首位；[AlwaysShowReadme](../../../../verification/AlwaysShowReadme.cfg) 在源查询中附加测试套件指导信息。 |

[配置文件](../../../../verification/CheckPaths.cfg) 可调整查询内容、子节点注册、本地测试套件、目录或叶节点阻塞、指令及 README。它将已访问目录、被阻塞路径段及人工指导作为观测结果，但不解析原始路径或分类文件。请使用 [路径测试场景](../first-version.md#path-boundaries) 通过 CLI 验证这些观测结果。

<a name="filesystem-observations"></a>

### 文件系统观测结果

使用带 `Orders/Rules/owner.txt` 的临时检出目录和一个位于检出目录之外的第二个 `owner.txt` 文件，并赋予它们不同的内容。依次将 `Orders/alias` 指向每个包含目录，使用 [.NET LinkTarget](https://learn.microsoft.com/en-us/dotnet/api/system.io.filesysteminfo.linktarget) 检查别名及其叶节点，并将 [绝对路径](https://learn.microsoft.com/en-us/dotnet/api/system.io.path.getfullpath) 与实际读取的文件进行比较。

在 SDK 11.0.101 版本中，WSL 中的目录符号链接与 Windows 上的连接点产生了相同的结果。相对于检出目录，两个叶节点路径均读取为 `Orders/alias/owner.txt`。仅目录报告了链接目标；读取叶节点时返回的是子文件或外部文件的内容。

添加 `Orders/owner.txt`，并比较 `Path.GetFullPath` 对 `Orders/alias/../owner.txt` 和 `Orders/missing/../owner.txt` 的结果与普通 `Orders/Rules/../owner.txt` 的结果。两台主机对所有三个输入均生成了相同的路径；仅凭简化后的路径无法区分差异。在 Windows 卷上查找 `orders` 以获取 `Orders` 的信息成功，但在 WSL 文件系统中失败。

在 WSL 中，作为独立的对照测试，将 `Orders.csproj` 置于外部目录。[项目总表模式](../../../../../../repo/verification/catalog/Catalog.pkl) 接受 `alias/Orders.csproj` 作为 `Orders` 的主项目。渲染相对字符串无法确定文件所在位置。

<a name="case-collisions"></a>

## 案例冲突

[CheckCollisions](../../../../verification/CheckCollisions.tla) 通过变更第二个组件的根路径和 ID，以及第一个责任主体的类型，来检查[案例冲突](../first-version.md#case-collisions)。[配置](../../../../verification/CheckCollisions.cfg) 提供的比较键与磁盘上的拼写不同。`UniqueClaims` 验证这两种比较方式，并保留第三个责任主体可用。[CompareRootSpelling](../../../../verification/CompareRootSpelling.cfg) 和 [CompareIdSpelling](../../../../verification/CompareIdSpelling.cfg) 均使用精确比较，但会遗漏冲突。基于真实路径和原生名称构建键值对，仍属于验收检查。

<a name="catalog-boundaries"></a>

## 项目总表的边界

[CheckBoundaries](../../../../verification/CheckBoundaries.tla) 独立于物理目录变更声明的组件组。[配置](../../../../verification/CheckBoundaries.cfg) 变更放置位置、路径及发现判定。[CLI 用例](../first-version.md#catalog-boundaries) 从项目总表文件开始，检查相同的规则。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `CatalogAgreement` 检查成员资格、冲突的根以及受影响的查找。 | [IgnoreMembership](../../../../verification/IgnoreMembership.cfg) 允许子组件脱离其组件组。[AllowSuiteRoots](../../../../verification/AllowSuiteRoots.cfg) 允许在测试根处存在第二个责任主体。[AllowSuiteChildren](../../../../verification/AllowSuiteChildren.cfg) 允许在套件深处存在一个责任主体。 |
| `SuiteRoundTrip` 检查父目录的响应、该目录及其 README，包括冲突子组件之外的指导信息。 | [AdvertiseClash](../../../../verification/AdvertiseClash.cfg) 通告一个存在冲突的测试目录。 |

<a name="test-locations"></a>

## 测试位置

[CheckTestLocations](../../../../verification/CheckTestLocations.tla) 独立于其内部文件内容，对 [本地测试根目录](../../../03-requirements/zh-Hans/first-version.md#test-locations) 进行检查。同一个 `Support.csproj` 文件既可以描述辅助工具，也可以显式声明为测试项目。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `ExactLocations` 检查直接的测试根目录及声明查找。 | [EveryDirectory](../../../../verification/EveryDirectory.cfg) 提升数据目录。[RequireRunner](../../../../verification/RequireRunner.cfg) 遗漏手动测试套件。[AcceptMisplaced](../../../../verification/AcceptMisplaced.cfg) 接受位置错误的测试项目。 |
| `TestVerdict` 将验证结果与显式声明进行对比。 | [GuessFromName](../../../../verification/GuessFromName.cfg) 将文件名视为测试声明。 |
| `OrdinaryPaths` 检查指定文件、同级数据及嵌套组件。 | [HideSiblings](../../../../verification/HideSiblings.cfg) 因邻近文件名而阻止查询。 |

[配置](../../../../verification/CheckTestLocations.cfg) 的变化会影响位置、内容、子项注册状态（有效、无效或缺失）以及发现结果。该模型假定项目声明已被识别。请使用 [放置用例](../first-version.md#test-locations) 检查实际文件。

<a name="candidate-evidence"></a>

## 候选证据

[CheckEvidence](../../../../verification/CheckEvidence.tla) 始于一个已存在的文件。其[配置](../../../../verification/CheckEvidence.cfg)涉及注册及四项观测结果。声明文件需具备可用性，符合原生声明的[标准](../../../03-requirements/zh-Hans/first-version.md#project-declarations)，拥有证明项目使用的独立证据，并配置共享工具。若包在工作区根目录提供导出，可同时设置 `declaration` 和 `configuration`。

模型以有效锁定的 [部署记录](../../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures) 为映射，将项目相对文件路径与记录的摘要关联。用例差异在于记录路径、内容变更或丢失一个/两个摘要。`tests/fixtures/` 下的 `.csproj` 无记录。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `ExactOrigin` 要求精确路径及两个匹配的已知摘要。 | [TrustSameContent](../../../../verification/TrustSameContent.cfg) 接受不同路径的记录；[IgnoreDrift](../../../../verification/IgnoreDrift.cfg) 忽略内容变更；[TrustEmptyDigests](../../../../verification/TrustEmptyDigests.cfg) 将两个缺失的摘要视为匹配证明。 |
| `FindingsMatchEvidence` 独立于注册对文件分类，并从双向验证结论。 | [TrustFixturePath](../../../../verification/TrustFixturePath.cfg) 可按目录范围豁免候选对象。[TrustConfiguration](../../../../verification/TrustConfiguration.cfg) 会隐藏同时用于配置工具的项目。[TrustCopiedName](../../../../verification/TrustCopiedName.cfg) 会将副本中的声明计为证据。当存在注册记录时，[GuessFromCatalog](../../../../verification/GuessFromCatalog.cfg) 会接受那些存在不确定性的候选证据。 |
| `LookupNeedsEvidence` 对未解析文件隐藏责任主体。 | [ReturnUnresolved](../../../../verification/ReturnUnresolved.cfg) 尽管存在不确定性，仍返回注册。 |
| `SeparateAbsence` 用于区分完整扫描中存在的文件与缺失的文件。 | [SuppressMissing](../../../../verification/SuppressMissing.cfg) 会在首个文件解析失败时隐藏缺失的文件。 |

这些检查基于观测结果对 [结果](../../../03-requirements/zh-Hans/first-version.md#discovery) 进行验收。[原生探针](native-discovery.md) 和 [验收用例](../first-version.md#candidate-evidence) 涵盖真实文件如何提供或反驳证据。[APM 探针](native-discovery.md#apm) 单独检查原生归属关系校验。在冻结安装后，[`test_deployment_records`](../../../../tests/test_eng_cli.py) 在无 APM 的情况下于搜索路径上运行 CLI，它通过 [`Deployments.Match`](../../../../src/Deployments.cs) 检查 [路径与摘要匹配](../first-version.md#deployment-records)。直接查询可检测到即使用 Git 忽略的编辑副本。追踪 manifest 将其纳入项目枚举列表。位于未记录路径上的相同 bundle 仍需注册。

审核人员需检查测试夹具的使用情况。[MSBuild 测试](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/component-layout.md#shared-properties-and-package-versions) 针对不符合候选文件名模式的模板进行验证。

## Checkout inventory

[CheckInventory](../../../../verification/CheckInventory.tla)通过[CheckoutInventory](../../../../specs/CheckoutInventory.tla)向[发现模型](#declaration-discovery)提供名称及工作文件观测结果；[配置](../../../../verification/CheckInventory.cfg)决定名称来源（已跟踪、新增或忽略）、文件证据、注册状态及覆盖率；独立的删除辅助程序用于检测已知缺失是否应被报告；模型在主机解析后确定名称；[InventoryTests](../../../../tests/Eng.Tests/InventoryTests.cs)确保过时的 Git 拼写不会为同一工作文件产生重复主张。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `CurrentFile` 会在候选文件路径上执行检查操作。 | [SkipAdditions](../../../../verification/SkipAdditions.cfg)遗漏本地项目；[SkipIgnoredClaims](../../../../verification/SkipIgnoredClaims.cfg)遗漏显式注册；[TrustListing](../../../../verification/TrustListing.cfg)将缺失文件计为存在。 |
| `ScanCoverage` 基于枚举结果判定缺失文件的发现项。 | [TrustExitCode](../../../../verification/TrustExitCode.cfg)忽略未覆盖的目录；[SkipUnseen](../../../../verification/SkipUnseen.cfg)忽略无观测结果的必需路径。 |

运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_checkout.py`；[Git 探针](../../../../tests/test_checkout.py)对比子目录与根目录的文件列表，区分暂存名称/内容与工作区文件；权限与符号链接控制使用 POSIX 设施。

在 WSL 中使用 Git 2.53.0 时，当模式为 000 的目录隐藏了新包，[listing 命令](../../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory) 会返回零并在标准错误中发出警告；此外，当其父目录变为符号链接后，它仍会保留该跟踪路径。[验收检查](../first-version.md#checkout-inventory) 要求 CLI 能够检测列举不完整的情况，并在读取之前检查路径，且独立于 Git 的具体诊断信息。

<a name="declaration-discovery"></a>

## 声明发现

[CheckDiscovery](../../../../verification/CheckDiscovery.tla) 修复了 Orders 的主项目。该修复涉及嵌套声明、独立包、组件测试以及组件组测试的存在形式。嵌套文件可以是辅助文件，也可以是独立子项目的主项目。关于组件组测试套件的两条无效主张分别来自参与者和一个 ID 与组件组路径匹配的组件；唯有责任主体类型能将后者主张与组件组自身的注册区分开来。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| [ENG-002](../../../03-requirements/zh-Hans/first-version.md#discovery) · `ExactFindings` 识别未注册、冲突、错位和丢失的文件。 | [AssumeMissing](../../../../verification/AssumeMissing.cfg) 在部分扫描后将未见的文件视为已删除。[IgnoreOwnerType](../../../../verification/IgnoreOwnerType.cfg) 混淆了组 `Checkout` 和组件 `Checkout`。 |
| `AllDeclarationsAccountedFor` 检查两个方向：每个项目都需要恰好一个由正确责任主体进行的注册；每个注册都需要一个项目。 | [TrustParent](../../../../verification/TrustParent.cfg) 隐藏未注册的子项目。[TreatTestsAsFixtures](../../../../verification/TreatTestsAsFixtures.cfg) 豁免测试项目。[RequireRegistrationForAll](../../../../verification/RequireRegistrationForAll.cfg) 要求配置或已安装副本必须进行注册。 |
| [ENG-001](../first-version.md#project-ownership) · `ExactRegistration` 用于确定文件及其责任主体，同时判断该文件是否提供了组件 ID。 | [TrustParticipant](../../../../verification/TrustParticipant.cfg) 在成员身份下接受该组件组的测试套件。 |
| [本地查找](../../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge) · `LocalRegistration` 检查仅观察一个文件及其主张所得的注册结果，是否与在相同边界下进行更广泛扫描所得的注册结果一致。 | [RequireCleanInventory](../../../../verification/RequireCleanInventory.cfg) 会在更广泛扫描不完整或发现无关缺陷时，抑制有效的注册。 |
| `OnlyPrimaryProjects` 用于筛选组件 ID 解析的候选项。 | [AllProjectsAsPrimary](../../../../verification/AllProjectsAsPrimary.cfg) 为每个附加项目分配独立的 ID。 |

该 [配置](../../../../verification/CheckDiscovery.cfg) 会变化被观察的文件、主张、配置及部署证据，以及扫描的完整性。它假定存在本地边界和文件分类，而不涉及运行测试的项目。[检出探针](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#probe-for-missed-registrations) 和 [CLI 场景](../first-version.md#discovery) 用于弥合这些输入与实际文件之间的差距。

<a name="catalog-inputs"></a>

## 项目总表输入内容

[CatalogInputs](../../../../specs/CatalogInputs.tla) 将[输出符合性检查](../../../04-contracts/zh-Hans/catalog-evaluation.md)与[项目检验](../../../04-contracts/zh-Hans/project-inspection.md)连接起来，这些环节共同构成了[归属关系确定](#ownership-and-verification)过程中的 `complete` 输入阶段。[CheckInputs](../../../../verification/CheckInputs.tla)负责确保第一个主项目的有效性，同时会调整第二个主项目的状态，并添加一个辅助性检查环节；此外，它还会检查项目枚举列表是否为空。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `EmptyInventory` 需在主张数为零时仍返回有效结果。 | [IgnoreEvaluatorFailure](../../../../verification/IgnoreEvaluatorFailure.cfg) 接受评估器退出失败后的输出；[IgnoreDocumentBoundary](../../../../verification/IgnoreDocumentBoundary.cfg) 接受不完整或多份文档；[TrustMalformedExport](../../../../verification/TrustMalformedExport.cfg) 跳过模式检查。 |
| `LookupEvidence` 检查责任主体声明存在差异、冲突、缺失、无效、不可读或未观测的情况。 | [AssumeNoIdentity](../../../../verification/AssumeNoIdentity.cfg) 将未知主张视为无害；[RequireEveryProject](../../../../verification/RequireEveryProject.cfg) 要求对普通查询中无关的辅助项进行观测。 |
| `VerificationEvidence` 要求结果可用、身份唯一、辅助项可读且扫描完整。 | [TrustPartialScan](../../../../verification/TrustPartialScan.cfg)会在枚举完成之前允许程序继续执行。 |

[配置](../../../../verification/CheckInputs.cfg)会独立于主要评估结果、辅助评估结果以及扫描结果，影响评估工作的成功率、文档的完整性以及模式符合性。[Pkl 测试](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)与[.NET 探针](catalog-inputs.md)用于检测模型之外的特定观测结果。

<a name="ownership-and-verification"></a>

## 归属关系与验证

[CheckOwnership](../../../../verification/CheckOwnership.tla)涉及将注册信息与输入的 ID、测试根节点以及两个独立的事实进行比对。`covered` 表示上述检测结果已确认；`complete` 则表示所有可能存在的注册主张均已查明。如果读取操作失败，可能会导致某些主张被遗漏，从而使这些主张被视为无效；而如果主项目信息缺失或无效，也会导致对应的 ID 为空。这些区分因素共同决定了[查询结果](../../../03-requirements/zh-Hans/first-version.md#lookup-outcomes)的最终形态。

| 需求 | 不变量 | 本检查必须检出的故意错误 |
| --- | --- | --- |
| [ENG-001 · 项目总表不完整](../../../03-requirements/zh-Hans/first-version.md#eng-001) | `NoFalseOwner` 规定：在输入信息不完整的情况下，系统不允许返回肯定性的结果。 | [TrustPartialCatalog](../../../../verification/TrustPartialCatalog.cfg)假定所观察到的责任主体是全局唯一的。 |
| [ENG-002 · 项目总表不完整](../../../03-requirements/zh-Hans/first-version.md#eng-002) | `VerificationMatchesRules` 会拒绝那些无法通过验证的检出目录。 | [AcceptUnreadableCatalog](../../../../verification/AcceptUnreadableCatalog.cfg)在读取失败后，会接受一个空白的观测结果集合。 |
| [ENG-002 · 发现](../../../03-requirements/zh-Hans/first-version.md#discovery) | `VerificationMatchesRules` 要求发现检查必须通过。 | [IgnoreDiscovery](../../../../verification/IgnoreDiscovery.cfg) 会忽略发现检查失败的情况，依然接受已注册的主张。 |
| [ENG-001](../../../03-requirements/zh-Hans/first-version.md#eng-001) | `NoFalseOwner` 要求存在唯一的根节点、解析后的身份标识，以及针对该身份标识的唯一定主张。 | [MatchPathAsId](../../../../verification/MatchPathAsId.cfg) 在查询根节点时使用匹配的 ID，而非实际的注册信息。 |
| [ENG-002](../../../03-requirements/zh-Hans/first-version.md#eng-002) | `VerificationMatchesRules` 将判定结果与注册信息及测试事实进行比对。 | [PerRootConflicts](../../../../verification/PerRootConflicts.cfg) 会忽略跨根节点共享的 ID；[IgnoreMissingPrimary](../../../../verification/IgnoreMissingPrimary.cfg) 接受未解决的主项目；[RequireTests](../../../../verification/RequireTests.cfg) 拒绝无测试套件的责任主体。 |
| [成对查找](../first-version.md#eng-001) | `PairedLookups` 要求每个无歧义的责任主体必须保持可发现性，无论是否具备测试，即使其他地方的验证失败亦然。 | [HideTestRoots](../../../../verification/HideTestRoots.cfg) 会省略某个测试套件；[RejectOnMissingPrimary](../../../../verification/RejectOnMissingPrimary.cfg) 在缺失主项目时隐藏有效的责任主体。 |
| [本地答案与检出目录结果](../first-version.md#local-answer-and-checkout-verdict) | `LocalAnswer` 取决于身份主张及请求的测试根节点。 | 当其他地方的发现失败时，[RequireCleanScan](../../../../verification/RequireCleanScan.cfg) 会拒绝任何有效答案。 |

<a name="coverage"></a>

### 覆盖范围

两个组件可能缺失、ID 未解析，或在不同的根节点上主张 `Checkout` 或 `@example/client`。可选的组件组 `Checkout` 可与某个组件同名，但不可与根节点同名。测试位置、身份证据 (`complete`) 与发现状态 (`covered`) 可独立变化。

测试根目录表示一个被认可的测试套件存放位置。位于责任主体外部、名为 `tests` 的目录本身并不能说明这一点。[组件组模型](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#groups)涵盖了直接成员关系及参与者信息，而[路径模型](#path-queries)则为这种归属关系检查提供了依据。在解析原生名称、识别副本、处理读取失败以及报告具体诊断信息时，仍需要执行[验收检查](../first-version.md)；[修订版对比](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#catalog-review)则属于另一项独立的评审活动。[ENG-003](../first-version.md#eng-003)要求针对该模型之外实际安装的工具进行观测记录。

<a name="command-protocol"></a>

## 命令协议

[CheckProtocol](../../../../verification/CheckProtocol.tla)将 [L5 交互](../../../02-architecture/zh-Hans/command-protocol.md)与每个用例中直接书写的预期答案进行比对。这些检查规定了独立于协议的必要导出观测结果。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `NoEarlyResult` 等待导出观测结果及必要的检查步骤完成。 | [TrustDocument](../../../../verification/TrustDocument.cfg) 省略了评估者退出必要步骤的环节。 |
| `ScopedWork` 在成功导出后，将检查范围限制在所选命令。 | [ScanDuringLookup](../../../../verification/ScanDuringLookup.cfg) 为本地查询请求检出项目枚举列表。 |
| `ExactReply` 会根据具体情况检查归属关系、项目详细信息、对应的测试套件、验证结果、状态以及执行流程的最终结果。 | [AcceptEnclosingOwner](../../../../verification/AcceptEnclosingOwner.cfg) 为未注册的文件指定责任主体。 [PromoteHelper](../../../../verification/PromoteHelper.cfg) 将其他项目标记为主项目。 [IgnorePlacement](../../../../verification/IgnorePlacement.cfg) 省略明确的测试位置设置。 |
| `Refines` 功能允许系统仅显示一次向预期回复的过渡过程。 | [RepeatOutput](../../../../verification/RepeatOutput.cfg) 会生成第二个结果。 |
| 在所假设的公平性条件下，`Completion` 能够检测出各项工作的进展情况。 | [停滞](../../../../verification/Stall.cfg) 会导致请求永远处于待处理状态，而不会返回错误结果。TLC 必须找到一个能够证明这种停滞现象存在的反例。 |

在[配置文件](../../../../verification/CheckProtocol.cfg)中，每种命令和查询类型都会与导出结果、相应的主证据、声明文件、目录证据以及扫描结果相对应。如果导出请求被拒绝，系统会在进行检查之前立即终止当前操作。

[CheckLocal](../../../../verification/CheckLocal.tla) 通过可读或不可读的竞争主项来区分部署和套件证据；独立使用方式针对已部署的声明文件和普通副本有所不同。[configuration](../../../../verification/CheckLocal.cfg) 还会在名为 `Checkout` 的组件组和成员下查询 `tests/Unit.csproj`。[AlwaysComponent](../../../../verification/AlwaysComponent.cfg) 省略了组件组类型。[OnlyManifests](../../../../verification/OnlyManifests.cfg) 丢失了普通文件的 [部署证据](../first-version.md#deployment-records)。[IgnoreReadError](../../../../verification/IgnoreReadError.cfg) 将不可读的路径转换为禁止项。[SkipMissingSuite](../../../../verification/SkipMissingSuite.cfg) 在其父测试树缺失时丢弃冲突的子项。每一项都必须违反 `ExactReply`。

该模型假设观测结果固定，并对语义结果进行检查。[路径查询](#path-queries) 单独执行指导性检查，而 [流程场景](../first-version.md#catalog-evaluation) 涵盖实际的输入/输出、文档边界及诊断信息。

<a name="command-results"></a>

## 命令结果

[CommandResults](../../../../specs/CommandResults.tla) 将既定答案与 [发现报告](#declaration-discovery) 映射为 [结果](../../../04-contracts/zh-Hans/command-results.md)。[CheckResults](../../../../verification/CheckResults.tla) 涉及项目总表、查询、本地上下文、扫描完整性及无关发现的变化。可选的测试目录与未注册项目的组件组可分别存在、缺失、被禁止、不可读或未被观测。[普通配置](../../../../verification/CheckResults.cfg) 检查可用的测试套件及精确的 [无效与未知路径](../../../04-contracts/zh-Hans/checkout-access.md#directory-evidence)，使用 `DirectoryEvidence`。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `LocalResult` 保留既定的本地答案，并区分不完整的本地答案。 | [DropPartial](../../../../verification/DropPartial.cfg) 移除已知的责任主体。[HideGap](../../../../verification/HideGap.cfg) 隐藏缺失的上下文。[DemandOwner](../../../../verification/DemandOwner.cfg) 拒绝有效的非责任主体角色。[GateLookup](../../../../verification/GateLookup.cfg) 要求干净的扫描以获取本地答案。 |
| `WholeResult` 区分缺失、被禁止及不可读的目录。 | [AcceptLinkedSuite](../../../../verification/AcceptLinkedSuite.cfg) 和 [HideDirectoryGap](../../../../verification/HideDirectoryGap.cfg) 将链接错误或读取故障误判为测试套件缺失。[AssumeGroupRoot](../../../../verification/AssumeGroupRoot.cfg) 虚构缺失的目录。 |
| `WholeResult` 即使存在已知违规，也会报告缺口。 | [PreferDefect](../../../../verification/PreferDefect.cfg) 在证据不完整时报告确凿的拒绝。 |
| `RetainFindings` 在部分枚举过程中携带报告，并在导出失败后扣留该报告。 | [DiscardPartial](../../../../verification/DiscardPartial.cfg) 会忽略扫描间隔期间检测到的已知问题。 |
| `ProcessExit` 仅允许在任务完成且结果成功时返回零值。 | [PassIncomplete](../../../../verification/PassIncomplete.cfg) 表示结果未完成但仍视为成功。 |

这些用例涵盖路径、角色及相关观测结果。在序列化之前，这些用例会检查处理结果。请通过 [CLI 用例](../first-version.md#command-results) 测试 JSON 数据、诊断信息、数据流分离情况以及实际退出码。

<a name="impact-and-planning"></a>

## 影响与规划

[ImpactOracle](../../../../verification/ImpactOracle.tla) 检查 [ENG-009](../planning.md#eng-009) 在七个责任主体、十一处修订和三种先验观测状态下的情况。[Compare](../../../../tests/test_impact.py) 全部 33 个答案。[model](../../../../specs/ChangeImpact.tla) 复用追溯引用、封装和 [ID 对比](../../../../../../repo/specs/CatalogReview.tla) 功能。[省略关系](../../../../verification/SkipRelations.cfg)、[信任失败的先前结果](../../../../verification/TrustPrior.cfg) 和 [仅选择受影响的根节点](../../../../verification/OnlyAffected.cfg) 违反 `ExactPlan`。[PlanConsumers](../../../../verification/PlanConsumers.cfg) 将计划添加至单次构建交接（1,878 个状态）中，而无需替换较小的用例。模型假设观测到的路径、角色和声明。请针对畸形 Git 输入、实际修订差异、安装以及 [尝试协议](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#verification-planning) 在该假设之外的情况进行测试。

<a name="trace-qualification"></a>

## 追溯资格

[TraceOracle](../../../../verification/TraceOracle.tla) 在六个作用域中，使用相同的本地 ID 对 [ENG-008](../trace.md#eng-008) 执行了追溯查询。通过选择八种测试套件、建立四种关联关系并发起五次请求（其中包括一次辅助性关联操作），共生成了 160 种状态，其中 70 种被认定为有效结果。[Replay](../../../../tests/test_trace.py) 功能能够通过真实的 Git 数据、Pkl 文件、声明适配层以及 CLI 界面来重放这些执行轨迹。`ExactTrace` 会拒绝那些使用 [空字符串 ID](../../../../verification/UnqualifiedId.cfg)、[拟议规则](../../../../verification/AcceptProposal.cfg)、[借用测试套件](../../../../verification/BorrowPeer.cfg)、[无关指南](../../../../verification/InheritParticipants.cfg) 或 [缺失逆向引用](../../../../verification/DropReverse.cfg) 的追溯查询。该模型假定所有文件观测结果均完整，而 [原生测试](../../../../tests/Eng.Tests/TraceTests.cs) 则分别针对文件观测不完整和过程失败的情况进行专项检测。

<a name="one-job-build"></a>

## 一次作业构建

[CheckJobTool](../../../../verification/CheckJobTool.tla) 将 [ENG-004](../first-version.md#eng-004) 应用于单次执行尝试中的所有工作进程。`Prepare` 步骤确定构建结果；每个 `Observe` 步骤使用 `SelectBuild` 和 `MayAnswer` 针对选定的工作进程及其负载进行检测。只有具备就绪状态且两项观测结果均匹配的构建，才能授权两个消费者；若缺少工作进程，则无授权。即使构建遗留了文件，也需检查失败用例。两项观测结果可能以任意顺序到达。这 78 种状态涵盖三种构建结果，每种结果包含预构建状态及 25 对观测结果组合（包括待检测、匹配、已更改、位置变动或缺失）。[TraceConsumers](../../../../verification/TraceConsumers.cfg) 在工作进程测试套件之前添加整个作业的追溯消费者。其 378 种状态包含所有观测顺序，而不仅是驱动程序的顺序，且遵循相同的三个不变量。

[重新构建操作](../../../../verification/RebuildForWorker.cfg)违反了 `OneBuild` 规则；[在数据内容变更后仍使用相同路径进行构建](../../../../verification/TrustJobPath.cfg)则违背了 `ExactHandoff` 原则。对于[CI-002](../../../../../../repo/docs/06-acceptance/zh-Hans/ci.md#ci-002)而言，`ExactExit` 机制能够区分构建过程是失败还是虽然成功但无法生成预期输出的情况；[忽略后一种情况并记录构建结果](../../../../verification/ForgetBuildExit.cfg)会破坏不变量。构建结果的判定本身并不影响状态计数，因此在准备构建阶段之前，没有任何代码会被实际记录下来。这些都属于有限范围的安全性检查。该模型假设在每次使用过程中，检出目录的状态都是稳定的，且私有存储环境也是可信的；但它并不能保证构建过程的必然完成性、构建结果的确定性，也无法验证预安装的可执行文件是否与预期匹配。详情请参阅[CI 交接测试](../../../../../../repo/tests/test_ci.py)。

<a name="checkout-execution"></a>

## 检出目录执行

[CheckoutExecution](../../../../specs/CheckoutExecution.tla) 将 [ENG-004](../../../03-requirements/zh-Hans/first-version.md#eng-004) 中针对可重用工具及其读取文件的检查分离。[CheckExecution](../../../../verification/CheckExecution.tla) 利用规则和依赖关系表示有效的 CLI 输入。两次提交可能需相同工具，单次提交内的不同修改也可能需不同工具。

| 性质 | 本检查必须检出的故意错误 |
| --- | --- |
| `ExactBuild` 接受可用的匹配工具。 | [RequireRevision](../../../../verification/RequireRevision.cfg) 和 [RequireWorktree](../../../../verification/RequireWorktree.cfg) 拒绝跨提交或工作树的复用。[RequireLocal](../../../../verification/RequireLocal.cfg) 拒绝匹配的安装。 |
| `ExactBuild` 拒绝不匹配或未知的输入。 | [ReuseDirty](../../../../verification/ReuseDirty.cfg) 将不同的未提交修改视为等同。[IgnoreDependency](../../../../verification/IgnoreDependency.cfg) 忽略依赖变更。[TrustUnknown](../../../../verification/TrustUnknown.cfg) 在无证据情况下假定匹配。 |
| `ExactBuild` 要求构建成功且输出可用。 | [FallBackToInstalled](../../../../verification/FallBackToInstalled.cfg)在失败后会重新执行安装操作。[AssumeOutput](../../../../verification/AssumeOutput.cfg)则仅依赖退出码来判断结果。 |
| `OneCheckout` 要求所选的可执行文件能够读取请求的检出目录。 | [IgnoreWorktree](../../../../verification/IgnoreWorktree.cfg)、[IgnoreRevision](../../../../verification/IgnoreRevision.cfg) 和 [MixCheckouts](../../../../verification/MixCheckouts.cfg) 会接受来自其他位置的文件；[TrustPath](../../../../verification/TrustPath.cfg) 则接受不同的可执行文件。 |

[配置](../../../../verification/CheckExecution.cfg) 可独立调整所需的检出目录、构建来源及观测到的检出内容。它对比工作树、修订版和本地修改，涵盖业务代码、注册信息及依赖关系的变更。构建状态、工件类型及启动结果亦随之变化。

该模型假设证据准确且检出目录稳定，它检查哪个可执行文件可用，但不发现构建输入、统计构建次数或建立 [归属关系](#catalog-inputs)。

<a name="execution-probe"></a>

### 执行探测

运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_eng_delivery.py`。这些 [测试](../../../../tests/test_eng_delivery.py) 使用本地包源和临时 Git 工作树。`eng` 的首次安装源自检出目录本身。修改后的生产者使用包含嵌套源码、共享构建配置及非忽略增量的 [工作副本](../../../../../../repo/tests/worktrees.py)。该副本省略原始输入、被忽略的构建输出及 Git 元数据，因此无法匹配依赖上述输入的构建。

`test_installed_eng` 会将已安装的 CLI 库与该包进行比较。这两种命令在发生注册变更时都会使用相同的安装版本，在进行提交操作时也会使用相同的工作树结构。如果在某个工作树中修改了项目总表的内容，那么这种更改只会影响该工作树本身。

对于控制项，Python 名称 `Order.Tools` 与名为 `order-tools` 的 Node.js 组件发生冲突，两个命令均报告 `identity-conflict`。对 [Python 规范化](../../../../src/ProjectInspector.cs) 的未提交编辑保留了源文件大小和修改时间。在同一版本进行的第二次安装现在返回 `order_tools` 并通过验证。恢复原始规则后，第一个命令再次在两个命令中报告冲突。该变更规则仅存在于测试检出目录中。

其他测试会使用一次性工具来揭示[CLI 结果](../../../04-contracts/zh-Hans/command-results.md)中未提及的执行细节。

- `test_installed_reader_across_commits` 会安装[一个读取器](../../../../tests/fixtures/ReadCatalog.cs.in)，并从其搜索路径中删除 SDK 相关命令。这两个参数列表必须始终生成相同的模块 ID。该读取器每次都会执行[类型化导出操作](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)；添加一个“Orders”项目时，导出的键值对不会发生任何变化；对其进行注册会新增一个键值对；而取消注册则会移除该键值对。本地所做的修改以及评估失败仅会影响当前的工作树。
- `test_checkout_with_an_older_installation` 会导致 A 保留在搜索路径中。因此，必须使用版本为 `0.1.0` 的不同安装环境，直接运行一个未提交的 B，并确保其文件大小和修改时间与 A 相同。该测试会记录执行程序的程序集路径，并将其字节内容与每个已安装环境中对应包中的 `Probe.dll` 进行比较。A 必须保持可用；任何编译错误都必须终止构建。
- `test_revision_and_worktree_selection` 会重用在某个独立候选修订版上进行的直接构建结果。由于两个工作树中的本地规则编辑不同，因此需要产生不同的结果；而返回到第一个工作树后，则会重新使用其之前的构建结果。

在具有 SDK 11.0.101 的独立 WSL 控制环境中，执行 [`dotnet run`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-run) 首先构建了 A。随后进行同尺寸编辑并恢复修改时间后，无论是正常运行还是使用 `--no-cache` 运行，均仍输出了 A。复用 artifacts 目录同样返回了 A，而新建 artifacts 目录则生成了 B。该测试要求从全新构建中获得正确结果，且不依赖于该 SDK 的过时行为。

要检查 WSL 中 SDK 11.0.101 的启动器身份，需将同一工具的 `1.0.0` 版本构建分别安装到两个空的目录中。只需修改一个 C# 源文件。在包含 TOML 和 YAML 依赖项的探测中，两个 `eng` 启动器的 SHA-256 摘要相同，但已安装的 `eng.dll` 文件不同，每次运行都会打印其对应直接构建的模块 ID。上述自动化检查会忽略 SDK 创建启动器的方式，直接比较程序集。

这些交付探针会明确选择可执行文件。如需自动选择方式，请参阅[仓库判定器与启动器测试](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#checkout-bootstrap)。[CI 交接](#one-job-build)过程具有独立的生命周期。

## 从仓库根目录运行

运行[归属关系检查](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#run-from-the-repository-root)。若要查看某个反例，请从 `scopes/eng/verification/` 目录执行此命令。

```sh
mise exec -- java -XX:+UseParallelGC -DTLA-Library=../specs \
    -cp "$(mise where github:tlaplus/tlaplus)/tla2tools.jar" tlc2.TLC \
    -config MatchPathAsId.cfg CheckOwnership.tla
```

<a name="worker-batches"></a>

## 工作进程批次

[WorkerBatch](../../../../specs/WorkerBatch.tla) 扩展了仓库的 [handoff](../../../../../../repo/specs/WorkerHandoff.tla)；[oracle](../../../../verification/WorkerOracle.tla) 在弱公平进展下探索 12 个场景中的三次分配（共 876 个状态）。五个本地步骤抽象了收集、阶段证据、终端会话、操作系统完成和流式排水，包括观测到的丢失。请将已发布的失败、差距和完成情况与 [worker 用例](../../../../tests/test_execution.py) 进行比较。真实的适配层可以在没有独立通道的情况下完成更小的批次，或执行单个隔离的项目，两者均不增加并发度。

"IgnoreInvocation"、"SkipFinish"和"PublishFirstWorker"必然违反"ExactBatch"；"RaceConsumers"和"RaceIndependent"则违背了"Isolation"：第一波的所有槽位必须关闭，而不仅仅是第一个工具消费者。"[ExecutionConsumers](../../../../verification/ExecutionConsumers.cfg)"除了计划、追溯以及原有的两个消费者（涉及 46,878 种状态）外，还通过共享调度和独立调度方式直接执行[作业工具](../../../../verification/CheckJobTool.tla)。这些界限无法预测墙钟时间。

<a name="model-enrollment"></a>

## 模型注册

[EnrollmentOracle](../../../../verification/EnrollmentOracle.tla) 对 381 个状态执行了 13 次 [ModelEnrollment](../../../../specs/ModelEnrollment.tla) 检查。普通独立家庭仍保留在批次中。额外工作涵盖一个已批准和一个未批准的家庭。必须在首次启动前拒绝不合格提案。准入后需再次检查相同的隔离性与公平完成性，包括失败情况及分区变更后的情况。将观测到的 [CLI 结果](../../../../tests/test_enrollment.py) 与每个终端状态进行对比。TrustNewFamily、AnyApproved、StaleEnrollment 和 ChangePartition 必须均违反 NoEarlyLaunch。该模型抽象了检出目录校验、夹具身份及私有执行，但不预测成本，也不证明测试代码的副作用。

<a name="second-wave"></a>

## 第二波浪潮

[CompanionOracle](../../../../verification/CompanionOracle.tla)会使用第二个非 CLI 槽位来实例化相同的门控机制和工作进程协议。可以探索这两组组合（共 1,173 种状态，包括 6 种拒绝情况和 9 种被允许通过的场景）。需要检查 `Isolation`、`ExactPair` 以及整个流程的最终完成情况。`Emit` 用于记录那些能够同时被调用的工作进程、那些导致系统终止的故障情况，以及仓库中出现的数据不一致现象，这些情况可能与模型本身或工作进程的执行顺序有关。需要将这些结果与[实际运行过程](../../../../tests/test_companion.py)进行对比，而不是仅仅看它们的最终退出状态。ForgetWave、RaceCompanion 和 CloseBeforeDrain 这些机制必定会违反隔离性原则，而 PublishWithoutPeer 则违反了“精确配对”规则。

[CompanionVerdict](../../../../verification/CompanionVerdict.tla) 采用了相同的 [尝试协议](../../../../specs/AttemptVerdict.tla)，包含三个模型用例并退出。对比四种封闭判定结果（1,544 个状态），其中包括缺少伴随退出的情况以及同一执行尝试中的有序失败。LoseCompanionExit 违反了 ExactExits。这些用例补充了上述关于三槽位的示例，但它们并不能证明测试框架具备安全性。

<a name="node-steps"></a>

## Node 步骤

[NodeStep](../../../../specs/NodeStep.tla) 重用了 [交接术语表](../../../../../../repo/specs/WorkerHandoff.tla)。[NodeOracle](../../../../verification/NodeOracle.tla) 探索单步中的三种通道（退出、stdout 和 stderr）以及输入、进程与输出的 17 种组合（共 148 个状态）。[原生命令探测](../../../../tests/test_node_execution.py) 将分派、失败与关闭结果与上述结果进行比较。TrustRuntime、TrustNodeList、ExitFirst 和 AnyOutput 必须违反 ExactStep。[NodeConsumers](../../../../verification/NodeConsumers.cfg) 向作业工具模型添加了一个具有代表性的成员分派（共 234,378 个状态），而非对脚本数量施加限制。请检查实际作业中的每一次使用。

<a name="dotnet-targets"></a>

## Dotnet 目标

[DotnetTarget](../../../../specs/DotnetTarget.tla) 将发现与执行绑定至单一内层构建。[DotnetOracle](../../../../verification/DotnetOracle.tla) 探索 21 种输入、槽位及完成场景（共 120 种状态）。请在 [CLI](../../../../tests/test_dotnet_execution.py) 层面对比启动、失败及回执关闭行为。IgnoreTarget、ReuseResult 和 CloseOnExit 违反 ExactTarget。[DotnetConsumers](../../../../verification/DotnetConsumers.cfg) 为作业 - 工具模型添加代表性目标（1,171,878 种状态），但真实目标不受该模型限制。

<a name="assessment"></a>

## 评估

[AttemptVerdict](../../../../specs/AttemptVerdict.tla) 使用该仓库的 [CIProtocol](../../../../../../repo/specs/CIProtocol.tla) 处理当前请求。[AssessmentOracle](../../../../verification/AssessmentOracle.tla) 探索 19 种场景下的 2,534 种状态。请将 [CLI 观测结果](../../../../tests/test_assessment.py) 中关于作用域、成功、失败及差异与导出结果进行对比。AssumeScope、ForgetPartial、MissExit、TrustExtras 和 LateAttempt 违反 ExactVerdict。[调用方](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#assessment-handoff) 在先前消费者完成后检查最终作业工具与发布结果；评估不与它们并发运行。

<a name="completion-feedback"></a>

## 完成反馈

[CompletionOracle](../../../../verification/CompletionOracle.tla) 观测 [关联契约](../../../04-contracts/zh-Hans/completion.md) 的 58 种不同状态：18 种配置方案（含允许在使用前进行首次执行尝试或编辑的方案）产生 20 种终端观测结果。在弱公平性条件下，完成读取操作需使用 `Eventually` 和 `ExactStatus`；将旧执行尝试视为当前、忽略检出目录差异、仅依赖退出结果或借用其他报告的评审，均违反 `ExactStatus`（对应规则为 `AdoptRetry`、`TrustSource`、`TrustJobExit`、`BorrowReview`）。

将 [实际状态](../../../../tests/test_completion.py) 与终端元组进行对比。这种对比是对已提供证据的观测结果，而非对新工作的评估或审批证明的验证。需分别测试文件系统错误与传输错误。关于交付边界，请遵循 [主机方的反馈](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#agent-completion)。
