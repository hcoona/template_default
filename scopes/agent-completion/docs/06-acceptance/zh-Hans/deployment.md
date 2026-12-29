# 生命周期声明

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../deployment.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## STOP-001

通过 [Stop](../../../src/agent-completion/.apm/hooks/feedback.json) 细化 [STOP-001](../../03-requirements/zh-Hans/deployment.md#stop-001)。使用原生事件名称及超时设置部署启动与停止命令。

谓词 · 针对固定的锁定机制和工具链，需在全新安装环境中比对完整的事件配置；调用顺序与延续性属于独立的[主机检查](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-011)范畴。

检查[所有已配置的目标](../../../../../repo/tests/test_apm.py)。若存在遗漏的事件、重复的副本、不同的超时设置或命令，或预写检查缺失，则必须判定为失败。请以消费者的身份执行这些命令，并遵循[评审流程](../../../../../repo/docs/06-acceptance/zh-Hans/verification/README.md#agent-completion)。
