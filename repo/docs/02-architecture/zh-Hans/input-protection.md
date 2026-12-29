# 原始输入保护

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../input-protection.md) · 简体中文机器译本，请以原文为准。

人类会先编写新笔记的第一段内容，而将第二段内容暂时搁置不用。智能体则会将某个组件及其对应的对话记录一起移动。该智能体可以提交被选中的段落内容，并重新调整对话记录的位置。评审者需要查看这次操作完成后所有内容的变化情况，包括更新后的引用信息以及新的笔记内容。

## 在写入之前

[智能体指令](../../../../AGENTS.md)将原始内容设置为只读状态。如果宿主能够及时暴露其目标，[预操作钩子](../../04-contracts/zh-Hans/original-inputs.md#agent-action)就可以捕获到那些错误的编辑操作。我们相信智能体会通过其他工具同样遵守这一规则。即便钩子未能检测到这些变化，后续的差异对比也能揭示出被修改的内容；不过，它无法识别出具体是谁进行了修改，也无法发现那些已被撤销的临时性写入操作。

<a name="submission"></a>

## 提交文件

保留[人类的选择结果](../../04-contracts/zh-Hans/original-inputs.md#submission)。在这个例子中，第二段内容仍应保留在工作文件中。如果[本地检查工具](../../01-governance/zh-Hans/repository-checks.md#before-a-commit)能够[暂时替换该文件](../../06-acceptance/zh-Hans/verification/README.md#temporary-writes)，那么请在选中的内容的副本上运行这些检查工具。务必同时保留原始文件和被选中的内容。

## PR 评审

独立评审人员会从每个 Pull Request 对应的[完整 Git 差异对比结果](../../04-contracts/zh-Hans/original-inputs.md#comparison)开始进行评审。即使该 Pull Request 将某个组件从目录清单中删除，这一流程也同样适用。同时，他们还会在同一个评审环节中审查那些[针对相关检测规则的修改内容](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)。

在出口操作中，独立的 AI 评审人员会检查新旧路径、存储的内容以及引用信息，甚至会详细核对每条消息及其对应的发言者。维护者需要确认这些更改是否合法有效。而对于注释内容，同样的评审人员也会审核其来源和出处。那些表述清晰、不存在任何争议的添加内容无需额外确认。如果 PR 在经过评审后发生了变化，仍应遵循[相同的规则](../../03-requirements/zh-Hans/original-inputs.md#input-003)进行处理。

[该模型](../../06-acceptance/zh-Hans/verification/README.md#input-protocol)会在指定的假设条件下，检查哪些提交内容以及评审结果符合这些需求。但它无法确定代码的钩子覆盖范围，也无法强制要求对 Pull Request 进行评审。
