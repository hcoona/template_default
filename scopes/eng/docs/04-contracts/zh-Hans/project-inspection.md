# 项目检查

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../project-inspection.md) · 简体中文机器译本，请以原文为准。

[子槽位](layout.md) 并非项目文件夹。即使 Git 忽略了这些文件，责任主体也无法注册责任主体直接下属的 `scopes/` 目录中的文件。子项目需要拥有属于自己的责任主体注册信息。

这些[命令](../../02-architecture/zh-Hans/ownership.md)以相同的方式解析文件，它们的区别仅在于需要检查哪些文件。本契约假定存在一个稳定的检出目录。

首先进行[路径观测](checkout-access.md#observations-at-a-path)操作。将文件缺失、访问被禁止以及读取失败等情况区分开来。只有当文件内容完整时，才对其进行解读。

<a name="classification-and-identity"></a>

## 分类与识别

无论是否完成注册，都应独立应用[声明标准](../../03-requirements/zh-Hans/first-version.md#project-declarations)和[部署证据要求](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)。需明确区分项目、配置、已验证的部署情况以及尚未解决的证据问题。对于明确的测试声明，应单独进行记录。切勿执行项目代码，也不得将测试文件名作为证据使用。

对于每个主要项目，请提供以下观测结果中的一项，以便提交至[归属关系确认流程](../../../specs/CatalogInputs.tla)中处理。该目录清单将确定哪些声明需要提供证据来证明其归属关系。

| 主要项目证据 | 对组件 ID 声明集合的影响 |
| --- | --- |
| 一个名称已被确认、且可以使用的项目 | 应用[生态系统分析方法](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity)，保留所有相互竞争的主张以便进行对比分析。 |
| 已确认的缺席情况，或那些能够彻底排除身份验证可能性的明显缺陷，例如缺少必要的姓名信息。 | 保持责任主体边界不明确的状态。无需提交任何标识信息，其他责任主体仍可以自行处理相关事宜。 |
| 那些难以理解或未被注意到的声明，以及那些可能掩盖某些事实的不确定性因素 | 该声明集不完整。在所有检出目录中，均未给出明确的归属关系说明。 |

一个文件可以在不提供可用名称的情况下声明一个项目；相反，即使某些细节尚未确定，完整的验证过程也能够判断出该项目是否需要特定的名称。这种不确定性只会影响文件的格式及验证结果，而与任何无关的责任主体无关。如果某个文件的格式存在明显错误，那么它将无法被识别为有效的项目，进而也会导致验证失败。如果某种格式不被支持，或者现有证据存在矛盾，导致无法确定某个 ID 的合法性，那么就应该记录下这种不确定性。切勿从目录中、其他项目中或父组件中借用名称。

即使禁用了 uv 包装，`tool.hatch.build.targets` 中的 Python [构建目标](https://hatch.pypa.io/latest/config/build/#build-targets) 仍然属于独立的项目证据。在应用[共享环境例外规则](../../03-requirements/zh-Hans/first-version.md#shared-configuration)之前，请先验证项目名称的正确性。

对于仅限于工作区设置的私有 Node.js 清单，可以在 `workspaces` 或 `workspaces.packages` 中查找非空的成员模式。如果这些文件中不存在相应的内容，请检查相邻的[pnpm 工作区文件](https://pnpm.io/workspaces)中的 `packages` 部分。在查看这些声明时，请不要展开通配符表达式或加载相关成员信息。仅使用 Prettier 和 ESLint 进行配置并不足以构成一个有效的入口点。在这种情况下，包的导出功能，或者通过 `start` 或 `start:` 命令直接启动 Node.js 应用程序，才会具有更高的优先级。系统也会识别本地 JS 或 TS 文件路径，以及简单的字面参数，例如 `node ./server.js --port 3000`。在将启动脚本作为证据使用时，必须为每种启动方式提供相应的字符串，且这些字符串的顺序不应受键序的影响。如果某个不透明的启动命令是区分工作区与应用程序的唯一证据，那么应说明其中存在的不确定性，并且绝对不要执行该命令。应要求为这些标识指定一个[便于使用的名称](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#name)，同时保留原有的作用域设置及旧有使用习惯，而非强制实施新的包发布规则。

对于仅限使用方使用的[APM 清单](https://microsoft.github.io/apm/reference/manifest-schema/)，请查看其中所采用的证据结构：依赖关系组件组必须以列表形式存在于 `dependencies` 或 `devDependencies` 字段中。对于 `targets` 字段，应接受非空字符串或字符串列表作为输入，但其旧式拼写 `target` 也是被允许的，但两者不能同时使用。目标可用性及依赖关系的解析工作应由 APM 来完成。

对于 APM 智能体包，请查阅相关的 `SKILL.md` 文件、[技能集合](https://microsoft.github.io/apm/reference/package-types/)以及所使用的[基础功能模块](https://microsoft.github.io/apm/producer/write-primitives/)。在包根目录下，可以找到 `*.agent.md`、`*.instructions.md` 和 `*.prompt.md` 文件；同时，在[钩子目录](https://github.com/microsoft/apm/blob/v1.0.0/src/apm_cli/integration/hook_integrator.py)中也能找到直接的 JSON 格式文件。在 `.apm/` 目录下，可以直接查看提示信息，而 `instructions/` 和 `agents/` 目录则分别用于存储使用说明和智能体代码。即使在安装过程中没有复制任何文件，本地编译仍然可以使用嵌套指令。对于智能体树结构中的 Markdown 文件以及根目录下的智能体文件，应遵守 APM 的[智能体声明规则](https://github.com/microsoft/apm/blob/v1.0.0/src/apm_cli/install/primitive_classification.py)。空目录、名称类似于可选目录的普通文件、仅用于存储文档的前置内容文件，以及经过验证的安装结果，都不会生成任何可用于构建软件包的证据。即使已经知道了某个原始数据的创建者，也仍应检查相关的副本。如果某个目录无法被读取，或者某些副本存在争议，那么无论文件的具体排列顺序如何，这些证据都无法被有效处理。

<a name="ruby-gems"></a>

## Ruby gem 包

[加载 gemspec 文件](https://github.com/ruby/rubygems/blob/v4.0.20/lib/rubygems/specification.rb) 会执行 Ruby 代码。在发现阶段请勿加载该文件。应接受以下限制性规定，而不是在任意的 Ruby 代码中搜索变量赋值语句：

```ruby
require_relative "build/package"

Gem::Specification.new("Clock-Tools", &Package.method(:configure))
```

请使用小写的 `.gemspec` 后缀、双引号、单行语句格式，并遵循所显示的拼写规则。既可以不使用本地导入功能，也可以不传递配置参数。请使用简单的相对导入路径（由 ASCII 字母、数字、下划线和连字符组成），指定一个常量接收者，并使用小写的方法名称。空行以及仅包含第一列内容的注释并不属于有效的代码语句。构造函数的名称必须由 ASCII 字母、数字、点号、下划线或连字符组成，且至少包含一个字母，同时不能以标点符号开头。名称的大小写需保持一致。不得在构造函数名称中插入任何其他内容、添加额外的代码语句，也不允许从路径中获取隐式的标识符。在处理这些情况时，应报告其中存在的不确定性，而不是直接执行代码或试图解决可能存在的冲突。

构造函数会提供所声明的 ID。[原生运行](ruby.md)必须确认最终的 RubyGems 名称，包括任何配置文件所产生的影响。这一过程并不涉及对任意 Ruby 语法、打包方式或可加载性的验证。应使用带有“惰性后缀”（如 `.gemspec.in`）的测试夹具来进行测试。

<a name="registration-and-diagnostics"></a>

## 注册与诊断信息

通过文件名以及输入的责任主体来匹配注册信息。一个组件组及其对应的组件可以共享相同的[名称与相对项目路径](../../06-acceptance/zh-Hans/first-version.md#project-ownership)。新增的项目虽然会影响到自身的验证结果或直接查找功能，但不会影响其他无关组件的身份信息。

请报告相关路径、导致检测失败的观测结果，以及任何需要用来解释这一结果的冲突性声明。在 `relatedPaths` 列表中找出存在格式错误的智能体文件。当查询结果指向某个文件时，检测失败并不会自动消除那些已被独立记录下来的注册冲突。请将尚未被解决的文件与实际缺失的文件区分开来。即使扫描不完整，仍然能够在检测到的路径上发现缺陷。请参阅[成对结果](../../06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict)以及[候选版本证据模型](../../06-acceptance/zh-Hans/verification/README.md#candidate-evidence)。
