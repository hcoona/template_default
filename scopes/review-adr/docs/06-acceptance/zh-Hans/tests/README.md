# 评审 ADR 测试结果

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · [术语表](../../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

在仓库根目录运行 `mise exec -- uv run --locked pytest scopes/review-adr/tests` 命令。[第二个消费者测试](../../../../tests/test_install.py) 会在临时 Git 仓库中，使用 [锁定的 APM CLI](../../../../../../mise.lock) 执行 [REVIEW-ADR-002](../review.md#review-adr-002)。

## 评审行为

使用已安装的 `$review-adr` 工具检查 [REVIEW-ADR-001](../review.md#review-adr-001) 中的两份草案。将修订版、发现项及来源分别记录，且与安装过程分离。

[第二个工作区笔记](../../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#second-workspace) 描述了基于路径的测试范围，以及 Git 传输的独立限制。
