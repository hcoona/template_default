# 命令在什么条件下可以给出结果

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../command-protocol.md) · 简体中文机器译本，请以原文为准。

假设 Pkl 评估工具生成了有效的评估结果文件，但随后却未能成功退出程序。那么，在文件解析完成后立即发布评估结果，其实也可以被视为一次“成功的评估结果”。

[CommandProtocol](../../../specs/CommandProtocol.tla)为 ENG-001 和 ENG-002 组合构成了[共同承担的责任](ownership.md#shared-responsibilities)。该过程以[可执行文件与检出目录的选择](../../04-contracts/zh-Hans/execution.md#repository-checks)之后发生的某个被识别的调用行为开始。每次调用都会使用一个稳定的检出目录；同一套安装好的工具可以使用不同的数据来启动另一次调用。

<a name="evidence-needed-for-a-reply"></a>

## 回复所需的证据

每个步骤都会记录一次完成的观测结果，包括任何出现的故障情况。在同一行中，这些观测结果可以以任意顺序排列。即使操作之间存在重叠，该模型也会每次只记录一次完成情况。

| 阶段 | 所需的观测结果 | 交接 |
| --- | --- | --- |
| 评估目录清单 | [文档流](../../04-contracts/zh-Hans/catalog-evaluation.md#evaluation-result)结束，评估工具退出 | 两者都要接受。如果被拒绝，则跳过检查并返回 `incomplete`。 |
| 验收后的环境 | [身份证据](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity)以及拥有相应证据的[请求的路径](../../04-contracts/zh-Hans/checkout-access.md#checkout-and-path) | 在为某个组件指定责任主体之前，请先核实其路由信息以及相关的[部署记录](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)。对于一个项目而言，还需要确认其具体的注册信息及测试环境配置。已配置并部署好的组件无需设置组件 ID。 |
| 验收后的验证 | 身份证据、[候选版本清单](../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)以及[目录证据](../../04-contracts/zh-Hans/checkout-access.md#directory-evidence) | 将注册结果与测试安排结果相结合，并进行目录检查和身份验证。即使存在扫描时间间隔导致最终判断不完整，也应保留已获得的检测结果。 |

例如，`Orders/Extra/` 目录下的某个项目无需进行任何操作即可被改为测试项目，其注册信息依然有效。这两种修改命令都必须对相关声明应用[位置检查规则](../../06-acceptance/zh-Hans/first-version.md#test-locations)；而对于该项目旁边的普通文件而言，无需进行任何清单检查，其责任主体也不会发生改变。

当进行验证请求并需要[作用域证据](../../04-contracts/zh-Hans/scopes.md)时，应在观测结果中明确列出所使用的仓库测试套件。在结果发布时，应展示经过验证的最终结果，而非各个责任主体的具体处理情况。无论是本地查询还是默认的验证流程，都不需要这种额外的输入信息。

<a name="mapping-to-a-single-result"></a>

## 映射为单一结果

[细化检查](../../06-acceptance/zh-Hans/verification/README.md#command-protocol)会根据固定的场景(`request`)来识别相应的调用行为，并观察 `published` 中[结果与退出序列对](../../04-contracts/zh-Hans/command-results.md#process-boundary)的排列顺序。该检查会隐藏内部的观测数据(`data`)以及已完成的处理步骤(`received`)。

| 操作步骤 | 调用方能够看到的效果 |
| --- | --- |
| `Init` | 有一个请求，但目前还没有得到任何结果。 |
| `Collect` | 没有。完成某一步操作后，请求内容和输出结果都不会发生任何变化。 |
| `Publish` | 单个抽象步骤 `Commit`：所有所需的观测结果均已完成，且响应结果与此次请求的预期结果一致。 |
| `Finished` | 没有其他意见。该回复为最终决定。 |

每个集合完成一个步骤；只有被接受的导出结果才会引出第二组有限的步骤。在 `Next` 具有弱公平性的情况下，系统最终会持续向前推进。该模型假设外部操作最终会成功完成，或者会返回失败结果；对于那些陷入僵局的子进程，该模型并未规定任何时间限制。发布一对模型属于一种逻辑上的结果。[流程检查](../../06-acceptance/zh-Hans/first-version.md#command-results)仍需执行流处理操作以及完成实际的退出流程。

在[工作流程导出文件](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)中，最终助手回复 `c703d10f-a3e2-52d2-9c2f-6390b17f9144` 的第 6.3 节和第 7 节明确了这种映射关系以及失败案例的选择标准。
