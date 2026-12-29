# 组件分类

> [中文目录](index.md) · [原文](../component-classification.md) · [术语表](glossary.md) · 简体中文机器译本，请以原文为准。

可以使用[作用域模型](../../02-architecture/zh-Hans/engineering-scopes.md)和[项目总表](../../../repoCatalog.pkl)来区分归属关系与参与关系。

| 术语 | 问题 | 示例 |
| --- | --- | --- |
| 仓库 | 哪些规则和检查适用于整个检出目录过程？ | 仓库规定了 CI 证据的相关需求。 |
| 组件组 | 哪些组件应该被归为一类？ | `Checkout` 的成员包括 `Orders` 和 `Billing`。 |
| [联合契约](../../03-requirements/zh-Hans/joint-contracts.md#joint-001) | 谁会承诺某种具体的交互行为，却不对其中的参与者负责呢？ | `Settlement` 引用了 `Orders` 和 `Billing`，但二者均不是其成员。 |
| 组件 | 谁会做出独立的支持承诺？ | `Orders` 模块负责订单内容的校验，以及为此保证所设计的测试。 |
| 项目 | 生态系统会构建什么、打包什么或测试什么？ | `Orders.csproj`、`Orders.Rules.csproj` 和 `Orders.UnitTests.csproj` 是归属于 `Orders` 的三个项目。 |

一个组件可以独立存在，也可以属于某个组件组。每个项目都有 [一个责任主体](../../02-architecture/zh-Hans/repository-layout.md#registration)。一个组件组可以直接拥有其共享测试项目。

检查文件声明的内容。根目录的 [apm.yml](../../../../apm.yml) 消费技能，[pyproject.toml](../../../../pyproject.toml) 配置共享脚本环境，两者均未在此声明项目。每个 [技能声明文件](../../02-architecture/zh-Hans/apm-packages.md#source-and-consumer) 定义了一个可安装的交付包。仅凭名称或发布标志无法区分这些情况。

<a name="component-identity"></a>

## 组件标识

每个组件都有一个跨仓库的组件 ID，用于关联其需求、源代码和测试。该 ID 源自其 `primaryProject` 的生态系统名称。其他项目保留自身名称，不引入组件 ID。在待评审的修订版中，通过 [责任主体和项目路径](traceability.md#identifiers-and-references) 定位项目。

| 生态系统 | 组件 ID 的来源 | 示例 |
| --- | --- | --- |
| C# / .NET 框架 | 主项目中的[`MSBuildProjectName`](https://learn.microsoft.com/en-us/visualstudio/msbuild/msbuild-reserved-and-well-known-properties)部分，其名称来源于项目文件名，但不包括文件扩展名。 | `Clock.Core.csproj` → `Clock.Core` |
| Python | `pyproject.toml` 中的 [`[project].name`](https://packaging.python.org/en/latest/specifications/pyproject-toml/)，使用 [标准化分发名称](https://packaging.python.org/en/latest/specifications/name-normalization/) | `Clock_Parser` → `clock-parser` |
| Node.js | `package.json` 中的[`name`](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#name)，包括其作用域 | `@example/clock` |
| Ruby 宝石 | 在[支持的 gemspec 构造函数](../../../../scopes/eng/docs/04-contracts/zh-Hans/project-inspection.md#ruby-gems)中使用的原始名称；需通过 RubyGems 在原生环境下进行确认。 | `Clock-Tools` |
| Microsoft APM | 作者包 `apm.yml` 中的顶层 [`name`](https://microsoft.github.io/apm/specs/openapm-v01/) | `contract-review` |

<a name="reviewing-an-identity"></a>

### 审核身份信息

1. 请阅读[主项目](../../02-architecture/zh-Hans/repository-layout.md#registration)中的相关内容。即便是未发布的 Node.js 项目，也必须指定一个原生名称。
2. 根据生态系统的规则解析 ID。需检查整个仓库中 ID 的唯一性。Python 中，`Clock_Parser` 与 `clock.parser` 均解析为 `clock-parser`。需检查大小写不敏感的根节点及身份冲突。
3. 当主项目更名时，若路径变更，则更新 [引用](traceability.md#identifiers-and-references) 及其注册信息；仅移动目录不改变组件 ID。目录名称可与主项目名称不同。

<a name="audience"></a>

## 受众

每个受支持的使用场景均可拥有其特定的受众。

- **公开**指针对本仓库外部消费者提供的支持承诺，需明确文档入口及兼容性保证。
- **私有**指针对仓库或其内部工作流的承诺。内部工具可提供可安装的工件。

<a name="delivery-contract"></a>

## 交付契约

| 类型 | 消费者的使用方式 | 需验证的内容 |
| --- | --- | --- |
| `app` | 安装并运行 CLI 或部署服务。 | 安装、执行方式以及适用的升级或部署路径。 |
| `lib` | 依赖并集成受支持的 API 或模块。 | API 兼容性、版本管理、包内容以及消费者项目中的使用方式。 |
| `apm` | 安装 Microsoft APM 交付包，以获取其中的智能体说明、技能或其他资源。 | 交付包的内容、安装方式及其所暴露资源的行为。 |

一个包可以同时暴露公共库和私有命令。这些用途应分别在 `contracts` 中记录。要求未声明承诺的检查必须报告缺失信息。发布标志无法决定受众。

当辅助工具获得独立契约时，即成为独立组件，即使所有消费者均为内部系统。[评审技能](../../02-architecture/zh-Hans/apm-packages.md) 是私有 APM 包。`eng` CLI 是私有应用程序。

<a name="tests"></a>

## 测试

[将测试套件与其责任主体关联](../../02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md)。组件、组件组或联合契约可拥有多个测试项目。应在测试套件的文档或配置中识别其他参与者。两个测试套件可[运行相同的组件](../../06-acceptance/zh-Hans/groups.md#group-003)，同时验证不同作用域拥有的保证。

使用套件配置和原生测试工具来确定执行内容。像 [Orders.TestUtilities](../../06-acceptance/zh-Hans/groups.md#project-registrations) 这样的库可与测试套件共享责任主体和测试目录，而无需定义任何测试。评审时，需对比待验证的保证与目录的责任主体。仅凭文件名或测试运行器选择无法确立测试套件归属。

<a name="releases-and-publishing"></a>

## 发布与出版

应将组件的发布与分发过程与其归属关系分开规划。发布工作流及其配置格式应保持开放性。

| 作用域 | 问题 | 需要记录哪些内容 |
| --- | --- | --- |
| 组件 | 这种行为究竟该归谁负责？ | 组件 ID、来源及测试信息。 |
| 发布 | 哪些组件可一同发布？ | 参与的组件 ID 及其修订版号、选定的成果文件及其版本信息。 |
| 出版发行 | 每个软件制品应存放于何处？ | 具体的软件制品、其分发名称、目标位置及分发渠道。 |

一个组件可以没有发布版本，也可以贡献多个制品。一个制品可以组合多个组件，而一个发布版本可以聚合多个独立版本化的制品。发布策略决定了各方的分发位置。仅凭可见性或类型本身，并不赋予发布权限。

例如，`Clock.Core` 组件可以在 NuGet 下使用 [`PackageId`](https://learn.microsoft.com/en-us/nuget/reference/msbuild-targets#pack-target) `Example.Clock` 进行发布。更改该包 ID 可保留组件 ID。当 Node.js 组件使用单个 `package.json` 同时作为源码和分发载体时，更改 `name` 字段将同时改变两者的身份。

## 资料来源

- **依据** [初始构想，第一轮](sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)中关于将 `eng` 作为软件进行治理与安装的内容，以及 [工具选择，第三轮](sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3)中关于本地消费及外部获取的 APM 包的相关内容。
- **依据** [ADR-0009](../../02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)涉及归属关系、生态系统名称及承诺。[初始构想，第二轮](sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-2)提出了供审议的维度。
- **参考** 用于区分组件身份与发布的 [身份评审](../../02-architecture/zh-Hans/adr/0003-use-native-project-identities.md#human-inputs)。上述链接中的原生规范描述了可用的名称及其语义。
