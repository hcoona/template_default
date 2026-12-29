# ADR-0006 — 选择各生态系统的初始工具链

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0006-select-the-initial-ecosystem-toolchains.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者在 2026 年 12 月 15 日接受了[初始选择](#toolchain-review)。这一决定为项目检查的规划确立了默认方案。版本问题的处理、软件的安装以及相关规定的执行则是另外几项需要独立完成的工作。

## 作用域

使用该模板创建的第一个 C#、Python 项目，以及 TypeScript 或 JavaScript 项目。

## 来源

### 人类输入

[工具选择，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)提出使用 mise、按生态系统管理依赖，并共享 hk 检查。

<a name="toolchain-review"></a>

#### 工具链评审

智能体对 2026-12-15 日进行的评审总结如下：维护者要求对比当前可用的工具，包括 Ruff 和 Pyrefly，并同意暂时采用智能体推荐的组合方案。智能体首先推荐使用 Pyrefly，同时也将 ty 作为备用选项提供。

### 先前决策与约束

[ADR-0004](0004-package-eng-as-a-dotnet-tool.md)规定 `eng` 项目应使用 .NET 11 作为开发框架。在引入依赖项时，请遵守[版本管理政策](../../../01-governance/zh-Hans/sources/2026-12-14_03_dependency-version-management.md)。

### 智能体提案与相关研究

该智能体对比了那些在临时项目中被用于不同可见性级别、不同类型任务以及承担不同测试职责的工具。以下的[观测结果](#confirmation)为这些选择提供了依据，这些观测结果涵盖了少量配置相关及诊断信息相关的案例。

## 背景

同一规则可能需要对属于多个组件组的库应用，但同时要确保这些库的测试代码以及其中包含的嵌套应用程序不受影响。

## 决策依据

确保针对不同角色的规则能够被清晰地表达出来，保留对所有项目类型的检查功能，同时避免为了完成同一项检查而需要使用两种不同的工具。

## 备选方案

- [Pyrefly](https://pyrefly.org/en/docs/configuration/)为选定的库提供了严格的预设规则。[ty](https://docs.astral.sh/ty/reference/configuration/#overrides)在处理样本中路径重叠的情况时，所需进行的处理工作较少。而 Ruff 可以通过这两种检查工具来提供注释规则。
- Biome 和 Oxc 都将这些样本代码检查规则应用到了目标文件上。Oxc 为那些未得到处理的 Promise 提供了[类型感知的代码检查功能](https://oxc.rs/docs/guide/usage/linter/type-aware)，而相应的[Biome 规则](https://biomejs.dev/linter/rules/no-floating-promises/javascript/)仍处于实验阶段。此外，还通过单独的编译器检查来确保那些被代码检查规则忽略的文件仍然能够得到覆盖。

<a name="decision"></a>

## 决策

在添加每个生态系统时，请使用这些默认设置。

| 生态系统 | 项目开发工具 | 格式设置 | 静态分析 | 类型 | 测试 |
| --- | --- | --- | --- | --- | --- |
| C# | .NET SDK、NuGet 以及 .NET 工具 | `dotnet format` | Roslyn 分析器 | C# 编译器 | MSTest |
| Python | uv | Ruff | Ruff | Pyrefly | pytest |
| TypeScript 与 JavaScript | pnpm | Oxfmt | 具备类型识别功能的 Oxlint 工具 | TypeScript 7 (`tsc`) | Vitest |

## 影响

每个生态系统都拥有自己的清单文件和锁文件。一个项目的实际配置决定了哪些文件会受到影响，以及哪些规则会被启用。至于这些规则的严格程度、JavaScript 类型检查的作用域以及钩子的选择方式，目前仍然没有定论。

<a name="confirmation"></a>

## 确认方法

对于每个生态系统，需分别检查相应的库、其测试用例以及嵌套应用程序。在其中设置一条通用违规规则和一条与特定角色相关的违规规则。同时需要验证预期的诊断信息是否能够正确显示，以及在这些规则不适用的范围内，这些诊断信息是否应该不存在。

在 2026 年 12 月 15 日测试的临时 Linux 样本中，Ruff 0.17.7、Pyrefly 1.5.3 以及 ty 1.4.0 在调整了 Pyrefly 的重叠规则后，成功区分了这 11 个 Python 案例；其中有两个子案例最初被应用了父规则。Oxlint 1.97.0 和 Biome 2.6.11 则成功区分了这 22 个 JS 和 TS 文件。在将某个有错误的 TS 文件从代码检查工具中排除出来，但仍将其保留在编译器项目中后，Oxlint 在进行类型检查时发现了 10 处类型错误，而 TypeScript 7.0.2 则检测出了 11 处类型错误。这些测试并未对比不同的运行器，也没有衡量 CI 的运行性能。

## 相关产物

[仓库检查项](../../../01-governance/zh-Hans/repository-checks.md)列出了贡献者今天可以执行的检查项目。

## 替代关系

该记录没有前身，也没有替代品。
