# 静态网站验收

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../documentation-site.md) · 简体中文译本，请以原文为准。

## SITE-001

通过 [AddPage](../../07-operations/site/content/_content.gotmpl) 细化 [SITE-001](../../03-requirements/zh-Hans/documentation-site.md#site-001)。为每份挂载的文档生成一个阅读页面，解析[链接](../../07-operations/site/layouts/_markup/render-link.html)，为渲染后的文字建立索引。

谓词 · 在固定的检出目录中，将源文件全集与页面标识、本地链接目标和搜索记录进行比对。对应关系由文件和路径决定，与遍历顺序无关。

构建到空目录。从译文的验收链接跳转至正确章节，然后切回原文。在临时输出副本中删除目标 ID。即使页面总数相同，链接检查也应失败。在浏览器中分别搜索 ID 和中文正文，打开结果，切换语言，并试用窄屏布局。

统计导出的对话和译文中的 Mermaid 代码块。每个代码块都应有对应图表、可查看的源码和本地渲染器。离线打开生成的页面，确认每张流程图和时序图都能看到节点或参与者，以及连接它们的箭头。只显示高亮源码的页面不能通过检查。
