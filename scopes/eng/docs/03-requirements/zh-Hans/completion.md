# 完成反馈

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../completion.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [智能体反馈](../../../../../repo/docs/03-requirements/zh-Hans/engineering-platform.md#platform-011)、[当前 CI 证据](../../../../../repo/docs/03-requirements/zh-Hans/ci.md#ci-002) 和 [独立评审](../../../../../repo/docs/02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md#decision)。

## ENG-015

智能体或开发人员需要区分当前作业、尚待完成的检查项目、特定自动化执行尝试产生的观测结果以及仍需进行的评审工作；针对较早基线版本而言，仅凭新 HEAD 的空差异无法回应这些需求；[计划](planning.md#eng-009)无法观测执行过程，[作业评审结果](assessment.md#eng-013)也无法反映后续修改。

将检出目录与固定基线进行对比，涵盖提交记录、索引表、工作区编辑及可见新增内容。保留完整计划、潜在影响、未知项及需手动完成的工作。仅将报告结果关联至当前源所对应的独立选定尝试及确切发布版本。区分检查失败与缺失项。不得将过时、不完整或冲突的数据、工作流退出状态或另一次尝试提升为当前通过状态。禁止二次评估。

单独识别匹配的评审参考，并将其与作业证据区分；参考项无法证明独立性、充分性、人工确认或批准。缺失证据仅表示未观测到，未必表示未执行。即使无主机支持该事件，仍应支持[手动查询](../../04-contracts/zh-Hans/completion.md)。参见[对比](../../06-acceptance/zh-Hans/completion.md#eng-015)。
