# 工程命令行工具

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../README.md) · 简体中文机器译本，请以原文为准。

在具有[相应安装环境或构建配置](../../04-contracts/zh-Hans/execution.md)的 Git 工作树中，使用 Git 以及位于搜索路径中的检出目录 Pkl CLI 来运行这些命令。

```sh
eng context scopes/review-adr/tests/test_install.py
eng verify catalog
eng verify layout
```

如果没有找到匹配项，请使用[检出目录启动器](../../../../../repo/docs/04-contracts/zh-Hans/bootstrap.md)。例如，运行 `mise run --quiet --raw eng -- verify layout` 命令。

第一个示例用于确定测试的负责主体、对应的测试套件以及相关指导信息。第二个示例用于检查注册情况；第三个示例则用于验证[物理布局](../../04-contracts/zh-Hans/layout.md)，并返回经过验证的作用域信息。每个示例都会返回一个[JSON 格式的结果](../../04-contracts/zh-Hans/command-results.md)。即使退出代码不为零，这些结果仍然可能包含有用的信息。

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

如需查看[经过验证的作用域信息](../../04-contracts/zh-Hans/scopes.md)，请使用 `eng verify catalog --include-scopes` 命令。当前功能与计划中的功能的边界信息，请参阅[CLI 设计文档](../../02-architecture/zh-Hans/platform.md)。

对于需要执行可信检出目录操作的场景，可以运行 `eng trace repo/tests/test_apm.py` 来查看某个验证依据背后所涉及的各项共享义务；或者运行 `eng verify trace` 来检查所有的决策内容及映射关系。这些命令都会使用检出目录对应的 Python 解析工具。详情请参阅 [契约文件](../../04-contracts/zh-Hans/trace.md) 和 [细化规则](../../05-design/zh-Hans/trace.md)。

对于当前的修改，可以使用 `eng impact --base HEAD` 命令；若需包含完整的发现过程，可使用 `eng plan --base HEAD` 命令。在解读缺少历史对比数据的情况时，请先阅读[相关限制及前置选项说明](../../04-contracts/zh-Hans/planning.md)。

对于 pytest 而言，应使用[作业驱动程序](../../../../../repo/docs/05-design/zh-Hans/pytest.md)。该程序会将已选中的项目发送出去，由[pytest 执行相关操作](../../04-contracts/zh-Hans/pytest.md)。这一过程并不会对目录清单进行评估，也不会决定整个作业的最终结果。

对于已配置好的 pnpm 工作区而言，[Node 驱动程序](../../../../../repo/docs/05-design/zh-Hans/node.md)会针对每个选定的成员命令使用[execute node](../../04-contracts/zh-Hans/node.md)功能来执行这些命令。

