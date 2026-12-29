# 暂停并终止部署会话

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../deployment.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [智能体反馈](../../../../../repo/docs/03-requirements/zh-Hans/engineering-platform.md#platform-011)与[工作区消耗情况](../../../../../repo/docs/02-architecture/zh-Hans/apm-packages.md#source-and-consumer)。

## STOP-001

已冻结的 APM 工作区必须向配置的客户端同时部署会话基线捕获与轮次结束反馈，且不得影响 [原始输入保护](../../../../protect-inputs/docs/03-requirements/zh-Hans/deployment.md#hook-001)。部署目标应为匹配的检出目录，而非 PATH 中的已安装工具。部署行为本身不建立信任，也不能证明主机执行了该命令。
