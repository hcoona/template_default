# ADR 评审测试

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · 简体中文机器译本，请以原文为准。

在仓库根目录中运行 `mise exec -- uv run --locked pytest scopes/review-adr/tests` 命令。[第二个使用方的测试](../../../../tests/test_install.py)会通过带有 [锁定的 APM CLI](../../../../../../mise.lock)的临时 Git 仓库来执行[REVIEW-ADR-002](../review.md#review-adr-002)任务。

## 评审行为

使用已安装的 `$review-adr` 工具来查看 [REVIEW-ADR-001](../review.md#review-adr-001) 中的这两个草案。将修订版本信息、发现的问题以及相关来源分别记录下来。

[第二个工作区说明](../../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#second-workspace)中详细描述了基于路径的测试的作用域以及 Git 传输过程中存在的限制。
