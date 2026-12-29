# 智能体生命周期反馈机制

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../agent-feedback.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[PLATFORM-011](../../03-requirements/zh-Hans/engineering-platform.md#platform-011) 在普通回合结束时提供反馈机会。主持人可能已展示回复，但停止事件并非智能体声称完成任务的证明。该钩子不解析对话文本、运行矩阵或指示智能体越权执行。

<a name="preflight"></a>

## 飞行前准备

在受信任的检出目录中，在与主机**相同的账户、工具链、缓存位置和环境**下完成 [本地配置](../../01-governance/zh-Hans/overview.md#local-checks)，并在启用事件前运行 `mise run --quiet --raw eng -- --help`。检查实际退出码与用法，以评估并构建锁定的 CLI。即使包存储已填充，NuGet 仍可能需要 HTTP 元数据。请确保该配置档案中提供已配置的源或有效缓存；不得禁用还原检查。工具或环境变更后需重新检查。准备不等于验证。

冷还原在**每次**调用时均可能超过 30 秒超时限制。客户端可能在冻结安装后仍无基线或反馈。请检查主机激活与超时日志。若不可用，在解决配置后针对原始基线使用 [手动状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)，或明确报告缺失的观测结果。切勿将静默视为成功，也不应持续重试不可用的工具。

## 英 Trigger

请仅在可信任的 Linux 工作树中使用[frozen 包](../../../../scopes/agent-completion/docs/01-governance/zh-Hans/README.md)。该包所使用的命令会通过[检出目录启动任务](bootstrap.md)来执行构建逻辑。主机必须提供一致的会话 ID、工作目录以及继续执行指示。新的会话会锁定 HEAD 状态并保留现有的工作状态；恢复执行或压缩操作都不应改变这一对比关系。即使没有脏文件，后续的提交操作也同样有效。

默认情况下，即使初始状态已变更（即处于脏状态），也应保持其不变。在启动主机之前，请将 `ENG_AGENT_BASE` 设置为双方约定的**完整提交 ID**，以包含已进行中的工作。对于受监控的作业，可选地通过 `ENG_AGENT_HANDOFF` 选择 [外部交接](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md#optional-handoff)；这些是明确用于检查现有范围的主动选项。请保持会话设置稳定，切勿根据报告推断基线，也切勿按到达顺序选择执行尝试。

对于因工作进展异常而导致的状态变化，允许提供一次纠正提示；对于会话中存在不确定性的比较情况，也允许提供一次提示。应抑制后续的连续提示或重复提示，包括在条件允许的情况下避免重复使用轮次编号。不应强制要求再次执行尝试。如果差距无法消除，应如实报告观测结果、无法进行的检查以及所需的人工处理工作。提醒后状态发生变化时，仍可能需要验证；[手动查询](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)才是本地观测的权威依据，而非缓存中的提示。

<a name="event-interface"></a>

## 事件接口

仅有 `eng agent hook start` 和 `eng agent hook stop` 会使用原生钩子格式来传递数据，而非普通的 CLI 结果。这些固定命令会从标准输入读取一个 JSON 格式的事件数据。切勿将有效载荷文本用作命令、转录文件的路径或任何指令。在处理完事件后，应以 0 退出状态并返回一个 JSON 对象；只有在需要给出纠正性响应时，才应使用非空的 `reason` 字段。

| 已部署的客户端 | 事件与输入 | 纠正性决策 |
| --- | --- | --- |
| [Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | `sessionStart`, `agentStop`: `sessionId`, `cwd`; `stopReason=end_turn`, `stop_hook_active=false` | `block` |
| [Codex CLI](https://developers.openai.com/codex/hooks/) | `SessionStart`, `Stop`: `hook_event_name`, `session_id`, `cwd`; `turn_id`, `stop_hook_active=false` | `block` |
| [Antigravity CLI](https://antigravity.google/docs/hooks/) | `SessionStart`、`Stop`：`hookEventName`、`cwd`，以及顶层的 `conversationId=rootConversationId`；这些设备都处于完全空闲的状态；`NO_TOOL_CALL`、`executionNum=0`、`continuationActive=false` 也是如此。 | `continue` |

不得继续处理非活动、已取消、子代理、重复或模糊的事件。在访问会话前，必须拒绝混合生命周期指示符。特别是，Antigravity 启动时不包含其他客户端的 `source` 字段；切勿将混合恢复视为新的基线。仅针对匹配的观察到的决策提供失败和间隙计数。中性输出、激活失败、不支持的主机、超时、中断、不可读事件或不可用的启动器不提供**任何**验证。主机控制实际的调用和交付。请查阅 [协议与限制](../../05-design/zh-Hans/agent-feedback.md) 和 [客户端检查](../../06-acceptance/zh-Hans/verification/README.md#agent-completion)。
