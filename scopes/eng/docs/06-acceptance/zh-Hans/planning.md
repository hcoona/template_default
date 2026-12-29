# 规划验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../planning.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-009

通过 [Analyze](../../../src/Impact.cs) 细化 [ENG-009](../../03-requirements/zh-Hans/planning.md#eng-009)。在每个被观察的对象上明确扩展作用域关系，确保验证过程与影响集无关。

TLA+: [Plan](../../../specs/ChangeImpact.tla) → [ExactPlan](../../../verification/ImpactOracle.cfg)

- 将实际 CLI 与 [判定器](../../../verification/ImpactOracle.tla) 进行对比。对比内容应涵盖嵌套成员、联合契约、无关组件、共享源码、额外的实现引用以及重复的本地 ID。需分析差异原因，记录相关决策及最终选定的方案。
- 对比已删除路径、未跟踪路径、移动操作、空差异及配置文件。需关注相对调用方及异常文件名。若出现 Git 警告、索引冲突、无效前置版本、无关文档无效或检出目录处于脏状态，则无法发布部分结果。
- 练习 [注册变更](../../../../../repo/docs/06-acceptance/zh-Hans/groups.md#comparing-revisions)：在有无明确先决条件的情况下分别进行操作；当未删除任何组件时，观众或辅助编辑的修改结果可见；仅可更改项目总表目录之外的已导入 Pkl 观众设置。在无先决条件的情况下，需检查所有作用域（包括已被删除模块所在的作用域）；候选接收方必须拒绝因目录信息丢失而导致的变更。ID 的变更不等同于组件的移动。创建空测试目录仅改变组件的可用性，而不影响其注册状态。在项目枚举列表中包含补充字符。而已从 Git 中隐藏的项目无法提供干净的规划快照。
- 将已安装的命令与直接构建的结果进行比较，确认工作变更不会改变干净基底的解释。另外需单独检查 [尝试消费者](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-004)：选择测试套件并不能确立其完成。
