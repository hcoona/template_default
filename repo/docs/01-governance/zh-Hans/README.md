# 文档指南

> [中文目录](index.md) · [原文](../../README.md) · [术语表](glossary.md) · 简体中文机器译本，请以原文为准。

| 任务 | 从这里开始 |
| --- | --- |
| 离线阅读文档或预览修改内容 | [构建双语网站](../../04-contracts/zh-Hans/documentation-site.md#local-use) |
| 无需安装即可运行 eng | [检出任务](../../04-contracts/zh-Hans/bootstrap.md)与[故障排除](../../07-operations/zh-Hans/bootstrap.md) |
| 添加工程能力或更换运行器 | [谁来决定什么](../../02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)、[CLI 设计](../../../../scopes/eng/docs/02-architecture/zh-Hans/platform.md)以及[审计用例](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md) |
| 说明变更并制定完整验证计划 | [影响与规划](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)以及[原生扩展](../../05-design/zh-Hans/planning.md) |
| 查找文件决策与承诺，或检查完整追溯链 | [追溯查询](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)与[CI 实际验证内容](../../05-design/zh-Hans/ci.md#case-evidence) |
| 应用架构决策 | [现行规则和检查](../../02-architecture/zh-Hans/adr/README.md#index) 和 [如何传递约束](document-governance.md#constraints-for-accepted-decisions) |
| 添加或移动 .NET 项目，或更改构建默认设置 | [MSBuild 导入与覆盖配置边界](../../02-architecture/zh-Hans/repository-layout.md#msbuild-imports) |
| 再次提出请求前，先检查之前的决策 | [决策查找](document-governance.md#before-asking-for-a-decision)与[验证评审边界](../../02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md) |
| 理解最初目标与约束条件 | [初始构想](sources/2026-12-14_01_initial-idea.md)与[工具选择](sources/2026-12-14_02_initial-tools-choices.md) |
| 保留原有材料或修改现有规则 | [记录治理规范](document-governance.md) |
| 检查谁可修改输入及拉取请求需何种证据 | [输入保护](../../03-requirements/zh-Hans/original-inputs.md)与[验收用例](../../06-acceptance/zh-Hans/original-inputs.md) |
| 从人工输入流转至验收 | [开发工作流](traceability.md#from-intent-to-acceptance)及[eng 示例](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md) |
| 确定哪些约束应归类为说明、技能、检查或评审 | [规则归属](repository-checks.md#where-a-rule-belongs) |
| 检查文件内容与提交信息 | [仓库检查](repository-checks.md) |
| 判定 CI 结果是否涵盖当前候选版本 | [拟定 CI 基线](../../03-requirements/zh-Hans/ci.md)及[验收用例](../../06-acceptance/zh-Hans/ci.md) |
| 验证主张或核查证据 | [可追溯性](traceability.md)，包括[混合对话示例](traceability.md#a-mixed-conversation) |
| 添加、定位或移动作用域 | [物理布局](../../02-architecture/zh-Hans/repository-layout.md#physical-layout)、[决策](../../02-architecture/zh-Hans/adr/0015-use-recursive-scope-slots.md)及[交接检查](../../06-acceptance/zh-Hans/layout.md#layout-001) |
| 确定保证的责任主体、其包含的作用域及相关方 | [工程作用域](../../02-architecture/zh-Hans/engineering-scopes.md)与[已验证的导航](../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md#navigation) |
| 识别组件，或判定哪些消费者承诺适用于该组件 | [组件分类](component-classification.md) |
| 定义一种不涉及参与者归属关系的共同保证机制 | [联合契约](../../03-requirements/zh-Hans/joint-contracts.md#joint-001)与[注册](../../02-architecture/zh-Hans/repository-layout.md#registration) |
| 评审共享需求、模型及测试的归属关系 | [组件组](../../03-requirements/zh-Hans/groups.md)、[验收场景](../../06-acceptance/zh-Hans/groups.md) 和 [验证覆盖范围](../../06-acceptance/zh-Hans/verification/README.md) |
| 开发或修改某个组件 | [保证措施与消费者检查](../../02-architecture/zh-Hans/repository-layout.md#developing-a-component)及[验收索引表](../../02-architecture/zh-Hans/documentation-layout.md#acceptance-index) |
| 由责任主体注册项目 | [仓库布局](../../02-architecture/zh-Hans/repository-layout.md#registration)与[项目总表](../../../repoCatalog.pkl) |
| 检查 pytest 工作进程的完成情况 | [执行尝试与证据](../../05-design/zh-Hans/pytest.md)以及[执行尝试记录](../../05-design/zh-Hans/ci.md#case-evidence) |
| 检查 pnpm 步骤或失败的 Vitest 断言 | [Node 执行与诊断](../../05-design/zh-Hans/node.md) |
| 检查实际的 RSpec 执行过程，而不仅仅是测试发现情况 | [Ruby 证据](../../05-design/zh-Hans/ruby.md)与[原生环境要求](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems) |
| 将 .NET 测试结果与其内层构建对应起来 | [目标选择与交接](../../05-design/zh-Hans/dotnet.md) |
| 在智能体停止运行前，检查尚未完成的工作。 | [本地状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)与[生命周期事件](../../04-contracts/zh-Hans/agent-feedback.md) |
| 判断是否已完成整个作业 | [自动化评估](../../05-design/zh-Hans/assessment.md)与[证据顺序](../../../../scopes/eng/docs/04-contracts/zh-Hans/assessment.md) |
| 放置代码、测试用例、规范或文档 | [架构](../../02-architecture/zh-Hans/README.md) |
| 查询设计选择或提出新方案 | [架构决策记录](../../02-architecture/zh-Hans/adr/README.md) |

## 仓库保证

- repository: [CI-001](../../06-acceptance/zh-Hans/ci.md#ci-001) — [test_missing_test_root_with_two_passing_suites](../../../tests/test_ci.py)
- repository: [CI-002](../../06-acceptance/zh-Hans/ci.md#ci-002) — [test_attempt_evidence_is_fresh](../../../tests/test_ci.py)
- repository: [CI-003](../../06-acceptance/zh-Hans/ci.md#ci-003) — [test_coverage](../../../tests/test_ci.py)
- repository: [DEV-001](../../06-acceptance/zh-Hans/development.md#dev-001) — [test_incomplete_guarantee](../../../tests/test_acceptance.py)
- repository: [DEV-002](../../06-acceptance/zh-Hans/development.md#dev-002) — [test_decision_constraints](../../../tests/test_scripts.py)
- repository: [GROUP-001](../../06-acceptance/zh-Hans/groups.md#group-001) — [test_component_and_group_registrations](../../../tests/test_catalog.py)
- repository: [GROUP-002](../../06-acceptance/zh-Hans/groups.md#group-002) — 人工检查 · 遵循参与者及共享性质
- repository: [GROUP-003](../../06-acceptance/zh-Hans/groups.md#group-003) — 人工检查 · 将保证与实际参与者情况进行对比
- repository: [GROUP-004](../../06-acceptance/zh-Hans/groups.md#group-004) — [test_nested_owner_inside_suite_expands_pytest_collection](../../../tests/test_component_layout.py)
- repository: [GROUP-005](../../06-acceptance/zh-Hans/groups.md#group-005) — [test_component_and_group_registrations](../../../tests/test_catalog.py)
- repository: [INPUT-001](../../06-acceptance/zh-Hans/original-inputs.md#input-001) — [test_whole_codex_patch](../../../tests/test_protect_inputs.py)
- repository: [INPUT-002](../../06-acceptance/zh-Hans/original-inputs.md#input-002) — 人工检查 · 检查完整差异两侧的原内容
- repository: [INPUT-003](../../06-acceptance/zh-Hans/original-inputs.md#input-003) — 人工检查 · 独立评审及必要的维护者确认
- repository: [INPUT-004](../../06-acceptance/zh-Hans/original-inputs.md#input-004) — 人工检查 · 在依赖某次评审结果之前，务必确认对应的修订版本对已生效。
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
