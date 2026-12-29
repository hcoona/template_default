# ADR-0010 — 同步更新项目总表与 eng 内容

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0010-evolve-the-catalog-and-eng-together.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者于 2026-12-16 批准了 [atomic catalog and reader changes](#human-inputs)。钩子和命令行接口使用类型化导出。[调用方选择可执行文件](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)。

## 适用范围

对仓库中的项目总表、其 Pkl 模式及导出格式所做的修改，以及在此仓库中用于解析这些修改的 `eng` 命令。

## 资料来源

<a name="human-inputs"></a>

### 人工输入

[工具选择，第二轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2)要求 Pkl 能够确保同一配置产生一致的结果；[初始构想，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)则需要一款可安装的工程工具。

智能体关于 2026-12-16 项目总表评审的总结：维护者提议在同一仓库中原子性地变更项目总表及其读取器。他们采纳了智能体的建议，保留带类型的 Pkl CLI 导出，取消独立的格式版本控制，并通过构建选择来处理过时的可执行文件。

### 先前的决策与约束

[ADR-0004](0004-package-eng-as-a-dotnet-tool.md) 选择了 .NET 工具交付方式；[ADR-0009](0009-distinguish-groups-components-and-projects.md) 定义了项目总表的归属关系与注册语义。

### 智能体的提议与研究

智能体对比了 [Pkl CLI](https://pkl-lang.org/main/current/pkl-cli/index.html) 与 [绑定接口](https://pkl-lang.org/main/current/bindings-specification/index.html)。通过 [生产者测试](../../../06-acceptance/zh-Hans/verification/catalog/README.md#typed-export) 和 [.NET 原型](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/catalog-inputs.md)，验证了自定义输出、类型不匹配及读取器行为。

## 背景

项目总表中的字段可保持其名称与类型，而其路径基可变更；校验规则亦可变更而不影响项目总表。因此，旧的可执行文件可能接受所有字段却返回错误的责任主体。仓库可在单次变更中构建并测试接口的两端。

## 决策驱动因素

保持读取器与校验规则最新，保留所有声明，复用检出目录中的 Pkl 工具链，避免配置重复。

## 考虑过的方案

| 选项 | 确立内容 | 成本或差距 |
| --- | --- | --- |
| 独立地为导出内容设置版本号。 | 读者可以拒绝接受那些被明确标记为不兼容的格式。 | 需要跟踪哪些变更需要生成新版本。标记机制无法检测到失效的确认逻辑。 |
| 从检出目录构建读取器，并评估其生成的导出内容。 | 规则变更与数据变更应同步进行。Pkl 会检查导入的数据类型。 | 执行时需要当前的构建版本以及相应的 Pkl 文件。 |
| 直接渲染作者的模块。 | 仅使用一次 Pkl 调用，且不涉及导出模块。 | 自定义输出可以省略声明。不相关的模块可能会渲染出相同的字段。 |
| 提交生成的 JSON。 | 读者无需使用 Pkl 即可进行操作。 | 任何本地编辑操作都需要重新生成相关内容并进行新鲜度检查。 |

<a name="decision"></a>

## 决策

提交对项目总表契约的修改时，须同步更新所有受影响的声明、模式、导出、`eng` 逻辑、检查规则及使用指南。若普通注册操作依赖现有契约，则无需对读取逻辑进行相应修改。

每次调用时，通过 `pkl eval` 使用 [类型化导出](../../../../verification/catalog/Export.pkl)。生成的 JSON 数据仅在当前检出目录内有效，须确保读取工具与项目总表格式匹配。无需支持跨修订版的兼容性，亦无需单独的格式版本。

开发时从当前工作树选取 [读者输入](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)，包含未提交的修改；CI 验证时则从被验证的特定修订版选取。打包与发布流程须独立于常规的仓库检查。

## 后果

生产端与消费端可在一次提交中同步变更。须评审双方变更并独立验证结果行为。成功的解码无法确定具体是哪个构建版本执行了操作；若使用其他仓库提供的工具，须遵循该仓库自身的兼容性策略。

## 确认

运行[生产者检查](../../../06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)和[输入模型检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#catalog-inputs)。在同一检出目录下执行[项目总表评估](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#catalog-evaluation)和[构建方案选择](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-004)操作，其中可包含仅涉及规则调整的变更。

## 相关工件

- [评估契约](../../../../../scopes/eng/docs/04-contracts/zh-Hans/catalog-evaluation.md)
- [仓库钩子](../../../01-governance/zh-Hans/repository-checks.md#before-a-commit)

## 替代关系

此项决策无前序或后继。
