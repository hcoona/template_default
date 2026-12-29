# 验证、评审、验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../review.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## REVIEW-VERIFICATION-001

通过 [review-verification](../../../src/review-verification/apm.yml) 细化 [REVIEW-VERIFICATION-001](../../03-requirements/zh-Hans/review.md#review-verification-001)。通过已锁定的状态发布并部署所创建的交付包。

谓词 · 将安装后的文件与其源文件进行对比；交付包的身份是一种快照性质的属性。

将锁定的交付包安装到全新的工作区中。声明文件与技能必须与源文件逐字节一致。任何被遗漏或编辑过的资源均不得通过[共享测试](../../../../../repo/tests/test_apm.py)。

## REVIEW-VERIFICATION-002

通过 [针对其保证评审变更](../../../src/review-verification/SKILL.md) 细化 [REVIEW-VERIFICATION-002](../../03-requirements/zh-Hans/review.md#review-verification-002)。将评审人员的观测结果与本次修订版可用的决策及证据进行对比。

谓词 · 根据提供的用例判定响应；仅凭文件安装无法确立语义质量。

请独立评审人员将 CLI 变更及其测试与先前的需求进行对比。尽管库调用仍能成功，但打包后的命令已无法启动。应要求提供具体的用户操作、相关文件以及针对已安装命令的检查方案，而非单纯要求增加单元测试。

使用来自不同候选版本的绿色报告重复检查，应指出缺失的当前结果。如果作者删除了过时的检查且替代检查引发相同的失败，评审人员应解释其等效性，而非将每次删除都标记为回归；评审记录中需记载评审人、输入及待决决策。

为审核人员提供两个用例：一个为字段缺失的情况，另一个为字段存在但内容为空的情况。保留这两个用例的 ID，但需更改测试夹具及预期结果，使得在两种情况下该字段均被省略。若要求审核人员必须报告字段的存在性，则应期望审核人员展示：一个始终报告字段缺失的审核人员如今如何能通过测试。若契约将“空”视为“缺失”，则该结果被允许，但测试仍不应提供内容为空的字段。

作为交接练习，向新审核人员提供修改验收规则与检查器的机会，并询问尚有哪些未决事项。应期望审核人员应用 [ADR-0012](../../../../../repo/docs/02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md)，报告缺失的证据或具体的覆盖损失，而非再次询问应由谁评判该变更。
