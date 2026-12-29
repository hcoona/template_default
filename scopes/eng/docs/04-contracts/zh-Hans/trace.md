# 决策与需求追溯

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../trace.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-008](../../03-requirements/zh-Hans/trace.md#eng-008) 适用于某个受信任的检出目录。`eng verify trace` 命令会发布完整的追溯信息；`eng trace <path>` 命令则针对调用方所在路径下的现有项目生成追溯视图。执行这些命令需要该检出目录的[声明解析器](../../../../../repo/scripts/acceptance.py)、PATH 环境变量中指定的 Python 3.15 版本，以及 Git 和 Pkl 工具。请仅在这些可以安全运行该检出目录代码的环境中执行这些命令。它们不会执行测试、导入测试模块、构建产品或授予批准。较旧的命令版本仍保留其原有的前提条件及输出结果。

<a name="publication"></a>

## 发布

请遵循 [流程契约](command-results.md#process-boundary) 的要求。所有请求都必须完成 [布局验证](layout.md)，并基于相同的经过验证的 [作用域视图](scopes.md)。任何被拒绝的输入都会导致整个追溯失效；范围较窄的请求无法掩盖其他作用域中的错误。未被占用的配置或部署不能成为追溯焦点。对于与这些检查无关的本地处理结果，可使用 `eng context` 进行标识。

- 保留现有的检出目录与归属关系诊断信息。将被拒绝的文档或作用域链接报告为 `invalid-trace`；将不可用的读取器、失败的处理过程或格式错误的观测结果报告为 `trace-unavailable`（或 `incomplete`）。处理失败时，严禁发布空结果。
- 在成功时，响应中应包含 `trace.guides`、`trace.decisions` 和 `trace.requirements`。完整响应中，每个作用域对应一条指导信息；精简响应也会包含带有指令路径的普通 `context`。这些指导信息从仓库中的 `parentRoot` 开始追踪至焦点，涵盖每个类型的 `owner` 及文档 `index`。请勿使用参与者或组件组链接作为快捷方式。
- 仅在完整追溯过程中，`observations.scopes` 才会保存未经过投影处理的验证结果，而 `observations.files` 则存放用于验证图结构的检出目录路径及责任主体相关观测结果。在确认这些内容之前，需将每一项被投影处理的指导原则、父节点信息、实现细节、见证数据、记录内容、规则以及测试框架，与那些属于**同一请求**的观测结果进行逐一比对。
- 一项决策包括其 `declaration` 部分（责任主体根节点、本地 ADR 编号、标题、记录路径、状态、规则标题及标签、测试框架标题、模式及示例）、`ruleOwner`、`harnessOwner` 和 `requirementId` 部分。系统仅会返回那些在指定作用域内被成功验收的决策。现行规则必须指向责任主体的相关文档，而不能指向原始的 ADR 模板或决策记录。提案中已有的标题并不构成一条有效的规则。测试框架是通过特定的验收文件及锚点来关联到相应决策的。`Test` 部分要求必须有自动化的验证机制；而 `Review` 部分则并不要求必须进行测试或完成评审流程。
- 需求包含其原始 [声明](../../../../../repo/docs/02-architecture/zh-Hans/documentation-layout.md#acceptance-index)（由 `owner` 和 `id` 限定），以及 `implementationOwner`；仅针对自动化路径时，还需包含 `testOwner`。所有责任主体引用均为该检出目录中的根路径。实现可提供不同责任主体的承诺。测试必须属于一个 [已验证合格的测试套件](scopes.md)。
- 完整的追溯包含所有已声明的义务各恰好一次，其中包括手工工作。针对焦点返回（focus return），其定义为局部义务、所列测试框架（harness）的目标以及任意作用域（scope）中明确文件引用的并集。列出所有匹配的 `reasons`：`local`、`harness`、`reference`。保留具有代表性的 `declaration.basis`，并按源顺序保留需求行 `Basis:` 中 `bases` 涉及的所有链接，包括额外的局部来源和固定的外部引用。当引用与任意局部基础、需求、准则、实现、测试、规范或配置中的确切选定文件完全匹配时，即视为匹配；若存在此类文件，则将其作为 `references` 明确包含在内。这些并非见证文件（witnesses）。交叉引用不会扩展指南链。

这些链接仅作为起点。审核人员仍需判断其适用性，检查相关来源，并[评估相应的执行证据](../../../../../repo/docs/05-design/zh-Hans/ci.md#case-evidence)。任何缺失的链接都不允许作为减少测试套件规模的依据。
