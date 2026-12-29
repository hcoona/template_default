# ADR-0006 — 选择初始工具链

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0006-select-the-initial-ecosystem-toolchains.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者于 2026 年 12 月 15 日接受了 [初始选择](#toolchain-review)，从而为规划项目检查确立了默认方案。版本解析、安装及执行属于独立的工作项。

## 适用范围

该模板中首个使用 C#、Python、TypeScript 或 JavaScript 开发的项目。

## 资料来源

### 人工输入

[工具选择，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)要求实施针对不同生态系统的依赖管理机制，并进行统一的检查操作。

<a name="toolchain-review"></a>

#### 工具链评审

智能体关于 2026-12-15 日聊天评审的总结：维护者要求对比当前可用的工具，包括 Ruff 和 Pyrefly，并同意暂时采用智能体推荐的组合方案。智能体首先推荐使用 Pyrefly，同时将 ty 作为备选方案。

### 先前的决策与约束

[ADR-0004](0004-package-eng-as-a-dotnet-tool.md) 选定 .NET 11 用于 `eng` 项目。引入依赖项时须遵循 [版本策略](../../../01-governance/zh-Hans/sources/2026-12-14_03_dependency-version-management.md)。

### 智能体的提议与研究

该智能体在不同可见性、类型及测试角色下的临时项目中对比了工具。[以下的观测结果](#confirmation) 为工具选型提供了依据，这些观测结果涵盖少量配置与诊断信息用例。

## 背景

同一规则需适用于多个组件组中的库，同时确保其测试代码及嵌套应用不受影响。

## 决策驱动因素

保持角色特定规则的可表达性，保留完整的项目类型检查，并避免为同一检查项使用两种工具。

## 考虑过的方案

- [Pyrefly](https://pyrefly.org/en/docs/configuration/)为选定库提供严格预设；[ty](https://docs.astral.sh/ty/reference/configuration/#overrides)在样本中处理重叠路径时所需干预较少；Ruff 可为任一检查器提供注释规则。
- Biome 与 Oxc 均将示例 lint 规则应用于目标文件。Oxc 针对未处理的承诺提供了 [类型感知 lint](https://oxc.rs/docs/guide/usage/linter/type-aware)，而对应的 [Biome 规则](https://biomejs.dev/linter/rules/no-floating-promises/javascript/) 尚处于实验阶段。独立的编译器检查确保未被 lint 覆盖的文件仍受保护。

<a name="decision"></a>

## 决策

在为每个生态系统添加配置时，请使用这些默认值。

| 生态系统 | 项目工具 | 格式设置 | 静态分析 | 类型 | 测试 |
| --- | --- | --- | --- | --- | --- |
| C# | .NET SDK、NuGet 以及 .NET 工具 | `dotnet format` | Roslyn 分析器 | C# 编译器 | MSTest |
| Python | uv | Ruff | Ruff | Pyrefly | pytest |
| TypeScript 与 JavaScript | pnpm | Oxfmt | 具备类型感知能力的 Oxlint 规则 | TypeScript 7 (`tsc`) | Vitest |

## 后果

每个生态系统均管理自身的声明文件与锁文件。项目实际配置决定了受覆盖的文件范围及启用的规则。严格程度、JavaScript 类型检查作用域以及钩子选择目前尚未确定。

<a name="confirmation"></a>

## 确认

针对每个生态系统，需在库、其测试用例及嵌套应用程序上运行检查。植入一条通用违规项与一条特定角色违规项，验证预期的诊断信息是否出现，并确认在特定角色范围外这些诊断信息不存在。

在 2026-12-15 的临时 Linux 样本中，Ruff 0.17.7、Pyrefly 1.5.3 及 ty 1.4.0 在调整 Pyrefly 重叠规则后，成功区分了 11 个 Python 用例。其中两个子用例最初被父规则误判。Oxlint 1.97.0 与 Biome 2.6.11 成功区分了 22 个 JS 和 TS 文件。在 lint 检查中将一个存在错误的 TS 文件保留在编译器项目中，Oxlint 的类型检查检出 10 处类型错误，TypeScript 7.0.2 检出 11 处。这些探针未对比测试运行器，也未评估 CI 性能。

## 相关工件

[仓库检查](../../../01-governance/zh-Hans/repository-checks.md)列出了贡献者当前可执行的检查项。

## 替代关系

本记录无前序记录或后继记录。
