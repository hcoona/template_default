# 文档指南

> [中文目录](index.md) · [原文](../../README.md) · 简体中文机器译本，请以原文为准。

| 任务 | 从这里开始 |
| --- | --- |
| 离线阅读文档或预览改动 | [构建中英文网站](../../04-contracts/zh-Hans/documentation-site.md#local-use) |
| 无需安装即可运行 eng | [从检出目录运行](../../04-contracts/zh-Hans/bootstrap.md)与[故障排查](../../07-operations/zh-Hans/bootstrap.md) |
| 添加工程能力或修改运行器 | [职责划分](../../02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)、[CLI 设计](../../../../scopes/eng/docs/02-architecture/zh-Hans/platform.md)与[审计案例](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md) |
| 说明变更内容并制定完整的验证计划 | [影响分析与规划](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)和[原生任务展开](../../05-design/zh-Hans/planning.md) |
| 查找文件涉及的决策与承诺，或检查完整链路 | [追溯查询](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)和 [CI 实际验证的内容](../../05-design/zh-Hans/ci.md#case-evidence) |
| 应用架构决策 | [现行规则与检查](../../02-architecture/zh-Hans/adr/README.md#index)和[如何延续约束](document-governance.md#constraints-for-accepted-decisions) |
| 添加或移动 .NET 项目，或更改构建默认设置 | [MSBuild 的导入和覆盖边界](../../02-architecture/zh-Hans/repository-layout.md#msbuild-imports) |
| 再次提问前查阅已有决策 | [决策查找](document-governance.md#before-asking-for-a-decision)与[验证评审边界](../../02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md) |
| 了解最初的目标和约束条件 | [初步构想](sources/2026-12-14_01_initial-idea.md)与[工具选择](sources/2026-12-14_02_initial-tools-choices.md) |
| 保留原始资料或修改现行规则 | [文档治理](document-governance.md) |
| 确认谁能修改输入，以及 PR 所需的证据 | [输入保护](../../03-requirements/zh-Hans/original-inputs.md)与[验收用例](../../06-acceptance/zh-Hans/original-inputs.md) |
| 从人类输入开始，跟踪一项变更直至验收 | [开发工作流程](traceability.md#from-intent-to-acceptance)以及[eng 示例](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md) |
| 确定哪些约束应写入指令、技能、检查或评审流程 | [规则应归入何处](repository-checks.md#where-a-rule-belongs) |
| 检查文件与提交信息 | [仓库检查](repository-checks.md) |
| 判断 CI 结果是否覆盖当前候选版本 | [拟定的 CI 基线](../../03-requirements/zh-Hans/ci.md)及[验收标准](../../06-acceptance/zh-Hans/ci.md) |
| 确认主张的出处或核查证据 | [可追溯性](traceability.md)，包括[人机对话示例](traceability.md#a-mixed-conversation) |
| 添加、定位或移动作用域 | [物理布局](../../02-architecture/zh-Hans/repository-layout.md#physical-layout)、[决策](../../02-architecture/zh-Hans/adr/0015-use-recursive-scope-slots.md)以及[切换检查](../../06-acceptance/zh-Hans/layout.md#layout-001) |
| 查找保证的责任主体、上层作用域及相关方 | [工程作用域](../../02-architecture/zh-Hans/engineering-scopes.md)与[经过验证的导航机制](../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md#navigation) |
| 识别组件或确定适用的使用方承诺 | [组件分类](component-classification.md) |
| 定义联合保证，同时保持参与方的归属关系不变 | [联合契约](../../03-requirements/zh-Hans/joint-contracts.md#joint-001) 和 [注册](../../02-architecture/zh-Hans/repository-layout.md#registration) |
| 评审共享需求、模型及测试的归属关系 | [组件组](../../03-requirements/zh-Hans/groups.md)、[验收场景](../../06-acceptance/zh-Hans/groups.md)和[验证覆盖范围](../../06-acceptance/zh-Hans/verification/README.md) |
| 开发或修改某个组件 | [保证与使用方检查](../../02-architecture/zh-Hans/repository-layout.md#developing-a-component)和[验收索引](../../02-architecture/zh-Hans/documentation-layout.md#acceptance-index) |
| 将项目注册到责任主体名下 | [仓库布局](../../02-architecture/zh-Hans/repository-layout.md#registration)与[目录清单](../../../repoCatalog.pkl) |
| 检查 pytest 工作进程是否完成 | [执行情况与证据](../../05-design/zh-Hans/pytest.md)以及[执行尝试记录](../../05-design/zh-Hans/ci.md#case-evidence) |
| 检查 pnpm 执行步骤或失败的 Vitest 断言 | [Node 的执行过程与诊断信息](../../05-design/zh-Hans/node.md) |
| 核实 RSpec 用例是否实际执行 | [Ruby 证据](../../05-design/zh-Hans/ruby.md)和[原生工具前提条件](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems) |
| 将 .NET 测试结果与对应的内部构建匹配 | [目标选择与交接](../../05-design/zh-Hans/dotnet.md) |
| 检查智能体停止前尚未完成的工作 | [本地状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md) 与 [生命周期事件](../../04-contracts/zh-Hans/agent-feedback.md) |
| 判断整个作业是否通过 | [自动评估](../../05-design/zh-Hans/assessment.md)和[证据顺序](../../../../scopes/eng/docs/04-contracts/zh-Hans/assessment.md) |
| 放置代码、测试用例、规格说明或相关文档 | [架构](../../02-architecture/zh-Hans/README.md) |
| 查阅或提出设计方案 | [架构决策记录](../../02-architecture/zh-Hans/adr/README.md) |

## 仓库级保证

- repository: [CI-001](../../06-acceptance/zh-Hans/ci.md#ci-001) — [test_missing_test_root_with_two_passing_suites](../../../tests/test_ci.py)
- repository: [CI-002](../../06-acceptance/zh-Hans/ci.md#ci-002) — [test_attempt_evidence_is_fresh](../../../tests/test_ci.py)
- repository: [CI-003](../../06-acceptance/zh-Hans/ci.md#ci-003) — [test_coverage](../../../tests/test_ci.py)
- repository: [DEV-001](../../06-acceptance/zh-Hans/development.md#dev-001) — [test_incomplete_guarantee](../../../tests/test_acceptance.py)
- repository: [DEV-002](../../06-acceptance/zh-Hans/development.md#dev-002) — [test_decision_constraints](../../../tests/test_scripts.py)
- repository: [GROUP-001](../../06-acceptance/zh-Hans/groups.md#group-001) — [test_component_and_group_registrations](../../../tests/test_catalog.py)
- repository: [GROUP-002](../../06-acceptance/zh-Hans/groups.md#group-002) — 人工检查 · 遵循参与者的意愿并尊重共同拥有的财产权
- repository: [GROUP-003](../../06-acceptance/zh-Hans/groups.md#group-003) — 人工检查 · 将保证与实际参与人员的情况进行对比
- repository: [GROUP-004](../../06-acceptance/zh-Hans/groups.md#group-004) — [test_nested_owner_inside_suite_expands_pytest_collection](../../../tests/test_component_layout.py)
- repository: [GROUP-005](../../06-acceptance/zh-Hans/groups.md#group-005) — [test_component_and_group_registrations](../../../tests/test_catalog.py)
- repository: [INPUT-001](../../06-acceptance/zh-Hans/original-inputs.md#input-001) — [test_whole_codex_patch](../../../tests/test_protect_inputs.py)
- repository: [INPUT-002](../../06-acceptance/zh-Hans/original-inputs.md#input-002) — 人工检查 · 检查完整差异对比中两侧的原始内容
- repository: [INPUT-003](../../06-acceptance/zh-Hans/original-inputs.md#input-003) — 人工检查 · 独立评审以及维护者的必要确认
- repository: [INPUT-004](../../06-acceptance/zh-Hans/original-inputs.md#input-004) — 人工检查 · 在依赖某次评审之前，先确认该修订版本是否已经正式生效。
- repository: [INPUT-005](../../06-acceptance/zh-Hans/original-inputs.md#input-005) — [test_preserve_selection_and_reject_overwrite](../../../tests/test_protect_inputs.py)
- repository: [JOINT-001](../../06-acceptance/zh-Hans/joint-contracts.md#joint-001) — [test_joint_contract_registration](../../../tests/test_catalog.py)
- repository: [LAYOUT-001](../../06-acceptance/zh-Hans/layout.md#layout-001) — [test_checkout_layout](../../../tests/test_layout.py)
- repository: [PLATFORM-001](../../06-acceptance/zh-Hans/engineering-platform.md#platform-001) — [test_script_command_boundary](../../../tests/test_scripts.py)
- repository: [PLATFORM-002](../../06-acceptance/zh-Hans/engineering-platform.md#platform-002) — [test_checkout_bootstrap](../../../tests/test_bootstrap.py)
- repository: [PLATFORM-003](../../06-acceptance/zh-Hans/engineering-platform.md#platform-003) — [test_trace_evidence](../../../tests/test_trace_evidence.py)
- repository: [PLATFORM-004](../../06-acceptance/zh-Hans/engineering-platform.md#platform-004) — [test_plan_oracle](../../../tests/test_selection.py)
- repository: [PLATFORM-005](../../06-acceptance/zh-Hans/engineering-platform.md#platform-005) — [test_receipt_oracle](../../../tests/test_worker_handoff.py)
- repository: [PLATFORM-006](../../06-acceptance/zh-Hans/engineering-platform.md#platform-006) — [test_node_delivery_oracle](../../../tests/test_node_delivery.py)
- repository: [PLATFORM-007](../../06-acceptance/zh-Hans/engineering-platform.md#platform-007) — [test_diagnostic_projection](../../../tests/test_node_delivery.py)
- repository: [PLATFORM-008](../../06-acceptance/zh-Hans/engineering-platform.md#platform-008) — [test_dotnet_delivery_oracle](../../../tests/test_dotnet_delivery.py)
- repository: [PLATFORM-009](../../06-acceptance/zh-Hans/engineering-platform.md#platform-009) — [test_handoff_oracle](../../../tests/test_assessment_handoff.py)
- repository: [PLATFORM-010](../../06-acceptance/zh-Hans/engineering-platform.md#platform-010) — [test_model_assignment](../../../tests/test_model_assignment.py)
- repository: [PLATFORM-011](../../06-acceptance/zh-Hans/engineering-platform.md#platform-011) — [test_feedback_oracle](../../../tests/test_agent_feedback.py)
- repository: [PLATFORM-012](../../06-acceptance/zh-Hans/engineering-platform.md#platform-012) — [test_configuration_binding](../../../tests/test_tlc_inputs.py)
- repository: [PLATFORM-013](../../06-acceptance/zh-Hans/engineering-platform.md#platform-013) — [test_window_oracle](../../../tests/test_native_window.py)
- repository: [PLATFORM-014](../../06-acceptance/zh-Hans/engineering-platform.md#platform-014) — [test_ruby_delivery](../../../tests/test_ruby.py)
- repository: [SITE-001](../../06-acceptance/zh-Hans/documentation-site.md#site-001) — [test_documentation_site](../../../tests/test_documentation_site.py)
