# 工程用 CLI

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../README.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

在具有[相应安装环境或构建配置](../../04-contracts/zh-Hans/execution.md)的 Git 工作树中，使用 Git 以及位于搜索路径中的该工作树的 Pkl CLI 来执行以下命令。

```sh
eng context scopes/review-adr/tests/test_install.py
eng verify catalog
eng verify layout
```

若未找到匹配项，请使用[检出目录启动器](../../../../../repo/docs/04-contracts/zh-Hans/bootstrap.md)。例如，运行 `mise run --quiet --raw eng -- verify layout` 命令。

第一个示例用于定位测试的责任主体、本地测试套件及指导信息；第二个示例检查注册状态；第三个示例验证[物理布局](../../04-contracts/zh-Hans/layout.md)并返回已验证的作用域视图。每个示例均返回一个 [JSON 结果](../../04-contracts/zh-Hans/command-results.md)。非零退出码仍可能携带有用的发现。

- app: [ENG-001](../../06-acceptance/zh-Hans/first-version.md#eng-001) — [test_guidance_oracle](../../../tests/test_eng_cli.py)
- app: [ENG-002](../../06-acceptance/zh-Hans/first-version.md#eng-002) — [test_partial_inventory](../../../tests/test_eng_cli.py)
- app: [ENG-003](../../06-acceptance/zh-Hans/first-version.md#eng-003) — [test_installed_eng](../../../tests/test_eng_delivery.py)
- app: [ENG-004](../../06-acceptance/zh-Hans/first-version.md#eng-004) — [test_revision_and_worktree_selection](../../../tests/test_eng_delivery.py)
- app: [ENG-005](../../06-acceptance/zh-Hans/scopes.md#eng-005) — [test_scope_view](../../../tests/test_eng_cli.py)
- app: [ENG-006](../../06-acceptance/zh-Hans/scopes.md#eng-006) — [test_scope_tree](../../../tests/test_scope_tree.py)
- app: [ENG-007](../../06-acceptance/zh-Hans/layout.md#eng-007) — [test_layout_oracle](../../../tests/test_layout.py)
- app: [ENG-008](../../06-acceptance/zh-Hans/trace.md#eng-008) — [test_trace_oracle](../../../tests/test_trace.py)
- app: [ENG-009](../../06-acceptance/zh-Hans/planning.md#eng-009) — [test_impact_oracle](../../../tests/test_impact.py)
- app: [ENG-010](../../06-acceptance/zh-Hans/pytest.md#eng-010) — [test_worker_oracle](../../../tests/test_execution.py)
- app: [ENG-011](../../06-acceptance/zh-Hans/node.md#eng-011) — [test_node_oracle](../../../tests/test_node_execution.py)
- app: [ENG-012](../../06-acceptance/zh-Hans/dotnet.md#eng-012) — [test_dotnet_oracle](../../../tests/test_dotnet_execution.py)
- app: [ENG-013](../../06-acceptance/zh-Hans/assessment.md#eng-013) — [test_assessment_oracle](../../../tests/test_assessment.py)
- app: [ENG-014](../../06-acceptance/zh-Hans/pytest.md#eng-014) — [test_enrollment_oracle](../../../tests/test_enrollment.py)
- app: [ENG-015](../../06-acceptance/zh-Hans/completion.md#eng-015) — [test_completion_oracle](../../../tests/test_completion.py)
- app: [ENG-016](../../06-acceptance/zh-Hans/ruby.md#eng-016) — [test_ruby_oracle](../../../tests/test_ruby_execution.py)
- app: [ENG-017](../../06-acceptance/zh-Hans/pytest.md#eng-017) — [test_companion_oracle](../../../tests/test_companion.py)
- app: [ENG-018](../../06-acceptance/zh-Hans/translation.md#eng-018) — [test_local_translation](../../../tests/test_translation.py)

有关本地文档的翻译，请参阅 [术语及模型工作流](../../04-contracts/zh-Hans/translation.md)。

如需查看 [已验证的作用域视图](../../04-contracts/zh-Hans/scopes.md)，请使用 `eng verify catalog --include-scopes`。当前操作与计划功能的边界划分，请参阅 [CLI 设计](../../02-architecture/zh-Hans/platform.md)。

对于可信检出，可运行 `eng trace repo/tests/test_apm.py` 以查看单个见证背后的各项义务，或运行 `eng verify trace` 以检查所有决策及映射。这些命令使用检出目录的 Python 解析器。请参阅 [需求到验收追溯契约](../../04-contracts/zh-Hans/trace.md) 和 [细化](../../05-design/zh-Hans/trace.md)。

使用 `eng impact --base HEAD` 查看当前编辑，或使用 `eng plan --base HEAD` 包含完整的发现工作。在解读缺失的历史对比时，请先阅读 [限制及前置选项](../../04-contracts/zh-Hans/planning.md)。

对于 pytest，使用 [作业驱动](../../../../../repo/docs/05-design/zh-Hans/pytest.md)。它将已选定的项目发送至 [执行 pytest](../../04-contracts/zh-Hans/pytest.md)。该操作不评估项目总表，也不决定整个作业。

对于已提交的 pnpm 工作区，[Node 驱动](../../../../../repo/docs/05-design/zh-Hans/node.md) 针对每个选定的成员命令使用 [执行 node](../../04-contracts/zh-Hans/node.md)。

对于已注册的 [Ruby 宝石](../../../../../repo/docs/06-acceptance/zh-Hans/tests/README.md#ruby-gems)，[作业](../../../../../repo/docs/05-design/zh-Hans/ruby.md) 使用 [执行 Ruby](../../04-contracts/zh-Hans/ruby.md) 运行预选择的 RSpec 测试套件。

[.NET 驱动程序](../../../../../repo/docs/05-design/zh-Hans/dotnet.md) 针对检测到的测试程序集使用 [execute dotnet](../../04-contracts/zh-Hans/dotnet.md) 命令执行操作。

[eng assess](../../04-contracts/zh-Hans/assessment.md) 是整个作业的决策边界，而非用于认可旧报告或启动测试的手段。

在提交工作成果之前，请运行 [eng agent status --base REV](../../04-contracts/zh-Hans/completion.md) 命令。这些 [生命周期绑定](../../../../../repo/docs/04-contracts/zh-Hans/agent-feedback.md) 是可选的，且采用原生 JSON 格式，它们并不替代验证。

<a name="intent-and-constraints"></a>

## 目标与约束

[初始构想，第一轮](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)中的第 1–2 项需求要求开发一款可安装的工具，该工具应具备自身的需求定义及可追溯的检查机制。根据[双方达成的作用域约定](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#cli-review)，这款工具应采用 C# 语言编写，运行在 .NET 11 平台上，并具备上下文查找功能以及检出目录验证机制。`eng context` 和 `eng verify catalog` 这两条命令会依赖[注册的责任主体](../../../../../repo/docs/02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md#decision)、[联合契约](../../../../../repo/docs/02-architecture/zh-Hans/adr/0013-separate-joint-contracts-from-groups.md#decision)以及[本地测试用例](../../../../../repo/docs/02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md#decision)来执行相应的功能。

[职责划分](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#where-a-rule-belongs) 适用于所有命令。在 [工作流导出](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md) 中，最终助手响应 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 的 4.3 节和 6.2 节建议通过路径查找适用指南。此时 [嵌套归属](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-004) 与 [规则继承](../../../../../repo/docs/01-governance/zh-Hans/document-governance.md#scope-and-inheritance) 均适用。同一助手响应的 6.2 节和 6.3 节为智能体提供了 JSON 示例与结构化诊断信息。首版结果格式与路径边界请参见 [结果格式](../../04-contracts/zh-Hans/command-results.md) 与 [路径边界](../../03-requirements/zh-Hans/first-version.md#path-boundaries)。

关于 2026-12-16 归属关系评审的智能体总结：维护者接受了基于本地上下文的判断，但未进行完整的检出目录验证。维护者还同意使用不同的比较键来执行 [不区分大小写的检查](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#reviewing-an-identity)；普通文件的路径保持不变。评审人员会对测试套件的用途和放置位置进行评估。该工具仍会验证项目注册信息以及明确的测试项目声明。维护者认可使用测试输入模板，以及有效的 [APM 锁文件](../../../../../apm.lock.yaml) 作为部署授权依据。所有命令都会通过路径和摘要值来匹配文件副本，APM 也会对部署操作的归属关系进行验证。

[注册需求](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-005) 涵盖所有项目。在 [Orders 示例](../../../../../repo/docs/06-acceptance/zh-Hans/groups.md#project-registrations) 中，测试套件及其共享库均解析为相同的组件 ID。决定运行哪些项目作为测试超出了这些命令的范围。

[ADR-0010](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision) 规定，所选检出目录在项目总表及读者的规则体系中具有权威性。

关于 2026-12-16 执行评审的智能体总结：维护者希望在各次提交中持续使用已安装的 `eng` 工具，仅在必要时才进行构建或重新安装。[ENG-004](../../03-requirements/zh-Hans/first-version.md#eng-004) 明确了该工具本身的变更与它所读取的文件内容变更之间的区别。

关于 2026-12-17 评审的智能体总结：维护者倾向于在条件允许的情况下，让各生态系统使用自身的接口来解析声明文件和锁定文件。详见 [读者选择指南](../../05-design/zh-Hans/first-version.md#choosing-a-manifest-or-lockfile-reader)。

<a name="current-work"></a>

## 当前工作

[开发工作流](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#from-intent-to-acceptance)始于上述目标与约束条件(L0)。[逻辑架构](../../02-architecture/zh-Hans/ownership.md)（L3）将后续的[需求](../../03-requirements/zh-Hans/first-version.md)及行为检查对应到各命令的职责范围内。L4 级别的契约涵盖了[工具复用](../../04-contracts/zh-Hans/execution.md)、[检出目录访问权限](../../04-contracts/zh-Hans/checkout-access.md)、[项目总表评估](../../04-contracts/zh-Hans/catalog-evaluation.md)、[项目检查](../../04-contracts/zh-Hans/project-inspection.md)以及[命令执行结果](../../04-contracts/zh-Hans/command-results.md)等方面。L5 级别的[协议](../../02-architecture/zh-Hans/command-protocol.md)将这些契约整合为一次完整的调用流程，其[交互检查](../../06-acceptance/zh-Hans/verification/README.md#command-protocol)基于[结果检查](../../06-acceptance/zh-Hans/verification/README.md#command-results)来执行。L6 级别的[设计](../../05-design/zh-Hans/first-version.md)将上述协议具体映射到 C# 项目、数据及操作流程中，而[独立的读取器与进程检测机制](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#file-format-parsers)则为该设计提供了数据支持。表格中将每项保证措施与相应的测试案例进行了对应关联，更多关于测试套件及平台限制的信息，请参阅[测试指南](../../06-acceptance/zh-Hans/tests/README.md)。验收流程中也包含人工检查环节。

| L1 保证 | 行为证据 | 实施与回归分析 | 验收场景 |
| --- | --- | --- | --- |
| [ENG-001 · 背景信息](../../03-requirements/zh-Hans/first-version.md#eng-001) | [路径边界与指导规则](../../06-acceptance/zh-Hans/verification/README.md#path-queries)、[案例冲突处理](../../06-acceptance/zh-Hans/verification/README.md#case-collisions)、[项目总表一致性](../../06-acceptance/zh-Hans/verification/README.md#catalog-boundaries)以及[本地解决方案](../../06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) | [`ReadLocal`](../../../src/Checkout.cs) 指向 [`Ownership.Context`](../../../src/Ownership.cs)。[`InvalidNestedOwnerNeverFallsBackToTheParent`](../../../tests/Eng.Tests/BoundaryTests.cs) 检查具有无效组件组成员资格的子项。 | [文件系统观测结果](../../06-acceptance/zh-Hans/first-version.md#path-boundaries)、[已安装版本及输出信息](../../06-acceptance/zh-Hans/first-version.md#eng-001) |
| [ENG-002 · 项目总表验证](../../03-requirements/zh-Hans/first-version.md#eng-002) | [测试地点](../../06-acceptance/zh-Hans/verification/README.md#test-locations)、[候选版本证据](../../06-acceptance/zh-Hans/verification/README.md#candidate-evidence)、[项目枚举列表](../../06-acceptance/zh-Hans/verification/README.md#checkout-inventory)、[发现结果](../../06-acceptance/zh-Hans/verification/README.md#declaration-discovery)以及[验证结论](../../06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) | [`ReadInventoryAsync`](../../../src/Checkout.cs) → [`Ownership.Verify`](../../../src/Ownership.cs)。[`test_partial_inventory`](../../../tests/test_eng_cli.py) 检查一次不完整的扫描。 | [对真实文件进行分类](../../06-acceptance/zh-Hans/first-version.md#candidate-evidence)，[处理注册并报告问题](../../06-acceptance/zh-Hans/first-version.md#eng-002) |
| [ENG-003 · 已安装的工具](../../03-requirements/zh-Hans/first-version.md#eng-003) | [包与启动器的观测结果](../../06-acceptance/zh-Hans/verification/README.md#execution-probe) | [工具包](../../../src/eng.csproj) → [`Program.Main`](../../../src/Program.cs)。[`test_installed_eng`](../../../tests/test_eng_delivery.py) 在相同输入下比较两种安装。 | 在某个版本中[使用打包好的 CLI](../../06-acceptance/zh-Hans/first-version.md#eng-003) |
| [ENG-004 · 仓库执行](../../03-requirements/zh-Hans/first-version.md#eng-004) | [工具与检出目录选择集](../../06-acceptance/zh-Hans/verification/README.md#checkout-execution)以及[执行探针](../../06-acceptance/zh-Hans/verification/README.md#execution-probe) | [调用方选择集](../../04-contracts/zh-Hans/execution.md#repository-checks) → [`Program.RunAsync`](../../../src/Program.cs)。[`test_installed_eng`](../../../tests/test_eng_delivery.py) 在提交和工作树之间复用同一个可执行文件。 | [检查重用与失败](../../06-acceptance/zh-Hans/first-version.md#eng-004)，包括调用方如何建立匹配 |
| [ENG-005 · 已验证的作用域](../../03-requirements/zh-Hans/scopes.md#eng-005) | [作用域投影](../../06-acceptance/zh-Hans/verification/README.md#verified-scope-view) | [`Ownership.VerifiedScopes`](../../../src/Ownership.cs) → [`test_scope_view`](../../../tests/test_eng_cli.py) 对比符合条件的测试套件与被抑制的结果。 | [检查直接和共享的测试套件](../../06-acceptance/zh-Hans/scopes.md#eng-005) |
| [ENG-006 · 作用域导航](../../03-requirements/zh-Hans/scopes.md#eng-006) | [作用域树](../../06-acceptance/zh-Hans/verification/README.md#scope-tree) | [`Registrations.Parents`](../../../src/Registration.cs) → [`Ownership.VerifiedScopes`](../../../src/Ownership.cs)。[`test_scope_tree`](../../../tests/test_scope_tree.py) 比较相互独立的链接。 | [检查导航功能及项目角色设置](../../06-acceptance/zh-Hans/scopes.md#eng-006) |
| [ENG-007 · 安置位置](../../03-requirements/zh-Hans/layout.md#eng-007) | [仓库部署模型](../../../../../repo/specs/PhysicalLayout.tla) | [`Topology`](../../../src/Topology.cs) → [`test_layout_oracle`](../../../tests/test_layout.py) | [检查仓库资产及子槽位情况](../../06-acceptance/zh-Hans/layout.md#eng-007) |
| [ENG-008 · 追溯](../../03-requirements/zh-Hans/trace.md#eng-008) | [受限追溯判定器](../../06-acceptance/zh-Hans/verification/README.md#trace-qualification) | [Traceability.Resolve](../../../src/Traceability.cs) → [真实 CLI](../../../tests/test_trace.py) | [跨责任主体的决策与链接](../../06-acceptance/zh-Hans/trace.md#eng-008) |
| [ENG-009 · 规划编制](../../03-requirements/zh-Hans/planning.md#eng-009) | [变更影响与完整选择集](../../06-acceptance/zh-Hans/verification/README.md#impact-and-planning) | [Impact.Analyze](../../../src/Impact.cs) → [CLI 对比](../../../tests/test_impact.py) | [先前的作用域与当前的作用域](../../06-acceptance/zh-Hans/planning.md#eng-009) |
| [ENG-010 · Pytest](../../03-requirements/zh-Hans/pytest.md#eng-010) | [工作进程批次](../../06-acceptance/zh-Hans/verification/README.md#worker-batches) | [监督机制](../../05-design/zh-Hans/pytest.md) → [原生对比](../../../tests/test_execution.py) | [会话结束](../../06-acceptance/zh-Hans/pytest.md#eng-010) |
| [ENG-011 · Node](../../03-requirements/zh-Hans/node.md#eng-011) | [成员步骤](../../06-acceptance/zh-Hans/verification/README.md#node-steps) | [监督机制](../../05-design/zh-Hans/node.md) → [流程对比](../../../tests/test_node_execution.py) | [运行时与输出结果](../../06-acceptance/zh-Hans/node.md#eng-011) |
| [ENG-012 · .NET](../../03-requirements/zh-Hans/dotnet.md#eng-012) | [测试目标](../../06-acceptance/zh-Hans/verification/README.md#dotnet-targets) | [监督机制](../../05-design/zh-Hans/dotnet.md) → [流程对比](../../../tests/test_dotnet_execution.py) | [内层构建与 TRX](../../06-acceptance/zh-Hans/dotnet.md#eng-012) |
| [ENG-013 · 评估](../../03-requirements/zh-Hans/assessment.md#eng-013) | [执行尝试裁决](../../06-acceptance/zh-Hans/verification/README.md#assessment) | [决策](../../05-design/zh-Hans/assessment.md) → [用例与流程探针](../../../tests/test_assessment.py) | [完整证据](../../06-acceptance/zh-Hans/assessment.md#eng-013) |
| [ENG-014 · 模型注册](../../03-requirements/zh-Hans/pytest.md#eng-014) | [网关](../../06-acceptance/zh-Hans/verification/README.md#model-enrollment) | [准入](../../05-design/zh-Hans/pytest.md#admission-refinement) → [执行指令](../../../tests/test_enrollment.py) | [授权](../../06-acceptance/zh-Hans/pytest.md#eng-014) |
| [ENG-015 · 智能体状态](../../03-requirements/zh-Hans/completion.md#eng-015) | [当前证据](../../06-acceptance/zh-Hans/verification/README.md#completion-feedback) | [相关性](../../05-design/zh-Hans/completion.md) → [CLI 探针](../../../tests/test_completion.py) | [完成反馈](../../06-acceptance/zh-Hans/completion.md#eng-015) |
| [ENG-016 · Ruby](../../03-requirements/zh-Hans/ruby.md#eng-016) | [测试套件](../../../specs/RubySuite.tla) | [执行](../../../src/RubyExecution.cs) → [原生观测](../../../tests/test_ruby_execution.py) | [出席与关闭](../../06-acceptance/zh-Hans/ruby.md#eng-016) |
| [ENG-017 · 第二批测试任务](../../03-requirements/zh-Hans/pytest.md#eng-017) | [这两对](../../06-acceptance/zh-Hans/verification/README.md#second-wave) | [Join](../../05-design/zh-Hans/pytest.md#second-wave) → [工作进程](../../../tests/test_companion.py) 与 [裁决比较](../../../tests/test_companion_verdict.py) | [独立完成](../../06-acceptance/zh-Hans/pytest.md#eng-017) |
| [ENG-018 · 本地文档翻译](../../03-requirements/zh-Hans/translation.md#eng-018) | [映射](../../04-contracts/zh-Hans/translation.md#mapping) | [RunAsync](../../../src/Translation.cs) → [test_local_translation](../../../tests/test_translation.py) | [翻译检查](../../06-acceptance/zh-Hans/translation.md#eng-018) |
