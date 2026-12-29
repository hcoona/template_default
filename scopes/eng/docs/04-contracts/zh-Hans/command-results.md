# 命令执行结果

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../command-results.md) · 简体中文机器译本，请以原文为准。

[ENG-001 和 ENG-002](../../03-requirements/zh-Hans/first-version.md#command-outcomes)采用相同的验收结果格式。[工作流程讨论](../../01-governance/zh-Hans/README.md#intent-and-constraints)为结构化诊断信息的选取提供了依据。以下示例即为验收测试的预期结果。

<a name="process-boundary"></a>

## 过程边界

对于普通的、被成功识别的调用，需要将一个 UTF-8 格式的 JSON 对象完整地写入标准输出中，包括在发生错误时也是如此。请不要将进度信息、日志内容或子进程的输出结果写入标准输出。调用方需要获得完整的处理结果以及相应的进程退出状态；如果文档缺失或格式不正确、启动失败或进程退出状态不一致，那么就无法说明调用是成功的。

| `status` | 退出 | 含义 |
| --- | --- | --- |
| `ok` | 0 | 该命令提供了完整的本地响应结果，或通过了所有要求的验证检查。 |
| `failed` | 1 | 现有的证据表明应当予以拒绝，例如某个文件不属于任何实体，或者某个组件 ID 存在重复。 |
| `incomplete` | 1 | 所需的观测结果或请求得到的答案中包含的部分信息目前无法获取。请列出目前已掌握的所有相关发现。 |

务必包含一个 `diagnostics` 数组。在操作成功时，可使用空数组；任何其他结果都至少需要包含一条诊断信息。只有那些已有明确答案的查询才会包含 `context` 字段。对于不可用的可选字段，应直接忽略它们。路径应使用以 `/` 为分隔符的仓库相对路径，并保持原有的拼写规则，其中 `.` 表示根目录。下面将对这两个与责任主体相关的项目字段进行详细说明。

<a name="context"></a>

## 背景

在[参考检出目录](../../06-acceptance/zh-Hans/first-version.md#eng-001)中的 `eng context scopes/review-adr/tests/test_install.py` 文件中，可以找到该测试的负责主体、直接测试目录以及相关的指导信息。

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

- `path` 即为解析后的查询结果。当 `role` 为 `owned` 时，需要包含[类型化的责任主体](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#identifiers-and-references)。一个组件拥有一个根节点、组件 ID 以及相对于责任主体的主项目。而一个组件组的 `kind` 属性会被设置为 `group`，其根节点即为该组件组的路径。联合契约的 `kind` 属性被设置为 `joint-contract`，其声明结构包括根节点以及按顺序排列的组件 ID 组成的 `participants` 数组。无论是组件组还是联合契约，都不具备 `id` 或 `primaryProject` 属性。
- 对于已注册的项目文件，还要包含 `context.project`，其中有相对于责任主体的 `path` 和布尔值 `primary`。查询上面的源清单会得到 `{"path":"src/review-adr/apm.yml","primary":true}`。对于组件组和联合契约的项目，`primary` 始终为 false。
- 只有本地测试根目录可用时才提供 `tests`。按顺序列出适用的[指引](../../03-requirements/zh-Hans/first-version.md#guidance)，如有适用的测试套件 README，则排在最后。任何一项存在缺口时，`incomplete` 结果中仍可包含已知的责任主体。指出受影响的路径。仅缺少可选文件不会造成缺口。
- 经过确认的 `configuration` 或 `deployment` 角色会提供 `path`、`role` 以及 `guidance`，但这些信息不包含归属关系字段。在完成目录清单评估后，这些角色的具体配置会依赖于本地证据，且它们不需要组件 ID。
- 对于普通的、无归属关系的路径、被确认为缺失的路径或被禁止使用的路由，应返回 `failed` 而不提供任何上下文信息；如果该路由本身无法被读取，也应返回 `incomplete` 而不提供任何说明。由于读取失败而导致的身份识别错误也会使归属关系变得不明确。切勿借用他人的答案。
- 如果责任主体的主键存在明显的格式错误，那么进行普通的源代码查找时会返回错误信息 `missing-identity`，因为该声明中并未提供任何标识符。无论是直接检查该声明本身，还是在进行验证时，都会得到结果 `incomplete` 或 `invalid-declaration`。

<a name="verification"></a>

## 验证

[布局验证](layout.md)会检查元素的位置摆放情况，并生成经过验证的视图。而仅针对目录清单进行的验证则不会检查元素的位置摆放。

`eng verify catalog` 会直接报告检出目录的结果，而不会附带任何上下文信息。只有[明确要求的与作用域相关的证据](scopes.md)在检测成功时才会添加 `scopes` 字段。对于那些检测不完整的案例，其结果会比那些检测结果明确的案例更具优先性。例如，某个扫描过程可能会先发现一个未注册的客户端，然后才无法继续检测其他目录。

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

如果[验证失败](catalog-evaluation.md#evaluation-result)，则所有命令都将无法使用该导出功能；而[扫描遗漏](checkout-access.md#completeness)仅会影响验证过程。如果存在未处理的文件，即使完成全面扫描，最终的验证结果也会不完整。请检查[配对结果](../../06-acceptance/zh-Hans/first-version.md#command-results)是否正确。

## 追溯

[`verify trace` 和 `trace <path>`](trace.md) 仅在操作完全成功后才会添加相应的 `trace` 记录。这两种方法遵循上述相同的进程边界规则，而不适用于局部查找过程中产生的部分结果情况。此外，[trace 诊断信息](trace.md#publication)也属于这些诊断机制的一部分。

[影响分析与规划](planning.md) 会重用该边界条件。成功的 `impact` 会生成 `impact`；成功的 `plan` 会添加 `plan` 并形成完整的 `trace`。只有执行“干净快照”操作时，才会生成 `snapshot`。详见 [请求诊断信息](planning.md#requests)。

<a name="execution"></a>

## 执行过程

即使某个工作进程出现故障或导致执行中断，[pytest](pytest.md)也会生成一批回执。然而，当测试命令存在错误(`invalid-execution`)或所需依赖条件无法满足(`execution-unavailable`)时，pytest 将不会生成任何回执。如果某个工作进程执行失败，pytest 会返回 `pytest-failed`；而如果相关证据缺失或存在不一致之处，pytest 则会返回 `pytest-incomplete`。这两种方式都应被采用，即同时保留诊断信息，并使用 `incomplete` 状态。原生身份字段包含用于同一作业内部比较的绝对观测结果，而非用于在后续运行中打开的路径信息。

[Node 命令](node.md)应使用 `nodeExecution`，而非 pytest 的 `execution` 批处理机制。无效的执行顺序或缺失的先决条件都会导致相同的预分发结果。对于执行失败的脚本，应使用 `node-failed`；而对于缺少进程记录或输出证据的情况，则应使用 `node-incomplete`。需要同时检查操作结果以及原生系统的退出状态。

[.NET 测试目标](dotnet.md)会使用 `dotnetExecution`。如果顺序错误或所需前提条件无法满足，将无法生成回执。当原生测试过程失败时，会返回 `dotnet-failed`；如果相关进程未运行或没有输出证据，则会返回 `dotnet-incomplete`。在适用的情况下，应同时保留这两种状态信息。

[Ruby 测试套件](ruby.md)使用 `rubyExecution` 进行测试。当 RSpec 测试失败导致非零退出码时，应使用 `ruby-failed`；而当交付证据丢失时，则应使用 `ruby-incomplete`。回执中会明确列出这两种输出结果，但它本身并不代表评估结果。

对于 Node、.NET 和 Ruby 来说，在启动之前，监督程序[预留资源](../../../src/ProcessRunner.cs)会专门读取步骤 `*.started` 中指定的文件内容。该文件应包含以 ASCII 格式表示的、不包含换行符的原始标准输入数据，这些数据由小写字母 SHA-256 表示。而[调用方](../../../../../repo/scripts/process_receipt.py)则需要能够区分拒绝响应与因网络问题导致的响应丢失这两种情况。分派前明确拒绝的指令不产生原生结果，即使存在标记和看似可信的报告也一样。没有可识别的回执时，只有匹配的预留记录才能将新输出与该指令关联，且仅供诊断。它无法证明进程已启动、以何种状态退出或是否通过。已发出的指令绝不能重试。这假设存储环境是私密的且稳定的，调用过程是唯一的，相关进程也是可信赖的；同时，也假设不存在作者模仿监督者来篡改数据的情况。

<a name="assessment"></a>

## 评估

对于[评估](assessment.md)，应使用 `assessment`，而非执行回执。在出现故障时需记录 `checks-failed`，在存在时间间隔时需记录 `evidence-incomplete`，这两种情况均需予以保留。只有当所有测试均自动通过时，才能视为 `ok`。无效的输入(`invalid-assessment`)或不可用的操作(`assessment-unavailable`)都无法生成可供使用的决策结果。

## 完成反馈

[智能体状态](completion.md#reading-the-answer)采用这种格式。只有 `eng agent hook start` 和 `eng agent hook stop` 需要遵循[宿主响应契约](../../../../../repo/docs/04-contracts/zh-Hans/agent-feedback.md#event-interface)。当它们的退出代码为 0 时，表示事件已经得到处理，即使宿主被要求继续执行也是如此。这个退出代码绝不代表验证结果。

## 诊断信息

在程序化处理中，可使用 `code` 和 `path`；当具体观测结果、预期条件及故障原因已知时，可使用 `message`；对于存在冲突的声明，应包含 `relatedPaths`，并在解释中明确指出相应的责任主体。对于那些在检出目录之外被拒绝的参数，需在消息中指明出现故障的具体部分。对于那些因缺少注册目标而无法被解析的情况，应在 `path` 中使用完整的注册路径，并在 `relatedPaths` 中列出导致无法解析的缺失祖先路径。当不存在有效的仓库位置时，应省略 `path` 参数。使用方并不需要对查找结果进行特定的排序。

| 条件 | 代码 |
| --- | --- |
| 工作树、评估工具或扫描程序无法提供所需的输入数据。 | `checkout-unavailable`, `catalog-evaluation`, `incomplete-scan` |
| 文件系统观测结果 | `missing-path`, `prohibited-path`, `read-failed` |
| 证据或部署证明 | `invalid-declaration`, `unsupported-format`, `unresolved-evidence` |
| 身份与边界 | `no-owner`, `missing-identity`, `identity-conflict`, `root-conflict`, `invalid-membership`, `invalid-participant`, `invalid-layout` |
| 注册与分班 | `unregistered-project`, `registration-conflict`, `misplaced-project` |
| 无法可靠地提供本地测试环境或相应的指导方案。 | `test-root-unavailable`, `guidance-unavailable` |
