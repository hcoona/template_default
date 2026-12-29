# 架构

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../README.md) · 简体中文机器译本，请以原文为准。

## 当前设计方案

- [作用域模型](engineering-scopes.md)将包含关系、成员身份、参与程度以及项目的归属关系区分开来。
- [工程决策权](engineering-platform.md)为仓库、CLI、宿主工具以及原生工具划分了各自的职责范围。具体内容请参阅[过渡审计报告](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md)。

- [仓库架构](repository-layout.md)涵盖了注册、组件身份识别、嵌套组件以及由责任主体负责执行的测试等内容。
- [文档结构](documentation-layout.md) 将各类文档、可执行模型、验证输入数据以及模板明确对应到其所属的作用域中。
- [APM 智能体包](apm-packages.md)介绍了如何安装及更新这些共享技能与智能体钩子。
- [原始输入保护](input-protection.md)将本地提交检查与候选修订版本的评审过程分开进行。

## 提案

- [CI 验证](ci.md)介绍了如何结合现有的检查方法，以及在何种情况下某项检查结果仍然适用于所选候选版本。

## 决策理由

可以使用[ADR 索引](adr/README.md#index)来了解每种选择背后的现状、理由以及所涉及的权衡因素。
