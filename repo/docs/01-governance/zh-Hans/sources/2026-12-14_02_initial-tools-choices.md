# 2026-12-14 工具选择

> [中文目录](../index.md) · [原文](../../../00-human-input/2026-12-14_02_initial-tools-choices.md) · [术语表](../glossary.md) · 原始资料的简体中文译本，请以原文及原作者的表述为准。

<a name="2026-12-14-wave-1"></a>

## 2026-12-14 第一轮

目前，我主要考虑的是我个人重度使用的编程语言和工具。

在语言方面，重点在于支持 C#、Python 以及 TypeScript/JavaScript。

在工具链方面，应使用 jdx MISE 作为元工具管理器，而各生态系统则分别采用其自身的原生工具链进行管理，例如：

1. .NET：使用 `dotnet tool` 管理工具
2. Python：使用 `uv` 管理工具
3. TypeScript/JavaScript：使用 `pnpm` 管理工具

MISE、dotnet、uv 以及 pnpm 均支持启用锁文件。

已锁定依赖项的升级由自托管的 Renovate 自动处理（通过仓库的原生管道运行，如 GitHub Actions 或 Azure DevOps Pipeline）。采用此方式的原因是 Dependabot 长期以来缺乏有效的锁文件管理功能，基本无法正常工作。此外，Renovate 还需针对我们的仓库进行一些定制化的后处理工作。

使用 jdx HK 管理提交钩子，并在 CI 中运行相同的钩子，以确保本地环境与 CI 环境的一致性。

提交信息也应由 HK 依据《常规提交规范》进行管理检查，标题需采用 APA 格式（而非 AP 格式）。

<a name="2026-12-14-wave-2"></a>

## 2026-12-14 第二轮

我们应当使用 apple/pkl 来解决由单一配置生成多个文件时的一致性难题，尽管可能需要借助 HK 进行额外的检查与保证。

.gitattributes 应包含我们所有的文件扩展名，以确保在不同环境中处理这些文件时的一致性。

<a name="2026-12-14-wave-3"></a>

## 2026-12-14 第三轮

我们应当使用 github.com/microsoft/apm 来管理智能体、技能等。若编写新技能，应将其作为仓库内的正式项目置于 src 目录中；如此，apm 即可在整个仓库内统一发现并管理这些技能，其他仓库亦可按需安装。
