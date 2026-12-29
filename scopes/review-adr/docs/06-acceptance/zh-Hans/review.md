# ADR 评审验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../review.md) · 简体中文机器译本，请以原文为准。

## REVIEW-ADR-001

通过 [Review an architecture decision](../../../src/review-adr/SKILL.md) 细化 [REVIEW-ADR-001](../../03-requirements/zh-Hans/review.md#review-adr-001)。将评审者的观测结果与本次修订版本所涉及的决策及现有证据进行对比分析。

谓词 · 根据所提供的案例来评估该软件工程的响应能力；仅通过文件安装过程是无法判断其语义质量的。

安装过程会验证智能体能否读取这些文件。在检查已安装技能的功能表现时，可以参考这些案例。

1. 请对[ADR-0009](../../../../../repo/docs/02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)进行评审。仅更改 NuGet 分发名称这一操作本身不应导致任何身份识别问题。请查阅[组件及发布规则](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#releases-and-publishing)。
2. 在草稿副本中声称维护者在[第二轮](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-2)中要求使用 Pkl 管理目录清单。评审应区分有关元数据存放位置的提问、智能体提出的方案和[维护者的采纳决定](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#intent-and-constraints)。

## REVIEW-ADR-002

通过 [review-adr](../../../src/review-adr/apm.yml) 细化 [REVIEW-ADR-002](../../03-requirements/zh-Hans/review.md#review-adr-002)。通过“frozen lock”机制来解决相关问题，并部署所编写的软件包。

谓词 · 将已安装的文件与它们的源文件进行对比；“包标识”其实是一种快照属性。

在第二个工作区中，将[该技能](../../../src/review-adr/SKILL.md)与传统的 APM 包一起进行部署。确认这两种部署方式所使用的源代码完全一致，包括其中的嵌套模板。在仅修改了某个测试用例之后，在一个新的使用方环境中回放该部署过程。此时，部署结果不应发生任何变化；如果修改了该技能的相关配置，那么部署过程应该会失败，并保持之前的部署状态不变。

有关本地安装测试及单独的人工评审流程，请参阅[该测试套件](tests/README.md)。
