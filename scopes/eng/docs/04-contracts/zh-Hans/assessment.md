# 执行尝试评估

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../assessment.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-013](../../03-requirements/zh-Hans/assessment.md#eng-013) 是针对完整作业的一次自动化决策。应使用 [作业驱动程序](../../../../../repo/docs/05-design/zh-Hans/assessment.md)，而非提交旧工件。该内部操作使用所选作业的 CLI 执行，不会检出目录、运行检查、读取项目总表或判定合并权限。

<a name="inputs"></a>

## 输入内容

在检出目录根目录运行 `eng assess`，并使用 `CI_ASSESS_WORK` 命名一个位于树结构之外的新私有“执行尝试”目录 `assessment-INVOCATION`。要求使用受信任的稳定 Linux 检出环境及匹配的工具。`order.json` 绑定检出目录、请求（基线、头部、候选及首次“执行尝试”）、新鲜紧凑 UUID、绝对 CLI 路径和程序集哈希、历史完整性以及独立确认的提交。保持该“执行尝试”与投影“观测结果”分离。绑定项包括：

- `selections`、`outcomes` 和 `subtests`：各测试套件在选取和观测时刻的密封；`codes`：各进程的不同观测退出码，按首次观测顺序排列。
- `references`：在投影密封时，为每个 pytest 批次、每个报告的 .NET 源映射和每个 Vitest 报告器标题映射（`nodeTitles`，按测试套件键索引，再按用例 ID 键索引）生成配置对。包含重复对、需求路由之外的配置以及未被任何代表性见证使用的源记录。
- `setups`：发现前，针对每个锁定的 .NET 还原和内层构建的每字段密封。包含所有目标的编译器输入，即使构建仅目标也包含空列表。
- `deliveries`：包含已通过的 .NET 和 Node 记录的指令级执行回执，涵盖下达的命令、实际退出结果、执行回执以及所有经验证的命令输出引用。对于每一批通过 pytest 测试的记录，需将 `workers` 数组与所有会话及时间证据一同封存。`nodeRuntimes` 在安装前绑定运行时版本；`nodeListings` 在分发前将每个测试标签与其动态 Vitest 列表的 SHA-256 哈希值绑定。
- [Ruby](ruby.md) 在启动前通过其在 `inputs` 中的摘要绑定每个执行指令，并包含示例位置、描述及 ID；将完整的已确认记录（含出席情况）封存在 `deliveries` 中，并将已关闭的 `rubyExecutions` 封存在 `sections` 中。
- `sections`：封存已确认的计划、追溯、声明字段，以及已完成的适配层交付和预测需求。`expansion`、`inputs` 和 `tools`：封存各字段在其获取边界处的状态。历史是独立的选择，而非退出计数。

将规范化的 [用例证据](../../../../../repo/docs/05-design/zh-Hans/ci.md#case-evidence) 作为单个 UTF-8 JSON 对象通过 stdin 发送。将预评估中的失败项和差距保留在 `findings` 下。不得提交先前的决策。签名是观测中精确 JSON 值字节（含数组顺序）的小写 SHA-256。驱动程序在签名和提交时以相同方式编码每个值。将摘要视为身份标识，而非认证依据。拒绝重复字段、不同的主管或目录、复用的槽位或无效的执行指令。切勿从截断的回复中推断当前工作。

## 结果

专门保留 `assess.started`。对于经判定（judged）的请求，在 [命令结果](command-results.md#assessment) 中返回 `assessment`。需包含精确输入流的 `request`、`invocation`、`orderHash` 和 `evidenceHash`，以及 `scopeKnown`、`passed`、`checks`、`failures` 和 `gaps`。每次检查需记录其自身的失败项与差距（gaps）。报告中应包含具体的进程名称和测试套件名称，而不仅仅是总数。`scope` 用于报告计划核对结果；其他义务涵盖证据完整性、适配层交付、链接及收集器发现结果。并集决定自动判定结论。

作用域要求包含已受理请求、追溯（trace）、已知历史、完整发现工作及具体选择；已知选择仍可能缺失退出状态、结果或必要执行回执（receipt）；失败的测试也可能拥有完整证据；人工评审或成功的验证器运行均无法弥补缺失工作；失败的存在并不掩盖差距。

交付前，将不含终止换行符的相同结果字节写入 `decision.json`；响应与实际退出状态均需送达调用方；严禁重试已发送的执行指令；调用方仍需检查当前请求与发布内容，这些观测结果不能授权不同的候选项、输入集或尝试。