对于已注册的[Ruby gem 包](../../../../../repo/docs/06-acceptance/zh-Hans/tests/README.md#ruby-gems)来说，[作业](../../../../../repo/docs/05-design/zh-Hans/ruby.md)会使用[执行 Ruby 代码](../../04-contracts/zh-Hans/ruby.md)作为预选的 RSpec 测试套件。

[.NET 驱动程序](../../../../../repo/docs/05-design/zh-Hans/dotnet.md)会使用[execute dotnet](../../04-contracts/zh-Hans/dotnet.md)来处理被检测到的测试程序集。

[eng assess](../../04-contracts/zh-Hans/assessment.md)实际上定义了整个作业的决策边界，而非用于认可旧报告或启动测试的依据。

交还工作前，运行 [eng agent status --base REV](../../04-contracts/zh-Hans/completion.md)。[生命周期绑定](../../../../../repo/docs/04-contracts/zh-Hans/agent-feedback.md)是可选项，使用宿主原生的 JSON 格式，无法代替验证。

<a name="intent-and-constraints"></a>

## 意图与约束

[初步构想，第一轮](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)中的第 1 项至第 2 项要求开发一种可安装的工具，该工具应具备自身的需求定义及可追溯的验证机制。根据[双方达成的作用域约定](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md#cli-review)，这种工具应为基于 .NET 11 平台的 C# 实现，具备上下文查找及检出目录验证功能。`eng context` 命令和 `eng verify catalog` 命令会分别调用[注册的责任主体](../../../../../repo/docs/02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md#decision)、[联合契约](../../../../../repo/docs/02-architecture/zh-Hans/adr/0013-separate-joint-contracts-from-groups.md#decision)以及[本地测试机制](../../../../../repo/docs/02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md#decision)来完成相应的操作。

所有命令均适用[职责划分](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#where-a-rule-belongs)原则。在[工作流程导出结果](../../../../../repo/docs/01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)中，最终助手回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 中的 4.3 节和 6.2 节建议通过路径来查找适用的指导原则。[嵌套归属关系](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-004)与[规则继承机制](../../../../../repo/docs/01-governance/zh-Hans/document-governance.md#scope-and-inheritance)在此情况下同样适用。同一辅助响应中的第 6.2 节和第 6.3 节提供了智能体的 JSON 示例及结构化诊断信息。有关第一个版本的详细信息，请参阅[结果格式](../../04-contracts/zh-Hans/command-results.md)和[路径规范](../../03-requirements/zh-Hans/first-version.md#path-boundaries)。

智能体关于 2026-12-16 日归属关系评审的总结：维护者接受了相关本地环境设置，但未进行全面的检出目录验证；同时，维护者也同意为[不区分大小写的检查](../../../../../repo/docs/01-governance/zh-Hans/component-classification.md#reviewing-an-identity)使用单独的比较键。普通文件的路径保持不变，评审人员需对测试套件的用途及放置位置进行评估。该工具仍会检查项目的注册情况以及是否明确声明了测试项目。维护者认可使用测试输入模板，同时认为有效的[APM 锁文件](../../../../../apm.lock.yaml)是进行部署的权威依据。所有命令都会通过路径和摘要来匹配相应的文件副本，而 APM 则会验证部署操作的归属关系。

[注册需求](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-005)适用于所有项目。在[订单示例](../../../../../repo/docs/06-acceptance/zh-Hans/groups.md#project-registrations)中，各个测试套件及其共享库都会引用相同的组件 ID。决定哪些项目需要被作为测试对象来运行，并不在这些命令的覆盖范围内。

[ADR-0010](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision) 规定，所选出的检出目录将对目录清单以及读者的使用规则具有权威性。

2026-12-16 执行评审的智能体总结：维护者希望在整个提交过程中持续使用已安装的 `eng`，仅在需要时才进行构建或重新安装。[ENG-004](../../03-requirements/zh-Hans/first-version.md#eng-004)明确了对该工具本身的修改与对其所读取文件进行的修改之间的区别。

关于 2026-12-17 这次评审的智能体总结：维护者认为，在条件允许的情况下，每个生态系统应优先使用自身的接口来解析清单文件和锁定文件。详情请参见[读者选择指南](../../05-design/zh-Hans/first-version.md#choosing-a-manifest-or-lockfile-reader)。

<a name="current-work"></a>

## 当前工作

[开发工作流程](../../../../../repo/docs/01-governance/zh-Hans/traceability.md#from-intent-to-acceptance)始于上述需求与约束条件（L0 阶段）。[逻辑架构](../../02-architecture/zh-Hans/ownership.md)（L3 阶段）将后续的[需求](../../03-requirements/zh-Hans/first-version.md)及行为检查要求映射到各命令的具体职责中。L4 契约涵盖了[工具重用](../../04-contracts/zh-Hans/execution.md)、[检出目录访问](../../04-contracts/zh-Hans/checkout-access.md)、[目录清单评估](../../04-contracts/zh-Hans/catalog-evaluation.md)、[项目检查](../../04-contracts/zh-Hans/project-inspection.md)以及[命令执行结果](../../04-contracts/zh-Hans/command-results.md)等方面。而[L5 协议](../../02-architecture/zh-Hans/command-protocol.md)则将这些契约整合在一起，形成一次完整的调用流程。其[交互检查](../../06-acceptance/zh-Hans/verification/README.md#command-protocol)是以[结果验证](../../06-acceptance/zh-Hans/verification/README.md#command-results)为基础进行的。[L6 设计](../../05-design/zh-Hans/first-version.md)将该协议映射到了 C# 项目、数据及操作流程中。其[独立的读取器与进程检测机制](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#file-format-parsers)为该设计提供了有力支持。表格中将每一项保证措施与相应的测试用例进行了对应关联；如需了解更全面的测试套件及平台限制信息，请参阅[测试指南](../../06-acceptance/zh-Hans/tests/README.md)。验收流程中也包含了人工检查环节。

| L1 保证 | 行为证据 | 实现与回归测试 | 验收场景 |
| --- | --- | --- | --- |
| [ENG-001 · 背景信息](../../03-requirements/zh-Hans/first-version.md#eng-001) | [路径边界与引导规则](../../06-acceptance/zh-Hans/verification/README.md#path-queries)、[案例冲突问题](../../06-acceptance/zh-Hans/verification/README.md#case-collisions)、[目录清单的一致性](../../06-acceptance/zh-Hans/verification/README.md#catalog-boundaries)以及[局部解决方案](../../06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) | [`ReadLocal`](../../../src/Checkout.cs) → [`Ownership.Context`](../../../src/Ownership.cs)。[`InvalidNestedOwnerNeverFallsBackToTheParent`](../../../tests/Eng.Tests/BoundaryTests.cs) 会检查那些所属组件组无效的子节点。 | [文件系统观测结果](../../06-acceptance/zh-Hans/first-version.md#path-boundaries)、[已安装的程序副本及命令执行输出](../../06-acceptance/zh-Hans/first-version.md#eng-001) |
| [ENG-002 · 目录清单的验证](../../03-requirements/zh-Hans/first-version.md#eng-002) | [测试地点](../../06-acceptance/zh-Hans/verification/README.md#test-locations)、[候选版本的证据](../../06-acceptance/zh-Hans/verification/README.md#candidate-evidence)、[清单情况](../../06-acceptance/zh-Hans/verification/README.md#checkout-inventory)、[发现结果](../../06-acceptance/zh-Hans/verification/README.md#declaration-discovery)以及[验证结论](../../06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) | [`ReadInventoryAsync`](../../../src/Checkout.cs) → [`Ownership.Verify`](../../../src/Ownership.cs)。[`test_partial_inventory`](../../../tests/test_eng_cli.py)用于检查未完成的扫描结果。 | [对真实文件进行分类](../../06-acceptance/zh-Hans/first-version.md#candidate-evidence)，[处理注册相关问题并报告异常情况](../../06-acceptance/zh-Hans/first-version.md#eng-002) |
| [ENG-003 · 已安装的工具](../../03-requirements/zh-Hans/first-version.md#eng-003) | [软件包及启动程序的观测结果](../../06-acceptance/zh-Hans/verification/README.md#execution-probe) | [工具包](../../../src/eng.csproj) → [`Program.Main`](../../../src/Program.cs)。[`test_installed_eng`](../../../tests/test_eng_delivery.py)会在相同的输入条件下比较这两种安装版本之间的差异。 | 某个版本中的 [使用打包好的 CLI 进行操作](../../06-acceptance/zh-Hans/first-version.md#eng-003) |
| [ENG-004 · 仓库执行过程](../../03-requirements/zh-Hans/first-version.md#eng-004) | [工具与检出目录的选择](../../06-acceptance/zh-Hans/verification/README.md#checkout-execution)以及[执行探针](../../06-acceptance/zh-Hans/verification/README.md#execution-probe) | [调用方选择](../../04-contracts/zh-Hans/execution.md#repository-checks) → [`Program.RunAsync`](../../../src/Program.cs)。[`test_installed_eng`](../../../tests/test_eng_delivery.py) 在不同的提交以及不同的工作树中重用了同一个可执行文件。 | [检查重用情况以及可能出现的故障](../../06-acceptance/zh-Hans/first-version.md#eng-004)，包括调用方是如何完成匹配操作的 |
| [ENG-005 · 经过验证的作用域](../../03-requirements/zh-Hans/scopes.md#eng-005) | [作用域投影](../../06-acceptance/zh-Hans/verification/README.md#verified-scope-view) | [`Ownership.VerifiedScopes`](../../../src/Ownership.cs) → [`test_scope_view`](../../../tests/test_eng_cli.py) 用于比较符合条件的测试套件与被抑制的结果。 | [检查直接使用的测试套件以及共享的测试套件](../../06-acceptance/zh-Hans/scopes.md#eng-005) |
| [ENG-006 · 作用域导航](../../03-requirements/zh-Hans/scopes.md#eng-006) | [作用域树](../../06-acceptance/zh-Hans/verification/README.md#scope-tree) | [`Registrations.Parents`](../../../src/Registration.cs) → [`Ownership.VerifiedScopes`](../../../src/Ownership.cs)。[`test_scope_tree`](../../../tests/test_scope_tree.py)用于比较相互独立的链接。 | [检查导航结构及项目角色分配情况](../../06-acceptance/zh-Hans/scopes.md#eng-006) |
| [ENG-007 · 安置方案](../../03-requirements/zh-Hans/layout.md#eng-007) | [仓库布局模型](../../../../../repo/specs/PhysicalLayout.tla) | [`Topology`](../../../src/Topology.cs) → [`test_layout_oracle`](../../../tests/test_layout.py) | [检查仓库中的资源及子槽位情况](../../06-acceptance/zh-Hans/layout.md#eng-007) |
| [ENG-008 · 跟踪记录](../../03-requirements/zh-Hans/trace.md#eng-008) | [有范围限制的判定器](../../06-acceptance/zh-Hans/verification/README.md#trace-qualification) | [Traceability.Resolve](../../../src/Traceability.cs) → [实际 CLI](../../../tests/test_trace.py) | [跨责任主体决策与协作机制](../../06-acceptance/zh-Hans/trace.md#eng-008) |
| [ENG-009 · 规划](../../03-requirements/zh-Hans/planning.md#eng-009) | [变更影响分析及全面选型](../../06-acceptance/zh-Hans/verification/README.md#impact-and-planning) | [Impact.Analyze](../../../src/Impact.cs) → [CLI 对比](../../../tests/test_impact.py) | [之前的作用域与当前的作用域](../../06-acceptance/zh-Hans/planning.md#eng-009) |
| [ENG-010 · pytest](../../03-requirements/zh-Hans/pytest.md#eng-010) | [工作进程批次](../../06-acceptance/zh-Hans/verification/README.md#worker-batches) | [监督](../../05-design/zh-Hans/pytest.md) → [原生对比](../../../tests/test_execution.py) | [会议结束](../../06-acceptance/zh-Hans/pytest.md#eng-010) |
| [ENG-011 · Node](../../03-requirements/zh-Hans/node.md#eng-011) | [成员步骤](../../06-acceptance/zh-Hans/verification/README.md#node-steps) | [监督机制](../../05-design/zh-Hans/node.md) → [流程对比](../../../tests/test_node_execution.py) | [运行时与输出结果](../../06-acceptance/zh-Hans/node.md#eng-011) |
| [ENG-012 · .NET](../../03-requirements/zh-Hans/dotnet.md#eng-012) | [测试目标](../../06-acceptance/zh-Hans/verification/README.md#dotnet-targets) | [监督机制](../../05-design/zh-Hans/dotnet.md) → [流程对比](../../../tests/test_dotnet_execution.py) | [内部构建与 TRX](../../06-acceptance/zh-Hans/dotnet.md#eng-012) |
| [ENG-013 · 评估](../../03-requirements/zh-Hans/assessment.md#eng-013) | [执行尝试结果](../../06-acceptance/zh-Hans/verification/README.md#assessment) | [Decision](../../05-design/zh-Hans/assessment.md) → [用例与进程探针](../../../tests/test_assessment.py) | [确凿的证据](../../06-acceptance/zh-Hans/assessment.md#eng-013) |
| [ENG-014 · 模型注册](../../03-requirements/zh-Hans/pytest.md#eng-014) | [准入条件](../../06-acceptance/zh-Hans/verification/README.md#model-enrollment) | [Admission](../../05-design/zh-Hans/pytest.md#admission-refinement) → [orders](../../../tests/test_enrollment.py) | [授权](../../06-acceptance/zh-Hans/pytest.md#eng-014) |
| [ENG-015 · 智能体状态](../../03-requirements/zh-Hans/completion.md#eng-015) | [现有的证据](../../06-acceptance/zh-Hans/verification/README.md#completion-feedback) | [关联关系](../../05-design/zh-Hans/completion.md) → [CLI 探针](../../../tests/test_completion.py) | [完成反馈](../../06-acceptance/zh-Hans/completion.md#eng-015) |
| [ENG-016 · Ruby](../../03-requirements/zh-Hans/ruby.md#eng-016) | [测试套件](../../../specs/RubySuite.tla) | [执行过程](../../../src/RubyExecution.cs) → [原生观测结果](../../../tests/test_ruby_execution.py) | [出席情况与会议结束](../../06-acceptance/zh-Hans/ruby.md#eng-016) |
| [ENG-017 · 第二波攻势](../../03-requirements/zh-Hans/pytest.md#eng-017) | [这两对](../../06-acceptance/zh-Hans/verification/README.md#second-wave) | [加入](../../05-design/zh-Hans/pytest.md#second-wave) → [工作进程](../../../tests/test_companion.py)以及[结果对比](../../../tests/test_companion_verdict.py) | [分别完成](../../06-acceptance/zh-Hans/pytest.md#eng-017) |
