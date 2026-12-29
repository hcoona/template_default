# 一种自动化裁决

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../assessment.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [工程权责](../../../../../repo/docs/02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision)、[CI 证据](../../../../../repo/docs/03-requirements/zh-Hans/ci.md)、[完整计划](planning.md#eng-009)及[作业工具选择集](first-version.md#eng-004)。

## ENG-013

贡献者需要针对整个自动化执行尝试获得裁决。计划无法说明实际发生的情况；测试执行回执无法证明所有必要的流程、用例及验收关联均已存在。可变报告可能导致用例及其结果一同丢失，且未留下不匹配的计数。切勿仅依据收到的回复来确立所需的作用域。

评估 [已完成的观测结果](../../04-contracts/zh-Hans/assessment.md) 与其独立绑定的请求、历史记录、完整发现义务、具体选择集及经核实的适配层证据的一致性；针对每个用例，考量缺失或额外的工作、相互矛盾的观测结果、丢失的引用以及主体变更；报告作用域是否已知、失败之处及未完成的部分；即使执行尝试本身存在缺口，也须保留可归因的失败记录；仅当作用域已知且当前所有通过项完整时，方可判定自动化成功；保持人工评审独立。

结果必须明确标识其裁决所依据的具体输入。采纳旧执行尝试或批准变更并非裁决的职权。参见 [验收](../../06-acceptance/zh-Hans/assessment.md#eng-013)。
