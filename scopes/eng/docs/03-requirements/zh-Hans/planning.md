# 规划一次变更

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../planning.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [规划与执行](../../../../../repo/docs/02-architecture/zh-Hans/engineering-platform.md#cutover)、[修订版对比](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#comparing-revisions)以及[全面覆盖](../../../../../repo/docs/03-requirements/zh-Hans/ci.md#ci-001)。

## ENG-009

审查变更的智能体需要查看移动的两个位置、其作用域和承诺的审查范围以及原因。仅凭文件查找无法揭示使用共享代码的组件组成员、与其他参与者的交互或已删除的路径。请使用稳定检出目录的归属关系和 [追溯](trace.md#eng-008) 进行追溯。区分变更的文件、显式链接、潜在消费者和继承的规则。其中任何一项均不意味着特定的构建实际使用了该文件。

请同时包含未被忽略的工作区新增内容以及所请求提交中的跟踪变更。必须执行路径的完整比对，严禁隐式运行旧代码。仅当拥有两份经核实的完整项目枚举列表时，方可对注册信息中的变更提出主张；组件须通过标识符进行比较。任何缺失的历史归属关系均须显式呈现，不得推断所有内容均已新增。

规划整个自动化基线流程，即使无变更也须保留手动义务。区分原生发现请求与已知选择或执行结果。切勿从解释中推断出更窄的计划。若所需输入失败，则暂缓作答。参见[契约](../../04-contracts/zh-Hans/planning.md)与[验收](../../06-acceptance/zh-Hans/planning.md#eng-009)。
