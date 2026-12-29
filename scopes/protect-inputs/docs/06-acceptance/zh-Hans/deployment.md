# 钩子验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../deployment.md) · 简体中文机器译本，请以原文为准。

## HOOK-001

通过 [PreToolUse](../../../src/protect-inputs/.apm/hooks/originals.json) 细化 [HOOK-001](../../03-requirements/zh-Hans/deployment.md#hook-001)。每个已配置的部署环境中都必须包含该作者编写的预处理命令。

谓词 · 将已安装的预工具配置与每个客户端的命令格式、匹配规则以及五秒超时设置进行对比。安装过程并不会自动建立宿主调用关系。

[安装被冻结的工作区](../../../../../repo/tests/test_apm.py)，并检查每个目标对象的预工具事件。一个新的锁定状态能够准确再现那些错误的设置。如果发现某个目标对象缺失、处理程序或命令发生了变化、超时时间被调整，或者像 Copilot 的 `str_replace_editor` 这样的工具无法使用，都应该将其视为无效结果。[决策测试](../../../../../repo/tests/test_protect_inputs.py) 能够帮助区分这些编辑操作与仅仅是视图上的变化。仅仅因为某个工具能够被匹配上，并不意味着人们真正理解了它的参数；PowerShell 仍然没有通过 shell 检查。请使用[INPUT-001](../../../../../repo/docs/06-acceptance/zh-Hans/original-inputs.md#input-001)单独验证实际的宿主情况。
