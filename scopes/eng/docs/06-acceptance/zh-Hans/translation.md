<a name="translation-checks"></a>

# 翻译检查

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../translation.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-018

通过 [RunAsync](../../../src/Translation.cs) 细化 [ENG-018](../../03-requirements/zh-Hans/translation.md#eng-018)：在接收渲染后的页面之前，将声明的输入和草稿与所选文档进行匹配。判定条件：对于固定的检出文件内容、术语规则和本地回复，每个源文件对应一个目标文件，每个源单元对应一个结果。重新解析输出内容，并将其 Markdown 结构、代码、标识符及链接目的地与本地化后的源进行比对；独立模型响应的顺序不得改变其源位置。

在包含相对链接、表格、需求 ID 和 Mermaid 代码块的检出分支上运行 [命令行测试](../../../tests/test_translation.py)，将生成的文件与预期译文进行比对。保留草稿，仅修改术语表。此时相同的审查应判定为失败。恢复术语表，并让校对模型遗漏一段受保护的文本；即使服务器报告正常完成，也需拒绝该结果。检查两种情况下的源文本和目标文本字节。

对于实际使用的模型，请遵循 [本地工作流](../../04-contracts/zh-Hans/translation.md#local-use) 进行操作。将建议的表述与原文及其前后章节进行对比。在选定某个候选版本后，需在 [网站](../../../../../repo/docs/06-acceptance/zh-Hans/documentation-site.md#site-001) 上检查参考资料和图表渲染效果。测试夹具用于检测协议行为，而非语言质量。
