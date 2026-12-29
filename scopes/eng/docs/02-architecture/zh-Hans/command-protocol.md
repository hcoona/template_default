# 当命令能够响应时

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../command-protocol.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

假设 Pkl 评估器生成了有效文档后退出失败。若文档解析完成后立即发布结果，可能被视为评估成功。

[CommandProtocol](../../../specs/CommandProtocol.tla) 组合了 ENG-001 与 ENG-002 的[共享职责](ownership.md#shared-responsibilities)。流程始于[可执行文件与检出目录选定](../../04-contracts/zh-Hans/execution.md#repository-checks)后的识别调用。一次调用对应一个稳定的检出。同一已安装工具可使用不同数据启动另一次调用。

<a name="evidence-needed-for-a-reply"></a>

## 回复所需证据

每步记录一次完成的观测结果，包括任何失败；同行内的观测结果完成顺序任意；模型每次仅记录一次完成，即便操作重叠。

| 阶段 | 所需观测结果 | 交接 |
| --- | --- | --- |
| 评估项目总表 | [文档流](../../04-contracts/zh-Hans/catalog-evaluation.md#evaluation-result)结束与评估器退出 | 两者均须接受。若拒绝，则跳过检查并返回 `incomplete`。 |
| 验收后的上下文 | [身份证据](../../04-contracts/zh-Hans/project-inspection.md#classification-and-identity)及含本地证据的[请求路径](../../04-contracts/zh-Hans/checkout-access.md#checkout-and-path) | 分配责任主体前，检查路由及任何[部署记录](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)。针对项目，检查其确切注册与测试放置。配置与已部署副本无需组件 ID。 |
| 验收后的验证 | 身份证据、[候选版本项目枚举列表](../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)及[目录证据](../../04-contracts/zh-Hans/checkout-access.md#directory-evidence) | 将注册结果与测试安排结果结合目录检查和身份验证进行综合分析。即使存在扫描间隔导致最终判断不完整，也应保留已获得的检测结果。 |

例如，`Orders/Extra/` 下的某个项目无需移动即可成为测试项目，其注册信息依然匹配。两种命令都必须对声明执行[位置检查](../../06-acceptance/zh-Hans/first-version.md#test-locations)；而位于其旁的普通文件则无需进行项目枚举列表检查，且其责任主体保持不变。

当验证请求需要 [作用域证据](../../04-contracts/zh-Hans/scopes.md) 时，应在目录观测结果中包含明确的仓库测试套件；验证结果应在发布时呈现，而非在逐个读取责任主体信息时呈现；无论是本地查询还是默认验证，均无需此额外输入。

<a name="mapping-to-a-single-result"></a>

## 映射为单一结果

[精化检查](../../06-acceptance/zh-Hans/verification/README.md#command-protocol)通过固定的场景(`request`)来识别该调用行为，并观察 `published` 中[结果与退出对](../../04-contracts/zh-Hans/command-results.md#process-boundary)的排列顺序。同时，它会隐藏内部的观测结果(`data`)以及已经完成的处理步骤(`received`)。

| 操作步骤 | 调用方能够看到的效果 |
| --- | --- |
| `Init` | 有一项请求，但目前尚未得到任何结果。 |
| `Collect` | 无。完成某一步操作后，请求内容及输出结果均保持不变。 |
| `Publish` | 单一的抽象 `Commit` 步骤。所有必要的观测结果均已完备，且响应与本次请求的预期结果一致。 |
| `Finished` | 无。该回复为最终决定。 |

每个集合完成一个步骤。仅当导出被采纳时，才会引入第二组有限步骤。在 `Next` 具有弱公平性的前提下，持续使能的推进最终会发生。该模型假设外部操作最终会成功或返回失败，但未对停滞的子进程规定时间界限。发布一对模型表示逻辑结果。[过程检查](../../06-acceptance/zh-Hans/first-version.md#command-results) 仍需执行流处理及实际退出。

最终助手响应 `c703d10f-a3e2-52d2-9c2f-6390b17f9144` 的 [工作流导出](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md) 中第 6.3 节和第 7 节规定了此映射及失败用例的选择。
