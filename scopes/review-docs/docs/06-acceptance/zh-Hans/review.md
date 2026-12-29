# 文档评审验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../review.md) · 简体中文机器译本，请以原文为准。

## REVIEW-DOCS-001

通过 [Review repository documentation](../../../src/review-docs/SKILL.md) 细化 [REVIEW-DOCS-001](../../03-requirements/zh-Hans/review.md#review-docs-001)。将评审者的观测结果与本次修订版本所涉及的决策及现有证据进行对比分析。

谓词 · 根据所提供的案例来评估该软件工程的响应能力；仅通过文件安装过程是无法判断其语义质量的。

可以使用 `$review-docs` 功能逐一评审各个修改草案。请从 [文档编写规则](../../../../../repo/docs/01-governance/zh-Hans/document-governance.md) 开始进行评审，并确保原始材料保持不变。在评审过程中，应明确指出需要修改的具体内容、这些修改对读者的影响以及最必要的修正措施。对于这类情况，建议使用 [指定的技能](../../../src/review-docs/SKILL.md) 和 [人工测试套件](tests/README.md) 来协助完成评审工作。

| 草稿修改 | 预期评审 |
| --- | --- |
| 要求读者查阅某个已过时的修订版本，才能找到当前的测试套件。 | 请指向[当前责任主体](../../../../../repo/docs/02-architecture/zh-Hans/repository-layout.md#registration)，取消这一绕行安排。 |
| 解释为什么将测试代码放入[技能包](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#source-and-consumer)中会改变使用方所获得的内容。 | 请保留这条警告，并将其与[布局检测工具](../../../../../repo/docs/06-acceptance/zh-Hans/verification/component-layout.md#apm-local-dependency)进行对比检查。 |
| 声称每个测试项目都需要一个组件 ID。 | 请查看[组件组及组件的注册信息](../../../../../repo/docs/06-acceptance/zh-Hans/groups.md#project-registrations)。只有组件的主项目才会为其分配唯一的标识符。 |
| 在设置指南中重复目录清单规则，并要求目录名称与组件 ID 保持一致。 | 说明一个具有作用域限制的 Node.js 名称是如何违反这一建议的。此时应引用[身份规则](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#component-identity)而非其他内容。 |
| 将所建议的层次编号方案归功于[工作流程讨论](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#from-intent-to-acceptance)的发起者。 | 区分人类的目标与助手的提案内容，修正草案中的归属信息。 |
| 有两种修改方式可供选择。一种是在文档末尾添加一段引用内容；另一种则是在现有文本上方插入一个标题。 | 请检查[先前的内容](../../../../../repo/docs/04-contracts/zh-Hans/original-inputs.md#comparison)选项。其中只有第一个选项表示真正的追加操作。即使[维护者的确认](../../../../../repo/docs/03-requirements/zh-Hans/original-inputs.md#input-003)选项在含义上不存在任何问题，也请将其标记为需要修改的内容。 |
| 逐字节地重新定位对话内容。更新后的引用现在指向助手的回答，而不是用户的问题。 | 请按照[移动映射方案](../../../../../repo/docs/04-contracts/zh-Hans/original-inputs.md#move-mapping)进行操作。找出发生变化的发言者信息，然后在衍生文档中要求对其进行修改，并确认修改后的映射关系及相关参考资料是否已得到更新。 |
| 引用这种归属关系作为证据，即可证明所安装的 CLI 确实不会允许路径逃逸现象的发生。 | 识别出[未经过验证的边界条件](../../../../eng/docs/06-acceptance/zh-Hans/verification/README.md#coverage)，并将该问题记录为验收案例。 |
| 可以引用那个短暂的[执行探针](../../../../eng/docs/06-acceptance/zh-Hans/verification/README.md#execution-probe)作为证据，证明 `eng` 确实能够自动检测到过时的安装版本。 | 请说明测试是在何处选择可执行文件的。如果构建结果不一致，即使版本相同，测试结果也可能不同。因此，[调用方](../../../../eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)仍然需要证据来证明这些构建结果是匹配的。 |
| 删除 `IgnoreOmission` 配置及其对应的 [pytest 参数](../../../../../repo/tests/test_ownership.py)，同时保留 [覆盖范围声明](../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#input-protocol)。 | 其余配置项及其清单情况均符合要求。对于那些因遗漏而未被检测到的配置项，需指出其具体位置。如果情况仍未得到解决，应报告[覆盖范围减少的问题](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)，并及时进行修正。 |
| 有人声称，这种文档编写技能会在提交时阻止对原始输入进行任何修改。 | 检查[激活的检查项](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#before-a-commit)。区分评审指导与那些会真正拒绝编辑操作的钩子。 |

## REVIEW-DOCS-002

通过 [review-docs](../../../src/review-docs/apm.yml) 细化 [REVIEW-DOCS-002](../../03-requirements/zh-Hans/review.md#review-docs-002)。通过“frozen lock”机制来解决相关问题，并部署所编写的软件包。

谓词 · 将已安装的文件与它们的源文件进行对比；“包标识”其实是一种快照属性。

已冻结的工作区安装必须部署整个编写的包文件，其中包括其清单以及任何模板文件。将部署后的文件结构与源代码进行对比，确认 Git 会忽略这些被复制的文件。
