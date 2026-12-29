# 静态文档

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../documentation-site.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [维护者于 2026-12-28 提出了关于静态阅读网站的请求](../../04-contracts/zh-Hans/documentation-site.md#request-and-scope)。以下的导航设计与验证细节均为由此需求衍生而出的设计决策。

## SITE-001

任何打开 [生成的网站](../../04-contracts/zh-Hans/documentation-site.md#local-use) 的读者，都必须能够找到仓库及组件文档，并依据其中的内部链接进行导航。同时，必须保留对每个翻译版本源文件的访问权限。内容应包含根目录概览、测试指南、验证说明及导出的对话记录；搜索功能必须支持在构建后的文件中运行。对于使用 Mermaid 绘制的图表，无论以何种语言呈现，均须支持离线渲染，并保留其源代码。生成页面时，严禁修改原始文档。
