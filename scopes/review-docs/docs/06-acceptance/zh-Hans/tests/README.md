# 文档评审测试

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · [术语表](../../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

使用已安装的 `$review-docs` 技能完成练习 [REVIEW-DOCS-001](../review.md#review-docs-001)。每个用例均需使用草稿形式。请记录修订版、评审发现及证据，切勿修改原始输入。

对于 [REVIEW-DOCS-002](../review.md#review-docs-002)，需单独执行 [工作区测试](../../../../../../repo/tests/test_apm.py)：

```sh
mise exec -- uv run --locked pytest repo/tests/test_apm.py
```
