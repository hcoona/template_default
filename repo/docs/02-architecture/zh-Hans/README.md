# 架构设计

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../README.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 当前设计方案

- [作用域模型](engineering-scopes.md)将封闭性、成员关系、参与程度以及项目归属关系区分开来。
- [工程权责](engineering-platform.md)明确了仓库、CLI、宿主工具及原生工具各自应承担的职责。具体内容请参阅[过渡审计报告](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md)。

- [仓库架构](repository-layout.md)涵盖了注册、组件身份识别、嵌套组件以及责任主体本地测试等内容。
- [文档结构](documentation-layout.md) 将各类文档、可执行模型、验证输入文件及模板与其所属的作用域相对应地进行关联。
- [APM 包](apm-packages.md)介绍了如何安装及更新这些共享技能与智能体钩子。
- [原始输入保护](input-protection.md)将本地提交检查与候选修订版的评审过程分开进行。

## 提议

- [CI 验证](ci.md)阐述了如何结合现有的检查方法，以及在不同情况下哪些验证结果仍然适用于所选候选方案。

## 决策依据

请使用[ADR 索引表](adr/README.md#index)来了解各项选择的现状、决策依据及其中所涉及的权衡因素。
