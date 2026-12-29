# ADR-0004 — 将 eng 包作为 .NET 11 工具进行打包

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0004-package-eng-as-a-dotnet-tool.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

已在 [2026-12-15 的 CLI 评审](#cli-review) 中获得仓库维护者的认可。该决策涵盖所使用的语言、目标平台及工具格式。以下实验保留本地更新流程待定。

## 适用范围

仓库中的工程 CLI `eng` 的实现平台与打包方式。

## 资料来源

### 人工输入

[初始构想，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1) 中的第 1 项要求一个受管制的、可安装的软件项目。[工具选择，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) 确定了三种初始生态系统及其原生工具管理器。

<a name="cli-review"></a>

#### CLI 评审

2026-12-15 聊天评审的智能体摘要：维护者批准使用 C# 在 .NET 11 上开发 `eng`，将其打包并安装为 .NET 工具，并确定了 `eng context` 和 `eng verify projects` 的初始作用域。他们指向 `hcoona/three` 以选择 SDK，并询问如何本地安装这些修改。下方的本地安装测试旨在回答这一问题。

### 先前的决策与约束

`eng` 是一个 [私有应用程序](../../../01-governance/zh-Hans/component-classification.md#delivery-contract)。其 SDK 及包依赖项需遵循 [依赖版本管理策略](../../../01-governance/zh-Hans/sources/2026-12-14_03_dependency-version-management.md)。

### 智能体的提议与研究

在 [工作流讨论](../../../01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md) 中，用户消息 `7b5e3696-310a-4b7a-a526-459c86504b36` 指定示例后端使用 C# 和 .NET 11。关于 CLI 应使用 C# 的建议源自最终助手回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 的第 6 节。

在 `hcoona/three` 中，[global.json](https://github.com/hcoona/three/blob/698854df46d41f900597392a538e16c412d1f927/global.json) 选定了 SDK，而 [mise.toml](https://github.com/hcoona/three/blob/698854df46d41f900597392a538e16c412d1f927/mise.toml) 启用了 [mise 的 .NET 版本读取器](https://mise.jdx.dev/lang/dotnet.html)。这使得两个工具均能从新鲜检出的目录中读取同一份声明。

## 背景

贡献者需要一个可安装的工具，以便在开发被检查的项目时同步使用该工具。处于评审中的变更也可能改变检查规则本身，运行早期构建的二进制文件可能导致结果产生误导。

## 决策驱动因素

采用生态系统的原生工具，并确保依赖解析过程可复现。对比各方案在处理本地包及以相同版本重新构建时的表现差异。

## 考虑过的方案

所有三个原型均从已安装的命令中读取相同的 APM 声明文件。此处关键区别在于构建后所需的安装步骤。

| 候选版本 | 已进行本地安装测试 | 成本 |
| --- | --- | --- |
| C# 与 [.NET 工具](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install) | 该工具包自带 YAML 解析器。在运行时已安装的前提下，仅凭空工具目录和本地包即可满足需求。 | 构建需依赖 SDK，执行需兼容的运行时。复用安装路径可保留早期构建产物。 |
| Python 与[uv](https://docs.astral.sh/uv/concepts/projects/sync/) | 锁定项目同步与独立 wheel 安装均能提供可执行文件。 | 该软件运行环境需 PyYAML。复用同步环境导致探针中的源代码修改未被包含。 |
| JavaScript 与[pnpm](https://pnpm.io/cli/pack) | 使用冻结的锁文件将本地 tar 包安装到消费者端。 | 消费者需独立解析 YAML 解析器，且针对已更改的 tarball 文件，需生成新的锁定文件。 |

<a name="decision"></a>

## 决策

在 .NET 11 平台上使用 C# 实现 `eng`，并将其打包为 .NET 工具进行安装。

## 后果

构建 CLI 的贡献者需使用 [global.json](../../../../../global.json) 中指定的 SDK；所选根级 SDK 同样适用于其作用域内的其他 .NET 项目。该包格式支持本地安装，无需发布至 NuGet.org，同时包版本与更新策略保持开放。

<a name="confirmation"></a>

## 确认

需验证 C# 项目是否以 .NET 11 为目标平台，并对打包后的可执行文件运行 [安装场景测试](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-003)；[安装测试](../../../../../scopes/eng/tests/test_eng_delivery.py) 将使用相同版本，分别在两个独立的本地安装环境中构建两次 CLI 进行验证。

**原型观测结果**

在基于 SDK 11.0.101 的隔离 Linux x64 原型中，就地重新安装或更新 0.1.0 版本时，已安装的构建版本保持不变；若将重新构建的包安装至空工具目录，或先卸载再安装，则会运行更改后的构建版本。即使安装程序报告成功，也需通过输出结果区分不同的构建版本。

## 相关工件

- [工程 CLI 的作用域与需求](../../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)
- [SDK 选择集](../../../01-governance/zh-Hans/repository-checks.md)

## 替代关系

此项决策无前例，亦无后续版本。
