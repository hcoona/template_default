# 构建文档网站

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../documentation-site.md) · 简体中文译本，请以原文为准。

<a name="request-and-scope"></a>

## 请求与范围

**智能体对维护者 2026 年 12 月 28 日请求的摘要。** 在文档翻译成简体中文后，生成静态网站。使用 Hugo、默认显示中文、提供全文搜索和本地预览是实现选择。此次请求未授权对外发布。

维护者随后反馈，生成的页面只显示了 Mermaid 源码，没有显示图表。

<a name="local-use"></a>

## 本地使用

在已配置 mise 且可信的仓库根目录运行以下命令。

```sh
mise install --locked hugo
mise run docs
mise run docs server --renderToMemory --disableFastRender --bind 127.0.0.1 --port 1313
```

打开[本地预览](http://127.0.0.1:1313/)或生成的 `.site/index.html`。预览命令会自行构建。制作可移植的快照时，选择空目录作为输出位置，将 HTML、样式、脚本和搜索数据一起保留。网站包含原始笔记和对话内容，分享前请先检查。代码和仓库资产链接会打开 GitHub 上配置的分支。

如果 Hugo 缓存为空，首次构建时会从 jsDelivr 下载指定版本的 Mermaid 浏览器脚本，并根据 npm 发布包的 SHA-256 校验文件。构建产物包含渲染器，启用 JavaScript 后可直接离线打开文件查看图表。点击图表可以放大或还原，展开“查看 Mermaid 源码”即可复制源码。

<a name="rendering"></a>

## 渲染

针对 [SITE-001](../../03-requirements/zh-Hans/documentation-site.md#site-001)，Hugo 将文档挂载为只读构建输入。内容适配器把每个源路径映射到一个页面，根据原文链接匹配译本。链接钩子以**源文档**为基准解析相对路径。中文标题可用显式锚点保留原文的章节引用。浏览器从本地索引中搜索。阅读时不需要翻译服务或应用后端。参见[验收用例](../../06-acceptance/zh-Hans/documentation-site.md#site-001)。

[代码块钩子](../../07-operations/site/layouts/_markup/render-codeblock-mermaid.html)标记需要加载[本地渲染器](../../07-operations/site/static/diagrams.js)的页面。更新 Mermaid 时，请在[脚本模板](../../07-operations/site/layouts/_partials/mermaid.html)中修改版本和校验值，并同步更新该版本的许可证。
