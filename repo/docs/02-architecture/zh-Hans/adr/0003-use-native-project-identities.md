# ADR-0003 — 使用原生项目标识符

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0003-use-native-project-identities.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已被取代

[ADR-0007](0007-register-governed-projects-in-pkl.md) 于 2026-12-15 保留了原生唯一标识，并移除了路径需求。

该身份已在 [2026-12-15 身份评审](#human-inputs) 中获得仓库维护者的认可。本记录涵盖身份的来源及其唯一性。

## 适用范围

仓库中各独立治理的源项目。一个项目可包含多个构建目标、测试运行器和分发制品。

## 资料来源

<a name="human-inputs"></a>

### 人工输入

智能体关于 2026-12-15 身份评审的聊天总结。维护者同意在仓库范围内保持项目 ID 的唯一性，但前提是各生态体系需自行定义并管理其项目 ID。他们以 C#、Python 和 Node.js 为例，区分了项目与发布。

### 先前的决策与约束

[工具选择，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) 要求使用原生工具链；[ADR-0001](0001-locate-tests-by-project-id.md) 规定每个项目的测试必须明确指定责任主体。

### 智能体的提议与研究

智能体建议使用目录名称作为标识符，或在仓库元数据中声明单独的标识符。[原生身份映射文档](../../../01-governance/zh-Hans/component-classification.md#component-identity)记录了初始生态系统所采用的约定，并链接至原生规范。

## 背景

项目可能变更受众、在不同源码类别间迁移，或发布多个包。其需求与测试仍需稳定的责任主体。

## 决策驱动因素

每个受管项目须保持单一权威名称。跨类别与生态系统的引用解析应保持一致，涵盖未发布任何制品的项目。

## 考虑过的方案

| 身份来源 | 好处 | 成本 |
| --- | --- | --- |
| 源路径 | 在检出目录中可直接看到 | 重新分类将改变路径，导致目录名称与原生项目偏离。 |
| 独立的仓库标识符 | 能够承受原生重命名 | 每个项目都必须维护额外的映射关系。 |
| 已发布工件的名称 | 为包消费者所熟知 | 一个项目可以没有分发名称，也可以拥有多个分发名称。 |
| 原生源项目 | 重用所属工具链所识别的名称 | 需要针对特定生态系统进行解析，并在整个仓库范围内执行冲突检查。 |

## 决策

从原生源项目派生项目 ID。要求解析后的 ID 在整个仓库中唯一，并在路径和引用中使用该 ID。

## 后果

将项目在不同类别间迁移时，其 ID 保持不变；更改独立的分发名称同样不影响该 ID。然而，当某项声明同时服务于这两种用途时，重命名项目可能需要迁移项目引用和路径。

## 确认

比较源声明、项目目录和测试责任主体。名为 `Clock_Parser` 和 `clock.parser` 的两个 Python 项目必须被报告为冲突；对于 `Clock.Core.csproj`，仅更改其 NuGet 包 ID 也必须保持 `Clock.Core` 项目 ID 不变。

## 相关工件

- [项目身份规则](../../../01-governance/zh-Hans/component-classification.md#component-identity)
- [发布与出版](../../../01-governance/zh-Hans/component-classification.md#releases-and-publishing)
- [项目放置](../repository-layout.md#registration)

## 替代关系

[ADR-0007](0007-register-governed-projects-in-pkl.md) 显式选择了原生条目。其项目 ID 可能与目录名称不同。
