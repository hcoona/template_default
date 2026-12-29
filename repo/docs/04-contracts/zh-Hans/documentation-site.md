# 构建文档网站

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../documentation-site.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

<a name="request-and-scope"></a>

## 请求与作用域

**智能体对维护者请求的摘要，2026-12-28。** 将翻译为简体中文后的整个文档集构建为静态站点；Hugo、中文作为默认语言、全文搜索及本地预览均为实现选项。本请求未授权发布。

维护者随后报告称，在生成的页面中，Mermaid 图表显示为代码形式。

<a name="local-use"></a>

## 本地使用

从已配置好 mise 的受信任检出目录中，运行以下命令。

```sh
mise install --locked hugo
mise run docs
mise run docs server --renderToMemory --disableFastRender --bind 127.0.0.1 --port 1313
```

打开[本地预览版](http://127.0.0.1:1313/)或生成的 `.site/index.html` 文件。预览命令会构建一份独立的副本。若需生成可移植的快照，可将构建结果保存到空目录中，这样 HTML 文件、样式表、脚本文件以及搜索数据就能保持完整。构建过程中还会包含原始的备注和交流记录。在分享快照之前，请先仔细审核其内容。该站点包含机读词表、消歧规则和提示词的离线副本。指向代码及其他仓库资产的链接将在配置的分支上打开 GitHub。

首次构建（Hugo 缓存为空）时，会从 jsDelivr 下载已固定的 Mermaid 浏览器交付包，并将其 SHA-256 校验和与 npm 发布版本进行比对。生成的站点包含渲染器。启用 JavaScript 后，可直接从文件中离线阅读图表。点击图表可放大或恢复其尺寸。展开**Mermaid 源码**即可复制。

<a name="rendering"></a>

## 渲染

对于 [SITE-001](../../03-requirements/zh-Hans/documentation-site.md#site-001)，Hugo 将文档作为只读构建输入加载。其内容适配层将每个源路径映射为页面，并通过原始链接关联翻译内容。链接钩子解析相对于**源文档**的路径；翻译后的标题可通过显式锚点保留原文片段。浏览器搜索读取生成的本地索引表。读取时不需要任何翻译服务或应用后端支持。[代码块钩子](../../07-operations/site/layouts/_markup/render-codeblock-mermaid.html)标记需要 [本地渲染器](../../07-operations/site/static/diagrams.js)处理的页面。更新 Mermaid 时，修改 [交付包模板](../../07-operations/site/layouts/_partials/mermaid.html)中的版本和摘要，并从同一发布版本刷新其许可证。参见 [验收用例](../../06-acceptance/zh-Hans/documentation-site.md#site-001)。
