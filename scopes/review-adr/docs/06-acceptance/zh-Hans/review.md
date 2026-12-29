# ADR 评审验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../review.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## REVIEW-ADR-001

通过 [评审架构决策](../../../src/review-adr/SKILL.md) 细化 [REVIEW-ADR-001](../../03-requirements/zh-Hans/review.md#review-adr-001)。将审核人员的观测结果与本次修订的决策及证据进行比对。

谓词 · 根据提供的用例评估该响应；仅凭文件安装无法确立语义质量。

安装验证了智能体可读的文件。审查已安装技能的行为时，请使用这些用例。

1. 请评审 [ADR-0009](../../../../../repo/docs/02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)。仅更改 NuGet 分发名称不应引发身份识别问题。请检查 [组件与发布规则](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#releases-and-publishing)。
2. 在草稿副本中，主张维护者要求 [第二轮](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-2) 的目录使用 Pkl。评审应区分元数据放置问题、智能体的提议以及 [维护者的验收](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#intent-and-constraints)。

## REVIEW-ADR-002

通过 [review-adr](../../../src/review-adr/apm.yml) 细化 [REVIEW-ADR-002](../../03-requirements/zh-Hans/review.md#review-adr-002)。通过冻结的锁定状态解析并部署所撰写的交付包。

谓词 · 对比已安装文件与其源文件；交付包身份是一种快照性质。

将 [已撰写的技能](../../../src/review-adr/SKILL.md) 安装到第二个工作区，与经典 APM 包并存。验证两次部署均与其源文件一致，包括嵌套模板。仅在测试中修改后，在新鲜消费者端重放冻结的锁定状态。部署不得变更；若修改技能本身，则应导致冻结安装失败并保留先前部署。

有关本地安装测试及独立手动评审，请参阅 [测试套件](tests/README.md)。
