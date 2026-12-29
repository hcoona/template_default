# 命令结果

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../command-results.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-001 和 ENG-002](../../03-requirements/zh-Hans/first-version.md#command-outcomes)采用相同的结果格式。[工作流讨论](../../01-governance/zh-Hans/README.md#intent-and-constraints)为结构化诊断信息的选取提供了依据。以下示例为验收测试的预期结果。

<a name="process-boundary"></a>

## 过程边界

对于普通的、被成功识别的调用，需向标准输出写入一个 UTF-8 JSON 对象，即使发生故障时也要包含该对象。请勿将进度信息、日志及子进程输出写入标准输出。调用方需要获取完整的调用结果以及匹配的进程退出状态；若文档缺失或格式错误、启动失败或退出状态不一致，均不能判定为成功。

| `status` | 退出 | 含义 |
| --- | --- | --- |
| `ok` | 0 | 该命令提供了完整的本地响应，且通过了所有要求的验证检查。 |
| `failed` | 1 | 现有证据足以证明应予以拒绝，例如存在无责任主体的普通文件或重复的组件 ID。 |
| `incomplete` | 1 | 所需的观测结果或请求答案的某部分不可用。请包含所有已确定的发现。 |

必须始终包含一个 `diagnostics` 数组；成功时为空数组，其他结果至少包含一条诊断信息。仅当查询已有确定答案时才包含 `context` 字段；省略不可用的可选字段。路径须使用以 `/` 分隔的仓库相对路径，保持实际拼写，其中 `.` 表示根目录。以下描述两个与责任主体相关的项目相对路径字段。

<a name="context"></a>

## 背景信息

在[参考检出目录](../../06-acceptance/zh-Hans/first-version.md#eng-001)中的 `eng context scopes/review-adr/tests/test_install.py` 文件中，可以查看到该测试的负责主体、直接测试目录以及相关指导原则。

```json
{
  "status": "ok",
  "context": {
    "path": "scopes/review-adr/tests/test_install.py",
    "role": "owned",
    "owner": {
      "kind": "component",
      "root": "scopes/review-adr",
      "id": "review-adr",
      "primaryProject": "src/review-adr/apm.yml"
    },
    "tests": "scopes/review-adr/tests",
    "guidance": ["AGENTS.md", "scopes/review-adr/tests/README.md"]
  },
  "diagnostics": []
}
```

- `path` 表示解析后的查询结果。当 `role` 为 `owned` 时，需包含[指定责任主体](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#identifiers-and-references)。一个组件拥有一个根节点、组件 ID 以及相对于责任主体的主项目。一个组件组的 `kind` 属性被设置为 `group`，其根节点即为该组件组的路径。联合契约的 `kind` 属性被设置为 `joint-contract`，其根节点为声明中各组件 ID 按顺序排列组成的数组 `participants`。无论是组件组还是联合契约，都不具备 `id` 或 `primaryProject` 属性。
- 对于已注册的项目文件，还需包含 `context.project`，其所有者相对路径为 `path`，布尔值为 `primary`。查询上述源声明文件可得 `{"path":"src/review-adr/apm.yml","primary":true}`。对于组件组和联合契约项目，`primary` 始终为 false。
- 仅在本地测试根目录可用时提供 `tests`。按顺序列出适用的 [指导原则](../../03-requirements/zh-Hans/first-version.md#guidance)，若存在相关测试套件 README 则置于末尾。任一缺失均可能导致已知责任主体处于 `incomplete` 结果状态，需识别受影响的路径；仅缺失可选文件不会造成此类缺口。
- 已确认的 `configuration` 或 `deployment` 角色仅提供 `path`、`role` 和 `guidance`，不包含归属字段。经项目总表评估后，这些角色依赖本地证据，且无需组件 ID。
- 普通的无归属路径、已确认缺失的路径或禁止的路径，若无上下文则返回 `failed`；若路径本身无法读取，则返回 `incomplete` 且无上下文。因读取失败而隐藏的竞争身份也会导致归属不完整。切勿借用父级的结论。
- 若责任主体的主标识符被确认为格式错误，普通源查找将失败并返回 `missing-identity`。声明未提供任何 ID。直接检查该声明或在验证过程中检查该声明，结果均为 `incomplete` 且带有 `invalid-declaration`。

<a name="verification"></a>

## 验证

[布局验证](layout.md) 包含位置检查并请求已验证的视图。仅针对项目总表的验证不包含位置检查。

`eng verify catalog` 报告检出目录的结论，但不包含上下文对象。仅在 [明确要求提供作用域证据](scopes.md) 时，成功才会添加 `scopes` 字段。不完整的检查优先于确定的发现。例如，扫描可能在枚举另一个目录之前发现未注册的客户端。

```json
{
  "status": "incomplete",
  "diagnostics": [
    {
      "code": "unregistered-project",
      "path": "Client/package.json",
      "message": "The named package has no registration."
    },
    {
      "code": "incomplete-scan",
      "path": "Orders/Restricted",
      "message": "The directory could not be enumerated."
    }
  ]
}
```

[评估失败](catalog-evaluation.md#evaluation-result) 禁止所有命令使用该导出项；[扫描间隙](checkout-access.md#completeness) 仅影响验证；未解决的文件会使结论不完整，即使扫描已完成。请测试 [配对结果](../../06-acceptance/zh-Hans/first-version.md#command-results)。

## Trace

[`verify trace` and `trace <path>`](trace.md) 仅在完全成功后添加 `trace`。它们共享上述进程边界，而非本地查找的部分结果规则。[追溯诊断](trace.md#publication) 除下述内容外还需包含。

[影响与规划](planning.md) 复用该边界。成功的 `impact` 返回 `impact`；成功的 `plan` 添加 `plan` 并生成完整 `trace`。仅干净的快照操作返回 `snapshot`。参见 [请求诊断信息](planning.md#requests)。

<a name="execution"></a>

## 执行

[Pytest](pytest.md) 即使单个工作进程失败或出现间隙，也会返回整批作业的执行回执。无效顺序 (`invalid-execution`) 和不可用的先决条件 (`execution-unavailable`) 不提供回执。失败的工作进程返回 `pytest-failed`；缺失或不一致的工作进程证据返回 `pytest-incomplete`。若两者并存，保留两项诊断信息并使用 `incomplete`。原生身份字段包含同一作业内用于比较的绝对观测结果，而非后续运行中打开的路径。

[Node 命令](node.md) 使用 `nodeExecution`，而非 pytest 的 `execution` 批次；无效的执行指令或不可用的先决条件具有相同的预调度行为。脚本失败时使用 `node-failed`，缺少进程或输出证据时使用 `node-incomplete`。同时检查操作和原生退出状态。

[.NET 测试目标](dotnet.md) 使用 `dotnetExecution`。无效的执行指令或缺失的先决条件无法提供执行回执；原生测试进程失败时返回 `dotnet-failed`，若缺少进程或输出证据则返回 `dotnet-incomplete`；在适用情况下应同时保留这两种结果。

[Ruby 测试套件](ruby.md) 使用 `rubyExecution` 执行。当 RSpec 退出码非零时，使用 `ruby-failed` 标记；当交付证据丢失时，使用 `ruby-incomplete` 标识。执行回执识别这两种输出，但它本身并非评估结果。

对于 Node、.NET 和 Ruby，监督进程 [reserves](../../../src/ProcessRunner.cs) 在启动前独占该步骤的 `*.started` 文件。请以 ASCII 格式写入精确标准输入字节的小写 SHA-256 哈希值，且不含换行符。[caller](../../../../../repo/scripts/process_receipt.py) 必须能够区分拒绝响应与丢失的回复。显式的预分发拒绝不提供任何原生结果，即使存在标记和看似合理的报告。若无可识别的执行回执，仅凭匹配的保留记录才能将新输出与此顺序关联以进行诊断。它无法确立启动、退出或成功。切勿重试已发送的执行指令。此假设基于私有、稳定的存储、唯一的调用以及可信的进程，而非防范写入者模仿监督进程。

<a name="assessment"></a>

## 评估

在 [进行评估](assessment.md) 时，应使用 `assessment` 而非执行回执。对于失败情况，应包含 `checks-failed`；对于存在缺口情况，应包含 `evidence-incomplete`，视情况同时保留两者。仅当自动化检查完全通过时，方可判定为 `ok`。无效输入 (`invalid-assessment`) 或不可用操作 (`assessment-unavailable`) 无法提供可用的决策。

## 完成反馈

[智能体状态](completion.md#reading-the-answer) 采用此格式。仅 `eng agent hook start` 和 `eng agent hook stop` 适配 [主机响应契约](../../../../../repo/docs/04-contracts/zh-Hans/agent-feedback.md#event-interface)。其退出码 0 表示事件已处理，即使主机被要求继续执行亦如此。这绝非验证结果。

## 诊断信息

使用 `code` 和 `path` 进行程序化处理。使用 `message` 描述具体观测结果、预期条件及已知原因。包含 `relatedPaths` 以涵盖冲突声明，并在说明中指明已类型的责任主体。对于检出目录外的被拒参数，在消息中标识失败片段。对于缺失的注册目标，在 `path` 中使用完整注册路径，若缺失的祖先导致解析受阻，则在 `relatedPaths` 中包含该祖先。若无有效仓库位置，则省略 `path`。消费者无需对发现结果进行特定排序。

| 状态 | 代码 |
| --- | --- |
| 工作树、评估工具或扫描程序无法提供所需的输入数据。 | `checkout-unavailable`, `catalog-evaluation`, `incomplete-scan` |
| 文件系统观测结果 | `missing-path`, `prohibited-path`, `read-failed` |
| 声明或证据 | `invalid-declaration`, `unsupported-format`, `unresolved-evidence` |
| 身份与边界 | `no-owner`, `missing-identity`, `identity-conflict`, `root-conflict`, `invalid-membership`, `invalid-participant`, `invalid-layout` |
| 注册与放置 | `unregistered-project`, `registration-conflict`, `misplaced-project` |
| 本地测试根目录或指导方案无法可靠提供。 | `test-root-unavailable`, `guidance-unavailable` |
