# 第一版需求

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../first-version.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [M 维护者 CLI 决策](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#cli-review)与[项目总表职责](../../../../../repo/docs/02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md#decision)。

[约定的作用域](../../01-governance/zh-Hans/README.md#intent-and-constraints)确定了两个命令及其交付格式。下方的保证条款将现有的仓库规则转化为可观察的结果。请在稳定的检出目录上对每个命令进行评估。完整的项目总表可以为空。若[项目总表评估](../../04-contracts/zh-Hans/catalog-evaluation.md)失败，或读取错误可能掩盖竞争性主张，则任一命令均无法确立唯一性。需将此情形与已知缺失或无效的主项目区分开来：后者无法提供可用的标识符。在[诊断信息](../../04-contracts/zh-Hans/project-inspection.md#registration-and-diagnostics)中，应识别失败输入，并区分数据缺失、数据不可读、声明无效及格式不支持等情况。

使用[已注册的责任主体](../../../../../repo/docs/02-architecture/zh-Hans/repository-layout.md#registration)及其[本地测试套件](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#tests)。[策略选择与对比](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-005)在其他地方利用这些事实。两者均无需执行另一个 first-version 命令。

<a name="command-outcomes"></a>

## 命令执行结果

这两种命令均会生成[结构化结果](../../04-contracts/zh-Hans/command-results.md)。只有当答案完整或验证通过时，命令才能成功执行。需要明确区分“被明确拒绝”与“检查未完成”的情况。当证据不完整时，应保留已确认的信息，而不要对剩余内容进行猜测。

通过查询，可识别某配置或部署的责任主体（即使无源文件所有者）。当所有适用指导已知时，此为完整答案；若无法可靠获取指导或本地测试根目录，则保留独立确认的所有者并标识差距；若缺失证据可能改变归属决策本身，则暂不返回所有者。请检查[结果场景](../../06-acceptance/zh-Hans/first-version.md#command-results)。

## ENG-001

贡献者可在源代码或测试中使用 `eng context <path>` 查找其注册的所有者、（若存在）该所有者的本地测试根目录及相关指导。针对组件，返回组件 ID 及其主项目；针对组件组，返回组路径；针对[联合契约](../../../../../repo/docs/03-requirements/zh-Hans/joint-contracts.md#joint-001)，返回根 ID 及参与者 ID。即使标识符相同，也须保留所有者类型。无测试的组件仍可被检索。测试查询返回的是其所属测试套件的所有者，而非被测组件的所有者。

对于项目声明，需明确[项目路径](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#identifiers-and-references)、所有者及其是否提供组件 ID。组件组测试返回整个组（即使涵盖多个成员）；无独立项目的测试套件仍通过其本地测试根目录解析。`tests/` 下的文件可支持测试套件，即便其中不包含可运行测试用例。

<a name="path-boundaries"></a>

### 路径边界

在当前的检出目录中，可以接受现有的文件或目录。系统会从调用方的工作目录中解析相对路径参数；如果使用相同位置的绝对路径，也会得到相同的结果。应使用磁盘上实际存在的文件名或目录名，如果文件系统无法解析某个名称，那么查找操作就会失败。

对于这个初始版本，应使用完全位于检出目录内部的路径，且路径在其根目录之下不得跨越任何符号链接或 Windows 连接点。需检查整个路径，包括最后一段。后续的 `..` 无法撤销缺失的路径段、符号链接或超出检出目录范围的路径段。若发现某段路径失败，应报告该段并暂停归属关系认定及指导指令的生成。通往目标的普通路径仍可成功。此设计确保归属关系与继承指令始终关联同一位置。[文件系统探测](../../06-acceptance/zh-Hans/verification/README.md#filesystem-observations) 展示了这些路径如何通过别名产生差异。

对于普通文件和目录，应以包含该位置的最深层注册根目录为准，对比整个路径段（包含被查询的目录本身）。在检查责任主体身份前，须先确立该边界。即使子槽位损坏或存在争议，其内部文件仍应与父目录区分。在区分大小写的文件系统中，存在 [大小写冲突](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#reviewing-an-identity) 的根目录无法提供唯一的责任主体。仅责任主体资产目录中的直接 `tests/` 子目录为其本地测试根目录。[ENG-007](layout.md#eng-007) 明确了仓库位置并预留了未占用的子槽位；在此处不得回退至父目录。

<a name="lookup-outcomes"></a>

### 查询结果

使用完整的项目总表及确立唯一性所需的身份信息。若存在可能被隐藏的竞争性主张，或所请求的责任主体缺失或存在歧义，则说明失败原因并暂不返回该责任主体；否则，返回该责任主体及其可用的本地测试根目录（如存在）。同时报告本地问题，例如无法访问的测试根目录。

普通文件仅需其[边界范围](#path-boundaries)。文件的名称、扩展名以及测试运行器的选中行为均不决定归属关系。查找过程无需独立发现无关文件；在其他位置添加未注册的辅助文件不会改变此结果。针对整个检出目录的发现，应采用[项目总表验证](#eng-002)。

执行其他组件不会改变测试归属关系。对于仅含配置的[工作区声明文件](#shared-configuration)或已知的[部署副本](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#source-and-consumer)，报告其角色而不关联责任主体。若工作区声明文件同时声明了项目，则对该项目应用正常的注册与查找规则。

对于丢失、未注册、存在多重主张或位置错误的项目，即使其所属目录的责任主体明确，也必须识别问题并暂不认定该责任主体。直接检查相关声明及其适用的证据。

<a name="guidance"></a>

### 指南

按从仓库根目录到被查询目录或文件父目录的顺序，列出编写了 `AGENTS.md` 文件的路径。当路径进入子目录时，相关指令仍应保持嵌套结构。如果在责任主体的本地测试根目录及其以下位置进行查询，也应列出该位置的 `tests/README.md` 文件（如果存在的话）。需排除同级指令以及安装在其他位置中的文件中的相关指令。如果某个指导文件存在链接问题或无法读取，应明确指出这一缺陷，而不要盲目遵循其中的内容或声称该文件提供了完整的指导。单独存在指导缺失的情况不会影响项目总表的验证结果。对于那些未执行任何技能测试、钩子操作或评审任务的位置，也需进行报告。请参考[路径示例](../../06-acceptance/zh-Hans/first-version.md#path-boundaries)和[对应关系对照表](../../06-acceptance/zh-Hans/first-version.md#eng-001)以获取更多信息。

## ENG-002

审核人员可使用 `eng verify catalog` 识别缺失的注册信息或文件、超出作用域的根目录或声明、冲突的根目录、[重复的组件 ID](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#reviewing-an-identity) 以及位置错误的测试项目。请报告受影响的文件或目录。需区分项目总表评估失败与个别缺陷，两者均会导致验证无法通过。

合法的责任主体可无测试套件。在符合规范的检出目录中，每个现有的测试套件必须通过 ENG-001 解析至其唯一的责任主体。

忽略大小写，逐段比对注册的根路径。应用生态系统的身份规则后，以相同方式比对组件 ID。结果中须保留磁盘拼写及组件 ID。任一比对冲突均使双方主张无效。组件组与组件可在不同根路径下共享名称，详见 [冲突用例](../../06-acceptance/zh-Hans/first-version.md#case-collisions)。

检查整个项目总表中的[嵌套边界](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-004)。拒绝任何位于其他责任主体直接 `tests/` 目录之下（含该目录）的注册根节点，采用不区分大小写的段匹配规则。拒绝其声明的直接组件组与所属组件组或父组件不一致的组件。保留违规边界的可见性，但隐藏其责任主体。向所属责任主体报告测试树冲突，并从其结果中省略该测试根节点。测试套件中其他路径保持其责任主体及适用指引。检查[项目总表中的边界用例](../../06-acceptance/zh-Hans/first-version.md#catalog-boundaries)。

检查每个联合参与者 ID 是否唯一标识一个组件。拒绝嵌套在联合契约下的根节点，包括通过其他项目总表映射声明的责任主体。切勿从引用中推断成员身份。确认每个注册根节点均为现有目录，包括不含项目的组件组或联合契约。责任主体的本地测试目录为可选。对两者及项目声明均应用 [路径边界检查](#path-boundaries)。若其中任一链接验证失败，则整体验证失败。被链接的主项目无法提供 ID，被链接的测试根节点无法提供套件。在发现过程中切勿深入目录链接，亦勿将无关链接视为项目总表缺陷。参见 [目录用例](../../06-acceptance/zh-Hans/first-version.md#directory-evidence)。

<a name="test-locations"></a>

### 测试地点

在解析测试名称之前，应先应用[责任主体本地化规则](../../../../../repo/docs/02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md#decision)。即使某个责任主体的 `tests/` 目录仅包含手动用例，该目录仍被视为有效的测试根目录；而在同一测试套件中存在第二个 `tests/` 目录时，也不会新增额外的测试根目录。即便是无效的子目录注册，也会作为查找测试用例的边界依据。因此，需要在这些所有位置独立地检查候选文件。

当一个项目明确声明自身为测试项目时（例如通过 `MSTest.Sdk` 或无条件的 `IsTestProject=true`），需验证其放置位置。此类项目必须进行注册，并位于其责任主体的本地测试目录内。应独立于目录中的其他文件检查该项目的声明。放置错误的项目无法更改其责任主体。

将选择权留给原生工具。文件名、其他位置名为 `tests` 的目录或类似 pytest `testpaths` 的搜索设置均不提供测试项目声明。审查 [测试套件的真正目的和放置位置](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#tests) 是否符合要求，包括手动套件和松散测试文件。不得执行运行器、导入测试模块或评估构建逻辑以决定责任主体。参见 [放置场景](../../06-acceptance/zh-Hans/first-version.md#test-locations)。

<a name="discovery"></a>

### 发现

将 [已注册的项目](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#discovery) 与在检出目录中独立观察到的项目进行对比。检查 `*.csproj`、`*.gemspec`、`pyproject.toml`、`package.json` 和 `apm.yml` 文件，包括其中嵌套的声明、被跟踪的文件以及未被忽略的本地新增内容。检查整个快照，以确保在引入更改后，任何遗漏都能保持可见。

即使暂存区内容存在差异，也应使用当前文件。被跟踪的路径可能已被删除；忽略规则无法隐藏被跟踪的文件，也不能免除对显式注册的检查。对其他本地新增内容应用普通忽略规则。保持 [直接查询](#lookup-outcomes) 独立于本枚举，包括对已忽略部署的查询。检查 [项目枚举列表中的用例](../../06-acceptance/zh-Hans/first-version.md#checkout-inventory)。

独立于其注册状态，明确每个文件所代表的内容。报告任何失败的路径及其背后的证据。

| 寻找方法 | 对验证的影响 |
| --- | --- |
| 项目 | 每个责任主体必须且仅有一次注册。即使在已注册的父节点内部存在缺失注册的情况，也必须报告。 |
| 仅配置要求或已验证的部署方案 | 即使文件包含可用名称，也要拒绝指向此处的注册。 |
| 未解决 | 验证因不完整而失败。识别无法读取、格式错误、不支持或相互矛盾的证据。无论是添加注册还是忽略文件，都无法消除这种不确定性。 |

如果枚举失败，需确定受影响的作用域，并将验证结果标记为“不完整”。只有完成全面扫描后，才能报告缺失的已注册文件。若发现存在但未解析的文件，其直接查询将无法确定责任主体。其他路径请遵循 [查询规则](#lookup-outcomes)。

<a name="project-declarations"></a>

### 项目声明

在考虑 [副本及测试夹具](#copies-and-fixtures) 后，将这些标准应用于已编写的文件。检测范围涵盖以下格式。成功的检查并不对通过其他方式声明的项目提出归属主张。[原生工具探测](../../06-acceptance/zh-Hans/verification/native-discovery.md) 表明，仅凭名称、私有标志或依赖引用无法确定归属。

| 文件 | 项目的证据 | 需要区分的用例 |
| --- | --- | --- |
| `*.gemspec` | [字面规范构造器](../../04-contracts/zh-Hans/project-inspection.md#ruby-gems)。 | 动态或不受支持的声明保持未解析状态。相邻的 Gemfile 配置的是交付包，而非第二个组件。 |
| `*.csproj` | 即使没有 SDK 属性或外部引用，MSBuild `Project` 文档也同样存在。 | 文档格式错误或根目录位置异常的问题尚未得到解决。 |
| `pyproject.toml` | 除非某个 `[project]` 表仅用于描述共享工具环境，否则它仍应被视为一个应用程序或构建目标。即使用户选择跳过安装步骤，该应用程序或构建目标仍然会被计入统计范围之中。 | 仅凭工具设置或依赖组属于配置范畴；仅凭构建后端无法明确项目的用途。 |
| `package.json` | 一个有名称的包（含私有包），除非它仅管理工作区成员，否则即构成一个包。入口点（如 `exports`、`main` 或 `bin`）同样标识了该包。 | 仅设置 `type` 属性本身即属于配置；工作区根目录亦可包含其自身的包。 |
| `apm.yml` | 该声明文件属于由作者编写的交付包，该包包含名为 `SKILL.md` 的配套文件或由作者编写的 APM 原语。 | 仅用于选择依赖项和部署目标的工作区属于消费者；交付包同样可以包含依赖项。 |

检查责任主体是否位于本地边界内，包括由组件组或联合契约拥有的测试套件。拒绝跨越嵌套组件边界的父项目提出的主张。仅主项目必须提供 [组件 ID](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity)。注册过程对辅助项目和测试项目使用相同的列表。这两个命令均不选择要运行的测试用例。发现过程必须保持检出目录不变，且不得执行候选项目的代码。

<a name="shared-configuration"></a>

### 共享配置

将工具设置单独视为配置项；对于命名环境，必须提供其被共享使用的确凿证据。

| 共享使用 | 可获得的证据 |
| --- | --- |
| [仓库脚本](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#repository-scripts) | [环境](../../../../../pyproject.toml) 提供开发组件组及共享工具设置，禁用打包功能，并将项目元数据限制为名称、版本和解释器约束。 |
| Node.js 工作区 | 私有工作区显式选择成员，仅提供工作区配置和开发工具。 |
| [APM 消费者](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#source-and-consumer) | 该声明文件选择依赖项和部署目标；由作者编写的交付包位于其他位置。 |

首先检查是否存在独立项目使用情况。包导出、应用入口点或已撰写的交付包保留其注册义务。仅凭位置、`private` 和 `package = false` 无法获得任何豁免。当角色无法确定时，报告未解决的证据。

维护者需评审那些检出目录无法区分的使用场景，例如通过外部命令从共享环境中运行应用程序。一个未变更的声明文件可能被赋予新的用途。应在项目中明确说明此类使用情况，并同步更新其注册信息。成功的扫描结果无法确立其观测范围之外的独占使用情况。

<a name="copies-and-fixtures"></a>

### 副本与测试夹具

这两个命令在使用 `deployments` 记录时，均假定存在有效的 [APM 锁定文件](../../../../../apm.lock.yaml)。[APM](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#install-and-update) 会分别验证锁定状态及部署归属关系。这两个命令无需安装 APM 或执行审计即可解析这些记录。

对于工作区中的文件，需在 `deployments` 中查找其确切的 `project-relative` 路径，并将其当前的 SHA-256 摘要与记录的 `content_hash` 进行比较。

| 此路径处的证据 | 结果 |
| --- | --- |
| 无文件记录 | 即使其他位置存在目录或文件的相同记录，也应执行常规发现流程。 |
| 两种摘要均可用且相等 | 确定已部署的副本。若在此路径处存在项目使用的独立证据，则结果为未解决。 |
| 文件记录存在，但任一摘要不可用或摘要不一致 | 将该文件报告为未解决。 |

对于项目总表验证而言，被忽略的部署并非必然存在。在直接查询已安装文件时，也应适用相同的匹配规则。详见 [部署用例](../../06-acceptance/zh-Hans/first-version.md#deployment-records)。

保持测试输入（如 [`Project.csproj.in`](../../../../../repo/tests/fixtures/Project.csproj.in)）位于 [受支持的文件名模式](#discovery) 之外。测试套件可在临时目录中创建原生文件。评审人员需检查测试套件如何使用其数据。即使测试 [将其嵌入为资源](../../06-acceptance/zh-Hans/verification/native-discovery.md#msbuild)，位于 `tests/fixtures/` 中且名为 `Orders.csproj` 的文件仍会经历普通发现过程。

请独立检查 [发现用例](../../06-acceptance/zh-Hans/first-version.md#discovery)，无需考虑各命令之间的一致性。

## ENG-003

贡献者可以安装打包好的 [.NET 工具](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#decision)，并在不从源项目运行 CLI 的情况下使用这两个命令。在进行本地开发时，贡献者可以安装并运行未提交的修改，而无需更改包版本或发布该修改。[安装实验](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#confirmation)说明了为何检查机制需要观察实际运行的构建。请在干净的环境中检查 [已安装的命令](../../06-acceptance/zh-Hans/first-version.md#eng-003)。

## ENG-004

这两个命令在每次调用时都会读取选定的 [检出目录](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision)。开发过程中应包含本地修改。在 CI 中，请使用正在测试的精确修订版，必要时包括合并修订版。

使用现有的匹配 `eng`，包括已安装的工具。在工具的有效输入保持不变的情况下，切换提交或工作树，以及编辑普通项目或注册信息，均无需构建或安装。即使相同的可执行文件运行两次，也需重新评估项目总表并检查当前文件。

即使处于相同的 Git 修订版和包版本下，对读取器、验证规则或构建依赖项的任何修改都可能需要不同的可执行文件。匹配的本地构建可直接运行，而无需替换已安装的内容。这些命令本身不会隐式地安装、更新或发布包。

如果找不到匹配的可执行文件，或者无法识别或启动该文件，请报告此问题。构建失败时，绝不得使用过时的安装版本进行重试。请查阅 [重用与失败用例](../../06-acceptance/zh-Hans/first-version.md#eng-004)。

## 尚未解决的问题

- 除了 [初始用例](#guidance) 之外，ENG-001 还应识别哪些其他共享路径和指导资源？
- 如果在命令执行期间检出目录发生变化，会发生什么？
