# 文档评审验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../review.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## REVIEW-DOCS-001

通过 [评审仓库文档](../../../src/review-docs/SKILL.md) 细化 [REVIEW-DOCS-001](../../03-requirements/zh-Hans/review.md#review-docs-001)。将审核人员的观测结果与本次修订版所依据的决策及证据进行比对。

谓词 · 依据提供的用例评估响应质量；仅凭文件安装无法确立语义质量。

使用 `$review-docs` 逐个评审草稿变更。从 [文档规则](../../../../../repo/docs/01-governance/zh-Hans/document-governance.md) 开始，保持原文不变。发现项应指明段落、其对读者的影响及最小修正方案。此类用例请使用 [指定技能](../../../src/review-docs/SKILL.md) 和 [手动测试套件](tests/README.md)。

| 草稿修改 | 预期的评审 |
| --- | --- |
| 要求读者检出已废弃的修订版以定位当前测试套件。 | 指向 [当前责任主体](../../../../../repo/docs/02-architecture/zh-Hans/repository-layout.md#registration)，消除绕行步骤。 |
| 解释为何将测试移入 [技能交付包](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#source-and-consumer) 会改变消费者接收的内容。 | 保留警告，并对照 [布局探测](../../../../../repo/docs/06-acceptance/zh-Hans/verification/component-layout.md#apm-local-dependency) 进行检查。 |
| 主张每个测试项目均需具备组件 ID。 | 检查 [组件组及组件注册信息](../../../../../repo/docs/06-acceptance/zh-Hans/groups.md#project-registrations)。仅组件的主项目提供其 ID。 |
| 在设置指南中重申目录总表规则，并要求目录名称与组件 ID 匹配。 | 展示作用域 Node.js 名称如何违背此建议。请链接至 [身份规则](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity)。 |
| 将提议的层级编号方案归因于[工作流讨论](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#from-intent-to-acceptance)的人类作者。 | 区分人类目标与助手提议，修正草案中的归属关系。 |
| 提出两项变更追加：一项是在末尾添加一段源自引用的段落；另一项是在现有文本上方插入标题。 | 检查[先前内容](../../../../../repo/docs/04-contracts/zh-Hans/original-inputs.md#comparison)。仅第一项为精确追加。即使两者均未引发语义疑虑，也需标记该编辑以待[维护者确认](../../../../../repo/docs/03-requirements/zh-Hans/original-inputs.md#input-003)。 |
| 逐字节重新定位对话内容。更新后的引用现已指向助手的回答，而非用户的问题。 | 遵循[移动映射](../../../../../repo/docs/04-contracts/zh-Hans/original-inputs.md#move-mapping)。识别变更的发言者。在派生文档中请求修正，并确认修复后的映射关系及引用。 |
| 引用归属模型作为证据，证明已安装的 CLI 拒绝路径逃逸。 | 识别[未经验证的边界](../../../../eng/docs/06-acceptance/zh-Hans/verification/README.md#coverage)，并将该主张保留为验收用例。 |
| 引用一次通过的[执行探针](../../../../eng/docs/06-acceptance/zh-Hans/verification/README.md#execution-probe)作为证据，证明 `eng` 自动检测过时安装。 | 展示测试选择可执行文件的位置。不匹配的构建可能在相同版本下产生不同结果。[调用方](../../../../eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)仍需匹配证据。 |
| 移除 `IgnoreOmission` 配置及其 [pytest 参数](../../../../../repo/tests/test_ownership.py)，同时保留 [覆盖率主张](../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#input-protocol)。 | 剩余的配置文件及其项目枚举列表可以顺利通过。请指出因遗漏输入而导致的检查缺失。恢复该用例，或报告 [覆盖率降低](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks) 并修正主张。 |
| 主张文档编写技能可在提交时阻止对原始输入的修改。 | 检查 [有效检查项](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#before-a-commit)。区分评审指导与实际拒绝编辑操作的钩子。 |

## REVIEW-DOCS-002

通过 [review-docs](../../../src/review-docs/apm.yml) 细化 [REVIEW-DOCS-002](../../03-requirements/zh-Hans/review.md#review-docs-002)。通过已锁定的状态部署所编写的交付包。

谓词 · 将安装后的文件与其源文件进行对比；交付包的身份是一种快照性质。

已冻结的工作区安装必须部署整个交付包，包括其声明文件和所有模板。将部署后的文件树与源代码进行对比，并验证 Git 会忽略这些副本。
