# ADR-0004 — 将 eng 打包为 .NET 11 工具

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0004-package-eng-as-a-dotnet-tool.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

已在[2026-12-15 日的 CLI 评审](#cli-review)中获得仓库维护者的批准。该决策涉及所使用的语言、目标平台以及工具格式。以下的实验内容仍允许采用本地更新方式来进行操作。

## 作用域

该仓库的工程 CLI 工具 `eng` 的实现平台及打包流程。

## 来源

### 人类输入

[初步构想，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)中的第 1 项要求开发一个受管控且可安装的软件项目。[工具选择，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)列出了三种初始生态系统及其对应的原生工具管理器。

<a name="cli-review"></a>

#### CLI 评审

2026-12-15 聊天评审的智能体总结：维护者同意在 .NET 11 环境下使用 C# 语言，同时同意将 `eng` 作为 .NET 工具进行打包安装，并初步确定 `eng context` 及 `eng verify projects` 为该工具的作用域。他们建议选择 `hcoona/three` 作为 SDK，并询问如何在当地环境中安装这些修改内容。以下的本地安装测试正是针对这一问题进行的。

### 先前决策与约束

`eng` 是一款[私有应用程序](../../../01-governance/zh-Hans/component-classification.md#delivery-contract)。其 SDK 及包依赖项需遵循[依赖版本管理政策](../../../01-governance/zh-Hans/sources/2026-12-14_03_dependency-version-management.md)。

### 智能体提案与相关研究

在[工作流程讨论](../../../01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)中，用户消息 `7b5e3696-310a-4b7a-a526-459c86504b36` 提到，在示例后端开发中应使用 C# 和 .NET 11 技术。关于在 CLI 开发中使用 C# 的建议，来源于最终助手的回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 中的第 6 节内容。

在 `hcoona/three` 中，[global.json](https://github.com/hcoona/three/blob/698854df46d41f900597392a538e16c412d1f927/global.json) 指定了要使用的 SDK，而 [mise.toml](https://github.com/hcoona/three/blob/698854df46d41f900597392a538e16c412d1f927/mise.toml) 启用了 [mise 的 .NET 版本解析功能](https://mise.jdx.dev/lang/dotnet.html)。这样一来，这两个工具就能从新检出的目录中读取相同的配置信息。

## 背景

贡献者需要一个可安装的工具，以便在开发项目的同时使用它来进行相应的评审工作。正在被评审的某个变更也可能会影响这些评审流程本身；如果使用较早版本的二进制文件来执行评审，可能会导致错误的评审结果。

## 决策依据

使用生态系统中的原生工具，确保依赖关系的解析过程具有可重复性。对比各种方案在处理本地包以及重新构建相同版本的软件时的差异。

## 备选方案

这三个原型都是通过已安装的命令来读取相同的 APM 清单。这里真正关键的区别在于：在完成构建之后，这些系统在安装过程中需要执行哪些不同的操作。

| 候选版本 | 已进行本地安装测试 | 成本 |
| --- | --- | --- |
| C# 与[.NET 工具](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install) | 该工具包包含了其对应的 YAML 解析器。只要安装了运行环境，一个空的工具目录以及本地的工具包就足以满足使用需求了。 | 需要相应的 SDK 进行构建，同时还需要兼容的运行环境才能执行。如果重新使用原有的安装路径，就可以保留之前的构建结果。 |
| Python 与[uv](https://docs.astral.sh/uv/concepts/projects/sync/) | 无论是通过锁定项目进行同步，还是单独进行组件安装，最终都能得到可执行文件。 | 该软件工程项目在其开发环境中需要使用 PyYAML。由于使用了同步后的环境，导致探针中的某个源代码文件被遗漏了，未能进行相应的修改。 |
| JavaScript 与[pnpm](https://pnpm.io/cli/pack) | 使用被冻结的锁文件，将本地的 tarball 文件安装到了使用方系统中。 | 该使用方另行解决了 YAML 解析器的相关问题，并且对于已经更改的 tarball 文件，需要一个新的锁定机制。 |

<a name="decision"></a>

## 决策

在 .NET 11 环境下，使用 C# 实现 `eng` 功能，并将其打包为 .NET 工具进行安装。

## 影响

开发 CLI 的贡献者需要使用[global.json](../../../../../global.json)中指定的 SDK。所选择的根级 SDK 也会影响其作用域内的其他 .NET 项目。该包格式支持在本地进行安装，而无需将其发布到 NuGet.org 上。同时，包的版本号及更新策略也由用户自行决定。

<a name="confirmation"></a>

## 确认方法

请确认该 C# 项目的目标平台为 .NET 11，然后针对其打包后的可执行文件运行[安装测试场景](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-003)。[安装测试](../../../../../scopes/eng/tests/test_eng_delivery.py)会使用来自不同本地环境的、相同版本的 CLI 构建版本来执行两次测试。

**原型观测结果**

在基于 SDK 11.0.101 的独立 Linux x64 原型系统中，即使重新安装或更新 0.1.0 版本，已构建好的软件版本也会保持不变。如果将重新构建后的软件包安装到空的工具目录中，或者先卸载原有版本再重新安装，那么就会使用新构建的版本。即使安装程序显示安装成功，也可以通过输出结果来区分不同版本的软件。

## 相关产物

- [工程 CLI 的作用域与需求](../../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)
- [SDK 选择](../../../01-governance/zh-Hans/repository-checks.md)

## 替代关系

这一决策没有前例，也无法被其他决策所取代。
