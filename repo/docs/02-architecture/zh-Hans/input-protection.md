# 原始输入保护

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../input-protection.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

一个人撰写了一段新笔记的正文，而另一段内容尚未暂存。智能体将某个组件及其对话导出记录一并移动。智能体可以提交所选段落并重新定位导出记录。审核人员需要查看移动的起止两端、更新后的引用以及新的笔记。

## 在写入数据之前

[智能体指令](../../../../AGENTS.md) 使原始内容变为只读。当主机及时暴露目标时，[预操作钩子](../../04-contracts/zh-Hans/original-inputs.md#agent-action) 可捕获误编辑行为。我们信任智能体会通过其他工具遵守同一规则。即使钩子漏检，后续的差异对比也能揭示被修改的段落；但它无法识别写入者，也无法揭示已被撤销的临时写入。

<a name="submission"></a>

## 提交

保留 [用户的选择](../../04-contracts/zh-Hans/original-inputs.md#submission)。本例中第二段保留在工作文件中。若 [本地检查](../../01-governance/zh-Hans/repository-checks.md#before-a-commit) 能 [临时替换该文件](../../06-acceptance/zh-Hans/verification/README.md#temporary-writes)，则应在选择的副本上运行检查。保持原始内容与选择内容均完整无损。

## 评审

独立评审人员会从每个 PR 的 [完整 Git 差异](../../04-contracts/zh-Hans/original-inputs.md#comparison) 开始进行评审。即使该 PR 将某个组件从项目总表中移除，此流程依然适用。同时，评审人员会在同一轮次中审查 [检查规则的变更](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)。

在导出环节，独立的 AI 评审人员会检查新旧路径、存储内容以及引用信息，直至消息和发言者层级。维护者确认此次移动。对于注释，同一评审人员会检查其来源和归属。若新增内容清晰且无争议，则无需额外确认。若 PR 在评审后发生变更，则适用 [相同规则](../../03-requirements/zh-Hans/original-inputs.md#input-003)。

[模型](../../06-acceptance/zh-Hans/verification/README.md#input-protocol) 会根据既定假设检查哪些提交和评审结果符合这些需求，但它无法确定钩子覆盖范围，也无法强制实施 PR 评审。
