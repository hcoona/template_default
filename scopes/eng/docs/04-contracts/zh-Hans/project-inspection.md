# 项目检查

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../project-inspection.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[子槽位](layout.md)并非项目文件夹。即使 Git 对此忽略，注册主体也无法主张拥有责任主体直接 `scopes/` 目录下的文件。子项目需要拥有属于自己的责任主体注册信息。

这些 [命令](../../02-architecture/zh-Hans/ownership.md) 以相同方式解析文件，区别仅在于需要检查的文件范围。本契约假定存在一个稳定的检出目录。

首先从 [路径观测结果](checkout-access.md#observations-at-a-path) 开始。需将文件缺失、访问被禁止以及读取失败的情况区分开来，且仅对完整的文件内容进行解读。

<a name="classification-and-identity"></a>

## 分类与识别

应用 [声明标准](../../03-requirements/zh-Hans/first-version.md#project-declarations) 和 [部署证据](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures) 时，须独立于注册过程。需区分项目、配置、已验证的部署以及未解决的证据。应单独记录明确的测试声明；严禁执行项目代码，也不得将测试文件名作为证据。

针对每个主项目，需提供以下观测结果之一以支持 [归属关系确认](../../../specs/CatalogInputs.tla)。项目总表将确定哪些声明需要身份证据。

| 主项目的证据 | 对组件 ID 主张集合的影响 |
| --- | --- |
| 已确认的项目，且具有可用的名称 | 应用 [生态系统映射](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity)，保留所有竞争性主张以供比对。 |
| 已确认不存在，或存在足以排除 ID 认定的决定性缺陷（例如缺少必需的名称）。 | 保持责任主体边界未决状态，不得贡献任何 ID。其他责任主体仍可继续处理。 |
| 无法读取或未观测到的声明，或可能掩盖主张的不确定性。 | 该主张集合不完整。请在检出目录中扣留所有关于归属关系的肯定性答复。 |

文件可在不提供可用名称的情况下声明项目。反之，即便角色尚不确定，完整解析亦可排除所需名称。此不确定性仅影响文件及验证过程，而不涉及无关责任主体的身份。若声明格式明显错误，则无法提供标识符且验证失败。若格式不受支持或证据冲突导致无法排除可能的标识符，则应记录不确定性。切勿从目录、其他项目或父组件中借用名称。

即使在禁用了 uv 包装的情况下，`tool.hatch.build.targets` 下的 Python[构建目标](https://hatch.pypa.io/latest/config/build/#build-targets)仍然属于独立的项目证据。在应用[共享环境例外规则](../../03-requirements/zh-Hans/first-version.md#shared-configuration)之前，必须先验证项目名称的准确性。

对于仅限于工作区设置的私有 Node.js 声明文件，请在 `workspaces` 或 `workspaces.packages` 中查找非空成员模式；若未找到，则检查相邻的 [pnpm 工作区文件](https://pnpm.io/workspaces) 中的 `packages` 部分。检查声明时，无需展开通配符或加载成员。仅凭 Prettier 和 ESLint 配置无法确定入口点；包的导出方式，或是 `start` 或 `start:` 变体中的直接 Node.js 启动命令具有优先性。需识别本地 JS 或 TS 路径及简单字面参数（例如 `node ./server.js --port 3000`）。若使用启动脚本作为证据，必须为每种启动变体提供字符串形式的参数，且不受键值顺序影响。若区分工作区与应用的唯一证据是一个不透明的启动命令，则应报告不确定性并严禁执行。确立身份需要求提供 [可用的名称](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#name)，同时保留作用域和旧有大小写格式，而非强制推行新的包发布策略。

对于仅限消费者的 [APM 声明文件](https://microsoft.github.io/apm/reference/manifest-schema/)，检查用作证据的结构：依赖组必须在 `dependencies` 或 `devDependencies` 下以列表形式存在。`targets` 可接受非空字符串或其旧式拼写 `target` 的字符串列表，但二者不可兼用。目标可用性及其依赖解析交由 APM 处理。

对于 APM 交付包，需检查其关联的 `SKILL.md` 文件、[技能集合](https://microsoft.github.io/apm/reference/package-types/) 及已编写的 [基础组件](https://microsoft.github.io/apm/producer/write-primitives/)。同时，需检查包根目录下是否存在 `*.agent.md`、`*.instructions.md` 和 `*.prompt.md` 文件，并检查两个 [钩子目录](https://github.com/microsoft/apm/blob/v1.0.0/src/apm_cli/integration/hook_integrator.py) 中是否直接包含 JSON 文件。在 `.apm/` 目录下，仅需检查直接的提示文件，以及 `instructions/` 和 `agents/` 子目录中的内容。即使安装部署未复制副本，本地编译仍可使用嵌套指令。对智能体树及根目录下的 Markdown 文件，须应用 APM 的 [智能体声明规则](https://github.com/microsoft/apm/blob/v1.0.0/src/apm_cli/install/primitive_classification.py)。空目录、命名类似可选目录的普通文件、仅含文档前置元数据以及已验证的部署版本，均不提供交付包证据。即使已知某已编写的基础组件，仍需检查相关文件。若目录无法读取或副本存在争议，无论文件顺序如何，证据均视为未决。

<a name="ruby-gems"></a>

## Ruby 包

[加载 gemspec](https://github.com/ruby/rubygems/blob/v4.0.20/lib/rubygems/specification.rb) 会执行 Ruby 代码。发现阶段不得加载它。应接受以下受限声明，而非在任意 Ruby 代码中搜索名称赋值：

```ruby
require_relative "build/package"

Gem::Specification.new("Clock-Tools", &Package.method(:configure))
```

应使用小写的 `.gemspec` 后缀、双引号、第一列语句以及所示拼写。本地导入或配置参数可省略。请使用由 ASCII 字母、数字、下划线和连字符组成的简单相对导入片段，单个常量接收者以及小写方法标识符。空行和第一列注释不属于语句。必须使用由 ASCII 字母、数字、点号、下划线或连字符组成的字面构造器名称，且至少包含一个字母，不得以标点符号开头。保留大小写。不得进行插值、添加额外语句或从路径中隐式获取标识符。在配置文件范围之外，遇到不确定性时，应报告该情况，而非执行代码或清除可能的竞争性主张。

构造器提供声明的标识符。[原生运行](ruby.md) 必须确认最终的 RubyGems 名称，包括已加载配置器的任何影响。这并非对任意 Ruby 语法、打包或可加载性的校验。使用带有惰性后缀（如 `.gemspec.in`）的测试夹具。

<a name="registration-and-diagnostics"></a>

## 注册与诊断信息

必须根据精确的文件名及责任主体类型匹配注册记录。组件与组件组可共享相同的[名称及相对项目路径](../../06-acceptance/zh-Hans/first-version.md#project-ownership)。新增项目可能导致验证失效或其自身的直接查找失败，但不影响无关组件的身份主张。

报告路径、失败的观测结果及解释该结果所需的竞争性声明。在 `relatedPaths` 中识别格式错误的辅助智能体文件。当查询解析为文件时，失败的检查不会抹去已独立知晓的注册冲突。将未解析的文件与缺失的文件区分开。不完整的扫描仍可在观测路径上报缺陷。参见[成对结果](../../06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict)和[候选证据模型](../../06-acceptance/zh-Hans/verification/README.md#candidate-evidence)。
