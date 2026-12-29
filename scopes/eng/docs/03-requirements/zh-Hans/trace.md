# 追踪变更

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../trace.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [工程权责](../../../../../repo/docs/02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision)、[开发义务](../../../../../repo/docs/03-requirements/zh-Hans/development.md#dev-001) 和 [决策查询](../../../../../repo/docs/01-governance/zh-Hans/document-governance.md#before-asking-for-a-decision)。这些命令和字段属于实现层面的选择。

## ENG-008

从某个可信且稳定的检出点出发，开发人员可沿作用域追踪某项需求的验收映射，识别其实现，见证责任主体，并依据实时有效的规则及合格的测试框架链接查找已采纳的决策。名称限定于特定作用域：测试可属于声明其的作用域或包含其的作用域；实现可位于其他位置。自动化测试框架需在链接的作用域中存在自动化路径。评审绝不断言执行结果；非活动记录无法提供当前规则。

从某条路径出发的贡献者，亦可获取该路径所在作用域内的局部上下文、外围指南及活跃决策，包括直接义务及对文件的任何显式引用（含来自其他作用域的引用）。切勿通过参与关系继承信息，亦勿将直接所属的组件组与最近父组件组混淆。切勿从这些链接推断语义关联或受影响的测试用例。

所有 [追溯操作](../../04-contracts/zh-Hans/trace.md) 在发布前均需完成相同的工作区与文档验证；若验证失败，即使与当前关注点无关，也须中止追溯；保留独立的 [上下文](first-version.md#eng-001) 命令，并检查 [成对用例](../../06-acceptance/zh-Hans/trace.md#eng-008)。
