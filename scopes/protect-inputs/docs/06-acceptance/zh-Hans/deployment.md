# 钩子验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../deployment.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## HOOK-001

通过 [PreToolUse](../../../src/protect-inputs/.apm/hooks/originals.json) 细化 [HOOK-001](../../03-requirements/zh-Hans/deployment.md#hook-001)。在每个已配置的部署中，必须存在由作者编写的预工具命令。

谓词 · 将已安装的预工具声明与每个客户端的命令形式、匹配器及五秒超时设置进行比对。安装过程并不建立主机调用关系。

[安装冻结的工作区](../../../../../repo/tests/test_apm.py)并检查每个目标的预工具事件。新的锁定状态能够准确复现错误的声明。若发现目标缺失、处理器或命令不同、超时时间变更，或工具（如 Copilot 的 `str_replace_editor`）丢失，则应拒绝该目标。[决策测试](../../../../../repo/tests/test_protect_inputs.py)可区分其编辑与视图变化；匹配到工具并不意味着理解其参数；PowerShell 仍不在 shell 检查范围内。需使用 [INPUT-001](../../../../../repo/docs/06-acceptance/zh-Hans/original-inputs.md#input-001) 单独验证实际主机。
