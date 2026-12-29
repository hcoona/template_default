# 智能体生命周期反馈机制

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../agent-feedback.md) · 简体中文机器译本，请以原文为准。

[PLATFORM-011](../../03-requirements/zh-Hans/engineering-platform.md#platform-011)在普通的回合结束阶段提供了反馈机会。宿主可能已经给出了回应，但停止事件并不能证明智能体已经完成了任务。该系统不会解析对话内容，也不会运行任何计算模型，更不会强迫智能体去做超出其权限范围的事情。

<a name="preflight"></a>

## 预检

在受信任的检出目录中，确保使用**与宿主相同的账户、工具链、缓存位置和环境**，完成[本地配置](../../01-governance/zh-Hans/overview.md#local-checks)后，运行 `mise run --quiet --raw eng -- --help` 命令，然后再启用相关事件。请查看实际的退出状态及命令使用情况。这样就可以评估并构建锁定的 CLI 了。即使包存储已经建立了相应的目录结构，NuGet 仍然可能需要 HTTP 元数据。因此，请确保在该配置文件中指定了有效的源地址或缓存位置，并且不要禁用包的恢复检查功能。在工具或环境发生任何变化后，都需要重新进行这些配置检查。需要注意的是，准备工作本身并不等同于验证过程。

在**每次**调用过程中，冷恢复操作都可能超过 30 秒的时限。这样一来，即使安装过程被冻结，客户端最终也可能无法获得任何基线数据或反馈信息。请检查宿主激活情况及超时日志；如果这些信息无法获取，那么在完成设置配置后，可以参考[人工状态检测结果](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)与原始基线数据进行对比，或者明确记录下这一缺失的观测结果。切勿将沉默视为成功，也切忌不断重试那些无法使用的工具。

## 触发条件

请仅在可信任的 Linux 工作树中使用 [冻结包](../../../../scopes/agent-completion/docs/01-governance/zh-Hans/README.md)。该包所包含的命令会使用 [检出目录启动任务](bootstrap.md)，而这个任务可能会执行构建逻辑。宿主必须提供一致的会话 ID、工作目录以及继续执行指示符。新的会话会锁定当前 HEAD 状态，并保留之前的工作状态；在恢复执行或进行压缩操作时，不得重置这些状态。即使没有脏文件存在，后续的提交操作也同样有效。

默认情况下，即使某个作业的初始状态已经发生了变化，也应保持其不变状态。在启动宿主之前，需将 `ENG_AGENT_BASE` 设置为双方约定的**完整提交 ID**，这样才能确保已在进行中的工作也能被包含在内。对于需要监督执行的作业，可以通过设置 `ENG_AGENT_HANDOFF` 来选择[外部交接方式](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md#optional-handoff)。这些都是明确表示同意执行尝试以检查现有范围的操作。请保持会话设置的稳定性，切勿从报告中推断出某个基准值，也切忌按照执行尝试的先后顺序来选择目标对象。

对于因工作表现突出而导致的状态变化，允许执行一次纠正尝试；对于会议中出现的不确定比较情况，也允许执行一次尝试。应抑制后续的提示信息及重复的请求，包括在条件允许的情况下避免重复使用轮次编号。切勿强制要求再次执行尝试。如果无法弥补这一差距，应记录下实际的观测结果、那些无法进行的检查以及所需的人工操作。在收到提醒后状态发生的变化可能仍需要经过验证；对于当地的观测情况，[人工查询结果](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)才是具有权威性的依据，而非缓存后的提示信息。

<a name="event-interface"></a>

## 事件接口

只有 `eng agent hook start` 和 `eng agent hook stop` 这两个命令会使用原生钩子格式来传递结果，而不是普通的 CLI 输出格式。这些固定命令会从标准输入读取一个 JSON 格式的事件数据。切勿将有效载荷文本用作命令、转录文件的路径或任何指令。在处理完某个事件后，应通过返回 0 以及一个 JSON 对象来表示操作成功；只有在进行纠正性操作时，才需要使用非空的 `reason` 字段来说明具体原因。

| 已部署的客户端 | 事件与输入 | 纠正性决策 |
| --- | --- | --- |
| [Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | `sessionStart`, `agentStop`: `sessionId`, `cwd`; `stopReason=end_turn`, `stop_hook_active=false` | `block` |
| [Codex CLI](https://developers.openai.com/codex/hooks/) | `SessionStart`, `Stop`: `hook_event_name`, `session_id`, `cwd`; `turn_id`, `stop_hook_active=false` | `block` |
| [Antigravity CLI](https://antigravity.google/docs/hooks/) | `SessionStart`, `Stop`: `hookEventName`, `cwd`, 最高层的 `conversationId=rootConversationId`; 完全处于空闲状态，`NO_TOOL_CALL`, `executionNum=0`, `continuationActive=false` | `continue` |

切勿继续执行那些处于非活动状态、已被取消、由子代理执行、重复发生或含义模糊的事件。在尝试访问会话数据之前，必须拒绝那些具有混合生命周期状态的指标。特别需要注意的是，Antigravity 启动请求并不包含其他客户端的 `source` 字段；因此，绝不能将这种混合状态的恢复请求视为新的基线数据。只有对于那些与已观察到的决策结果相匹配的情况，才应记录失败次数和时间间隔。中性输出、激活失败、宿主不受支持、超时、中断、事件不可读或启动器不可用，均**不能**作为验证依据。实际调用和交付由宿主控制。请检查[协议及其限制](../../05-design/zh-Hans/agent-feedback.md)和[客户端检查项](../../06-acceptance/zh-Hans/verification/README.md#agent-completion)。
