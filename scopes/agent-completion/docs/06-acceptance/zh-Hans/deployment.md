# 生命周期声明

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../deployment.md) · 简体中文机器译本，请以原文为准。

## STOP-001

通过 [Stop](../../../src/agent-completion/.apm/hooks/feedback.json) 细化 [STOP-001](../../03-requirements/zh-Hans/deployment.md#stop-001)。使用这些命令的原生事件名称及超时设置来执行启动和停止操作。

谓词 · 对于固定的宿主和工具链而言，应比较全新安装环境中的完整事件配置；调用顺序与执行流程属于不同的[宿主检查](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-011)内容。

检查[所有已配置的目标](../../../../../repo/tests/test_apm.py)。如果存在任何遗漏的事件、重复的副本、不同的超时设置或命令，或者预写检查失败，那么检测必然会失败。请以使用方的身份执行这些命令，并遵循[评审流程](../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#agent-completion)进行操作。
