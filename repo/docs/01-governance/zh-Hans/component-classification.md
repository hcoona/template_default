# 组件分类

> [中文目录](index.md) · [原文](../component-classification.md) · 简体中文机器译本，请以原文为准。

可以使用[作用域模型](../../02-architecture/zh-Hans/engineering-scopes.md)和[目录清单](../../../repoCatalog.pkl)来区分归属关系与参与关系。

| 术语 | 问题 | 示例 |
| --- | --- | --- |
| 仓库 | 哪些规则和检查适用于整个检出目录过程？ | 该仓库规定了 CI 证据相关的需求。 |
| 组件组 | 哪些组件应该被归为一类？ | `Checkout` 包含 `Orders` 和 `Billing` 两个成员。 |
| [联合契约](../../03-requirements/zh-Hans/joint-contracts.md#joint-001) | 谁能在不了解参与者的情况下，就承诺某种具体的交互方式呢？ | `Settlement` 引用 `Orders` 和 `Billing`。两者都不会成为它的成员。 |
| 组件 | 谁会做出独立的支持承诺呢？ | `Orders` 模块负责订单的有效性验证，以及为此目的而设计的测试用例。 |
| 项目 | 一个生态系统会构建什么、打包什么或测试什么？ | `Orders.csproj`、`Orders.Rules.csproj` 和 `Orders.UnitTests.csproj` 是由 `Orders` 所拥有的三个项目。 |

一个组件可以独立存在，也可以属于某个组件组。每个项目都包含[单一责任主体](../../02-architecture/zh-Hans/repository-layout.md#registration)这个组件。一个组件组可以直接拥有自己的共享测试项目。

查看该文件中明确了哪些内容。根目录下的 [apm.yml](../../../../apm.yml) 文件用于指定所需的技能，而 [pyproject.toml](../../../../pyproject.toml) 文件则用于配置共享脚本环境。这两份文件都没有明确说明该项目的具体构成。实际上，每个[技能清单](../../02-architecture/zh-Hans/apm-packages.md#source-and-consumer)都定义了一个可安装的软件包，仅凭名称或发布标志是无法区分这些软件包之间的区别的。

<a name="component-identity"></a>

## 组件标识

每个组件都有一个适用于整个仓库的组件 ID，该 ID 用于关联其需求、源代码及测试用例。该 ID 通常取自其 `primaryProject` 的名称。其他项目则会使用自己的名称，而不会使用组件 ID。在正在进行评审的修订版本中，可以通过项目的[责任主体和项目路径](traceability.md#identifiers-and-references)来查找该项目。

| 生态系统 | 组件 ID 的来源 | 示例 |
| --- | --- | --- |
| C# / .NET | 主项目的[`MSBuildProjectName`](https://learn.microsoft.com/en-us/visualstudio/msbuild/msbuild-reserved-and-well-known-properties)值，该值由项目文件名去掉扩展名后得出。 | `Clock.Core.csproj` → `Clock.Core` |
| Python | 在 `pyproject.toml` 文件中，使用 [规范的发行版名称](https://packaging.python.org/en/latest/specifications/name-normalization/)来指定 [`[project].name`](https://packaging.python.org/en/latest/specifications/pyproject-toml/) 这一依赖项。 | `Clock_Parser` → `clock-parser` |
| Node.js | `package.json` 文件中的[`name`](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#name)字段，包括其作用域信息 | `@example/clock` |
| Ruby gem 包 | 在[支持的 gemspec 构造函数](../../../../scopes/eng/docs/04-contracts/zh-Hans/project-inspection.md#ruby-gems)中明确列出其原始名称；需向 RubyGems 确认该命令在原生环境下是否可以正常执行。 | `Clock-Tools` |
| Microsoft APM | 在所编写的包中的 `apm.yml` 结构中，处于最顶层的 [`name`](https://microsoft.github.io/apm/specs/openapm-v01/) | `contract-review` |

<a name="reviewing-an-identity"></a>

### 核查标识

1. 请阅读[主项目文档](../../02-architecture/zh-Hans/repository-layout.md#registration)。即使对于尚未发布的 Node.js 项目，也必须指定一个原生名称。
2. 根据该生态系统的规则来确定该 ID 的对应值，并检查整个仓库中是否存在重复的 ID。Python 中的 `Clock_Parser` 和 `clock.parser` 实际上都应被解析为 `clock-parser`。同时，还需要检查以相同字母大小写开头的 ID 是否会导致冲突。
3. 当主项目名称发生变化时，如果路径也发生了变化，就需要更新[参考文献](traceability.md#identifiers-and-references)以及相应的注册信息。仅仅进行目录移动操作并不会导致组件 ID 发生变化。一个目录的名称可以与主项目的名称不同。

<a name="audience"></a>

## 目标读者

每种被支持的使用场景都可能拥有特定的目标受众。

- **“Public”表示对该仓库之外的使用方提供支持保障，** 包括文档的查阅途径及兼容性保证。
- **“私有”意味着对该仓库或其内部工作流程的承诺。** 一个内部工具可以包含可安装的产物。

<a name="delivery-contract"></a>

## 交付契约

| 类型 | 使用方如何使用它 | 需要验证的内容 |
| --- | --- | --- |
| `app` | 安装并运行 CLI，或部署相应的服务。 | 安装方法、执行步骤以及适用的升级或部署途径。 |
| `lib` | 依赖并集成受支持的 API 或模块。 | API 兼容性、版本控制、包内容以及使用方项目如何使用这些内容。 |
| `apm` | 请安装 Microsoft APM 智能体包，以获取其中的智能体使用说明、技能及其他资源。 | 软件包的构成内容、安装过程，以及其所提供的资源的使用方式。 |

一个包可以同时提供公共库和私有命令功能。这两种用途应分别记录在 `contracts` 目录下。任何要求检测是否存在未声明的承诺的检查机制，都应当能够识别出这些缺失的信息。而发布标志本身并不能用来确定该包的目标使用群体。

当一个辅助工具拥有了独立的契约时，它就会成为一个独立的组件，即便所有的使用方都是内部系统也是如此。[评审技能](../../02-architecture/zh-Hans/apm-packages.md)属于私有的 APM 包，而 `eng` CLI 则是一个私有的应用程序。

<a name="tests"></a>

## 测试

[将测试套件与其对应的责任主体保持对应关系](../../02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md)。一个组件、组件组或联合契约可能包含多个测试项目。应在测试套件的文档或配置中明确其他参与方。两个测试套件可以[使用相同的组件](../../06-acceptance/zh-Hans/groups.md#group-003)来检测不同作用域所涉及的保证内容。

可以使用测试套件配置及原生测试工具来确定哪些程序会实际被运行。像[Orders.TestUtilities](../../06-acceptance/zh-Hans/groups.md#project-registrations)这样的库，无需定义任何具体的测试用例，就能明确指出各个测试套件的责任主体及其对应的测试目录。在评审过程中，应将正在被测试的保证内容与相应目录的负责主体进行对比；仅凭文件名或运行器的选择，是无法确定某个测试套件是否属于该目录的。

<a name="releases-and-publishing"></a>

## 发布与发行

计划的发布与组件的归属关系是相互独立的。发布工作流程及其配置格式目前仍保持开放状态。

| 作用域 | 问题 | 需要记录哪些内容 |
| --- | --- | --- |
| 组件 | 这种行为应该由谁来负责？ | 组件 ID、源代码及测试用例。 |
| 发布 | 哪些组件应该被一起部署或使用？ | 涉及的组件 ID 及修订版本、选定的产物及其版本信息。 |
| 出版发行 | 这些产物最终会去往何处呢？ | 具体的产物、其分发名称、目标位置以及分发渠道。 |

一个组件组可以不发布任何产物，也可以生成多个产物；一个产物可以由多个组件组合而成；而一个发布版本则可以包含多个独立版本化的组件产物。发布策略决定了这些产物应被分发到哪些地方。仅凭可见性或类型本身，并不能决定是否具有发布权限。

例如，`Clock.Core` 组件可以通过 NuGet 发布为[`PackageId`](https://learn.microsoft.com/en-us/nuget/reference/msbuild-targets#pack-target)或 `Example.Clock`。更改该包的 ID 并不会影响组件的 ID。然而，当一个 Node.js 组件同时使用 `package.json` 作为源代码和分发包的 ID 时，更改 `name` 就会导致这两个标识都发生改变。

## 来源

- **依据** [初步构想，第一轮](sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)第 1 项，涉及将 `eng` 作为软件进行治理和安装，以及[工具选择，第三轮](sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3)中有关在本仓库和其他仓库使用 APM 包的内容。
- **依据** [ADR-0009](../../02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)涉及归属关系、生态系统名称以及相关承诺。在[第二轮的初步设想中](sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-2)，这些方面被提了出来供进一步讨论。
- **参考** 用于区分组件标识与发布内容的[身份评审](../../02-architecture/zh-Hans/adr/0003-use-native-project-identities.md#human-inputs)流程。上述链接中的原生规范详细说明了可使用的名称及其含义。
