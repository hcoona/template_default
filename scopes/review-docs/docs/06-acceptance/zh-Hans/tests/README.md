# 文档评审测试

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · 简体中文机器译本，请以原文为准。

使用已安装的 `$review-docs` 技能来完成练习 [REVIEW-DOCS-001](../review.md#review-docs-001)。每个案例都应使用草稿格式进行操作。记录下修订版本、发现的结果以及收集到的证据。切勿修改原始输入内容。

对于[REVIEW-DOCS-002](../review.md#review-docs-002)，需分别运行[工作区测试](../../../../../../repo/tests/test_apm.py)：

```sh
mise exec -- uv run --locked pytest repo/tests/test_apm.py
```
