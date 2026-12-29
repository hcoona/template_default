# ADR-0010 — 同步演进目录清单与 eng

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0010-evolve-the-catalog-and-eng-together.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者于 2026 年 12 月 16 日批准了[原子级的目录清单更改操作及相应的读取操作](#human-inputs)。该钩子以及 CLI 都使用了类型化的导出功能。接下来是[调用方选择可执行文件进行执行](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)。

## 作用域

本仓库的目录清单、其 Pkl 模式及导出功能，以及用于解析这些内容的 `eng` 命令都发生了变更。

## 来源

<a name="human-inputs"></a>

### 人类输入

[工具选择，第二轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2)要求 Pkl 能够确保同一配置产生一致的结果；[初步构想，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)则需要一款可安装的工程工具。

关于 2026-12-16 目录清单评审的智能体总结：维护者提议在同一仓库中原子性地修改目录清单及其相关读取机制。他们采纳了智能体的建议，继续保留基于 Pkl 格式的 CLI 导出功能，取消独立的格式版本控制机制，并通过构建配置来处理过时的可执行文件。

### 先前决策与约束

[ADR-0004](0004-package-eng-as-a-dotnet-tool.md)选择了 .NET 工具的交付方式。[ADR-0009](0009-distinguish-groups-components-and-projects.md)明确了目录清单的归属关系及注册相关规则。

### 智能体提案与相关研究

该智能体对比了[Pkl CLI](https://pkl-lang.org/main/current/pkl-cli/index.html)与[绑定接口](https://pkl-lang.org/main/current/bindings-specification/index.html)。通过[生产者测试](../../../06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)以及[.NET 原型](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/catalog-inputs.md)，验证了自定义输出格式、类型不匹配问题以及读取器的行为表现。

## 背景

即使目录清单的路径基址发生了变化，其中的字段名称和类型仍然保持不变；验证规则也可以进行修改，而不会影响目录清单本身。因此，一个旧的可执行文件可能会接受所有字段，但返回错误的责任主体信息。通过一次构建操作，仓库就可以同时测试接口的这两方面功能。

## 决策依据

确保读者了解最新的内容及验证规则，保留所有的声明，重用检出目录中的 Pkl 工具链，同时避免配置重复。

## 备选方案

| 选项 | 它所确立的内容 | 成本或缺口 |
| --- | --- | --- |
| 分别为这些导出文件指定不同的版本号。 | 读者可以拒绝接受那些被明确标记为不兼容的格式文件。 | 需要跟踪哪些更改需要生成新的版本。标记工具无法检测到那些已经过时的验证逻辑。 |
| 根据检出目录构建该阅读器，并测试其生成的输出结果是否正确。 | 规则的变更与数据的传输应同步进行。Pkl 会检查导入的数据类型是否正确。 | 在执行时需要当前的构建结果以及相应的 Pkl 文件。 |
| 直接渲染作者的模块 | 仅使用一次 Pkl 调用，且不使用任何导出模块。 | 自定义输出可以省略某些声明。不同的模块可能会渲染出相同的字段内容。 |
| 提交生成的 JSON 数据 | 读者无需使用 Pkl 即可进行操作。 | 每次进行本地编辑后，都需要重新生成相关文件并进行新鲜度检查。 |

<a name="decision"></a>

## 决策

提交一份目录清单契约变更申请，其中应包含所有受影响的声明、模式、导出规则、`eng` 逻辑代码、检查流程以及相关指导文件。对于那些使用现有契约进行的普通注册操作，无需对相应的读取程序进行任何修改。

在每次调用时，通过 `pkl eval` 使用[键入式导出功能](../../../../verification/catalog/Export.pkl)。生成的 JSON 数据仅适用于当前检出目录中的内容。该功能支持将相应的读取器与目录清单配合使用，无需考虑不同修订版本之间的兼容性，也不需要单独指定格式版本。

从当前的工作树中选择用于开发的[读取内容](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)，这些内容包括未提交的修改；同时，也要从正在进行 CI 验证的特定修订版本中选取相应数据。请确保打包和发布过程与常规的仓库检查操作相互独立。

## 影响

生产者和使用方可以在一次提交中同时发生变更。应对双方的变更进行评审，并分别验证修改后的系统行为是否正常。如果解码操作成功，也无法确定是哪个构建版本导致了该结果；而如果使用的是由其他仓库提供的工具，那么就必须遵守该仓库所规定的兼容性要求。

## 确认方法

运行[生产者检查](../../../06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)和[输入模型检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#catalog-inputs)。在同一检出目录上执行[目录清单评估](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#catalog-evaluation)和[构建选择](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-004)操作，其中也包括仅进行规则修改的情况。

## 相关产物

- [评估契约](../../../../../scopes/eng/docs/04-contracts/zh-Hans/catalog-evaluation.md)
- [仓库钩子](../../../01-governance/zh-Hans/repository-checks.md#before-a-commit)

## 替代关系

这一决策没有前例，也无法被其他决策所取代。
