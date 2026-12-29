# 部署会话开始与停止事件

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../deployment.md) · 简体中文机器译本，请以原文为准。

依据 · [智能体的反馈信息](../../../../../repo/docs/03-requirements/zh-Hans/engineering-platform.md#platform-011) 和 [工作区占用情况](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#source-and-consumer)。

## STOP-001

被冻结的 APM 工作区必须将其配置的客户端都设置为启用会话基线捕获功能以及轮次结束后的反馈机制，同时不得破坏[原始输入数据的保护机制](../../../../protect-inputs/docs/03-requirements/zh-Hans/deployment.md#hook-001)。部署目标应该是那些已经配置了相应检出目录的客户端，而不是 PATH 环境变量中已安装的任何工具。这样的部署过程并不能建立信任关系，也不能证明宿主确实执行了相应的命令。
