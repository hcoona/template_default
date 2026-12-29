# 英汉术语表与翻译说明

[中文目录](index.md) · [文档指南](README.md)

[机读词表](../../07-operations/translation/terms.tsv) · [消歧规则](../../07-operations/translation/senses.tsv) · [模型提示词](../../07-operations/translation/instructions.json) · [本地翻译流程](../../../../scopes/eng/docs/04-contracts/zh-Hans/translation.md#local-use)

本文档由 Qwen3.5-9B 归纳术语并对照用例，HY-MT1.5-7B 据此结合上下文重译。随后 Qwen3.5-9B 对照原文机审，程序比对 Markdown 结构。请注意，内容未经人工审校，仅供参考。

翻译时优先保留局部定义和完整短语，同一概念统一译名，不同含义依情境区分。代码、命令、标识符及图表定义均保持原样。must、should、may 等模态词强弱有别，若有歧义请对照原文确认。

历史资料保留说话人身份，助手的提议不代表已采纳的决策。阅读时请结合工程背景理解，确保技术细节准确无误，避免误读。

## 易混用法

| 语境一 | 译法 | 语境二 | 译法 |
| --- | --- | --- | --- |
| issued order | 下发的执行指令 | execution order | 执行顺序 |
| purchase order | 采购订单 | the Orders example | Orders 示例 |
| trace a requirement | 追溯需求 | execution trace | 执行轨迹 |
| engineering scope | 工程作用域 | scope of the review | 评审适用范围 |
| project owner | 项目责任主体 | file owner | 文件所有者 |
| component group | 组件组 | dependency group | 依赖组 |
| project catalog | 项目总表 | package manifest | 包声明文件 |
| project inventory | 项目枚举列表 | project registration | 项目注册 |
| CI job | CI 作业 | task | 任务 |
| test case | 测试用例 | case-sensitive path | 区分大小写的路径 |
| current checkout | 当前检出目录 | check out a branch | 检出分支 |
| working tree | 工作树 | workspace | 工作区 |
| test coverage | 测试覆盖范围 | code coverage | 代码覆盖率 |
| Node.js runtime | Node.js 运行时 | worker node | 工作节点 |
| pytest worker | pytest 工作进程 | worker node | 工作节点 |
| candidate revision | 候选修订版 | candidate file | 候选文件 |
| verification evidence | 验证证据 | input validation | 输入校验 |
| independent review | 独立评审 | evidence assessment | 证据评估 |
| claim a directory | 认领目录 | claim completion | 宣称完成 |
| user input | 用户输入 | original input | 原始输入 |
| test suite | 测试套件 | test fixture | 测试夹具 |
| observation | 观测结果 | session receipt | 执行回执 |

## 规范用语

| 英文 | 常用译法 | 适用情形 |
| --- | --- | --- |
| must | 必须 | 强制性要求 |
| must not | 禁止 | 绝对禁止行为 |
| should | 应当 | 推荐性建议 |
| should not | 不应 | 非强制性禁止 |
| may | 可以 | 许可性授权 |
| can | 能够 | 能力性陈述 |
| must be able to | 必须能够 | 强制能力要求 |
| only if | 仅当 | 必要条件限定 |
| unless | 除非 | 例外条件限定 |
| at least | 至少 | 最小值限定 |
| at most | 至多 | 最大值限定 |

## 架构决策状态

[文档治理中的状态说明](document-governance.md)

| 英文 | 译法 | 含义 | 后续状态 |
| --- | --- | --- | --- |
| Proposed | 已提议 | 讨论中 | 已采纳或已拒绝 |
| Accepted | 已采纳 | 在记录范围内已采纳 | 已弃用或已被取代 |
| Rejected | 已拒绝 | 经审议后予以否决，并说明理由 | 最终状态 |
| Deprecated | 已弃用 | 已停用且无替代方案 | 最终状态 |
| Superseded | 已被取代 | 已被关联的已采纳决策所取代 | 最终状态 |

## Git 与本地工作环境

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| branch | 分支 | [Second workspace](../../02-architecture/apm-packages.md#second-workspace) |
| checkout | 检出目录 | [Starting eng from this checkout](../../04-contracts/bootstrap.md#starting-eng-from-this-checkout) |
| commit | 提交 | [Before a commit](../repository-checks.md#before-a-commit) |
| repository | 仓库 | [Checking the current repository](../../../verification/catalog/README.md#checking-the-current-repository) |
| revision | 修订版 | [Key Ideas](../../../../README.md#key-ideas) |
| working tree | 工作树 | [Catalog verification](../repository-checks.md#catalog-verification) |
| workspace | 工作区 | [Second workspace](../../02-architecture/apm-packages.md#second-workspace) |
| workspace root | 工作区根目录 | [Dispatch and closure](../../05-design/node.md#dispatch-and-closure) |
| worktree | 工作树 | [Local checks](../../../../README.md#local-checks) |

## 作用域与责任归属

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| component | 组件 | [Repository design](../../../../README.md#repository-design) |
| group | 组件组 | [Repository design](../../../../README.md#repository-design) |
| maintainer | 维护者 | [Before asking for a decision](../document-governance.md#before-asking-for-a-decision) |
| member | 成员 | [Supervising Node member commands](../../../../scopes/eng/docs/03-requirements/node.md#supervising-node-member-commands) |
| owner | 责任主体 | [Repository design](../../../../README.md#repository-design) |
| ownership | 归属关系 | [Handoff to ownership resolution](../../../../scopes/eng/docs/04-contracts/catalog-evaluation.md#handoff-to-ownership-resolution) |
| participant | 参与者 | [Component classification](../component-classification.md#component-classification) |
| project | 项目 | [Checkout access and project discovery](../../../../scopes/eng/docs/04-contracts/checkout-access.md#checkout-access-and-project-discovery) |
| scope | 作用域 | [Scope and inheritance](../document-governance.md#scope-and-inheritance) |

## 项目注册与文件清单

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| catalog | 项目总表 | [Catalog verification](../repository-checks.md#catalog-verification) |
| claim | 主张 | [Document governance](../document-governance.md#document-governance) |
| declaration | 声明 | [Reproduce the declaration check](../../../verification/catalog/README.md#reproduce-the-declaration-check) |
| identifier | 标识符 | [Identifiers and references](../traceability.md#identifiers-and-references) |
| index | 索引表 | [Before asking for a decision](../document-governance.md#before-asking-for-a-decision) |
| inventory | 项目枚举列表 | [Before a commit](../repository-checks.md#before-a-commit) |
| manifest | 声明文件 | [Choosing a manifest or lockfile reader](../../../../scopes/eng/docs/05-design/first-version.md#choosing-a-manifest-or-lockfile-reader) |
| registration | 注册 | [Probe for missed registrations](../../../verification/catalog/README.md#probe-for-missed-registrations) |
| schema | 模式 | [Where a rule belongs](../repository-checks.md#where-a-rule-belongs) |

## 持续集成与执行

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| attempt | 执行尝试 | [Where a rule belongs](../repository-checks.md#where-a-rule-belongs) |
| caller | 调用方 | [Engineering CLI: responsibilities and use cases](../../../../scopes/eng/docs/02-architecture/platform.md) |
| candidate | 候选版本 | [Where a rule belongs](../repository-checks.md#where-a-rule-belongs) |
| job | 作业 | [Feedback during development](../repository-checks.md#feedback-during-development) |
| runner | 运行器 | [Tests](../component-classification.md#tests) |
| task | 任务 | [Local checks](../../../../README.md#local-checks) |
| worker | 工作进程 | [Running selected pytest workers](../../../../scopes/eng/docs/03-requirements/pytest.md#running-selected-pytest-workers) |
| workflow | 工作流 | [Local checks](../../../../README.md#local-checks) |

## 需求与契约

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| constraint | 约束 | [Constraints for accepted decisions](../document-governance.md#constraints-for-accepted-decisions) |
| contract | 契约 | [Delivery contract](../component-classification.md#delivery-contract) |
| guarantee | 保证 | [Overview](../../../../README.md#overview) |
| joint contract | 联合契约 | [Tests](../component-classification.md#tests) |
| obligation | 义务 | [Agent setup](../../../../README.md#agent-setup) |
| promise | 承诺 | [Component classification](../component-classification.md#component-classification) |
| property | 性质 | [Shared properties and package versions](../../../verification/component-layout.md#shared-properties-and-package-versions) |
| requirement | 需求 | [Behavior development requirements](../../../../scopes/develop-behavior/docs/03-requirements/workflow.md#behavior-development-requirements) |

## 验证与评审

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| acceptance | 验收 | [Engineering responsibility acceptance](../../06-acceptance/engineering-platform.md#engineering-responsibility-acceptance) |
| assessment | 评估 | [Assessment boundary](../../02-architecture/engineering-platform.md#assessment-boundary) |
| check | 检查 | [Reproduce the declaration check](../../../verification/catalog/README.md#reproduce-the-declaration-check) |
| coverage | 覆盖率 | [Local checks](../../../../README.md#local-checks) |
| evidence | 证据 | [From Node selection to retained evidence](../../05-design/node.md#from-node-selection-to-retained-evidence) |
| review | 评审 | [Documentation review acceptance](../../../../scopes/review-docs/docs/06-acceptance/review.md#documentation-review-acceptance) |
| validation | 确认 | [Component classification](../component-classification.md#component-classification) |
| verification | 验证 | [Verification plan and native expansion](../../05-design/planning.md#verification-plan-and-native-expansion) |

## 形式化方法

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| assertion | 断言 | [Reviewing changes to checks](../repository-checks.md#reviewing-changes-to-checks) |
| counterexample | 反例 | [From intent to acceptance](../traceability.md#from-intent-to-acceptance) |
| invariant | 不变量 | [Where a rule belongs](../repository-checks.md#where-a-rule-belongs) |
| liveness | 活性 | [Engineering responsibility acceptance · PLATFORM-012](../../06-acceptance/engineering-platform.md#platform-012) |
| model checking | 模型检测 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| predicate | 谓词 | [What is required](../traceability.md#what-is-required) |
| refinement | 精化 | [From intent to acceptance](../traceability.md#from-intent-to-acceptance) |
| safety | 安全性 | [What is required](../traceability.md#what-is-required) |
| stutter | 静默步 | [Giving bounded feedback](../../05-design/agent-feedback.md#giving-bounded-feedback) |

## 追溯关系与执行轨迹

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| composition model | 组合模型 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| execution trace | 执行轨迹 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| model | 模型 | [Overview](../../../../README.md#overview) |
| replay | 重放 | [Cutover](../../02-architecture/engineering-platform.md#cutover) |
| trace | 追溯 | [Decision and requirement trace](../../../../scopes/eng/docs/04-contracts/trace.md#decision-and-requirement-trace) |
| trace validation | 轨迹校验 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| traceability | 可追溯性 | [Traceability](../traceability.md#traceability) |

## 执行记录与证据

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| diagnostic | 诊断信息 | [Feedback during development](../repository-checks.md#feedback-during-development) |
| handoff | 交接 | [Handoff to ownership resolution](../../../../scopes/eng/docs/04-contracts/catalog-evaluation.md#handoff-to-ownership-resolution) |
| observation | 观测结果 | [From observations to a verdict](../../02-architecture/ci.md#from-observations-to-a-verdict) |
| output | 输出 | [Before a commit](../repository-checks.md#before-a-commit) |
| publication | 发布 | [From collection to publication](../../../../scopes/eng/docs/05-design/first-version.md#from-collection-to-publication) |
| receipt | 执行回执 | [Pytest boundary](../../02-architecture/engineering-platform.md#pytest-boundary) |
| result | 结果 | [Mapping to a single result](../../../../scopes/eng/docs/02-architecture/command-protocol.md#mapping-to-a-single-result) |

## 智能体与开发工具

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| agent | 智能体 | [Agent setup](../../../../README.md#agent-setup) |
| agent hook | 智能体钩子 | [Agent hooks](../../../verification/README.md#agent-hooks) |
| consumer | 消费者 | [Starting a new repository](../../../../README.md#starting-a-new-repository) |
| delivery | 交付 | [Delivery contract](../component-classification.md#delivery-contract) |
| git hook | Git 钩子 | [Where a rule belongs](../repository-checks.md#where-a-rule-belongs) |
| guard | 守卫 | [Before asking for a decision](../document-governance.md#before-asking-for-a-decision) |
| hook | 钩子 | [Local checks](../../../../README.md#local-checks) |
| package | 包 | [Shared properties and package versions](../../../verification/component-layout.md#shared-properties-and-package-versions) |
| skill | 技能 | [Component classification](../component-classification.md#component-classification) |

## 测试与判定

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| case | 用例 | [Component classification](../component-classification.md#component-classification) |
| fixture | 测试夹具 | [Repository scripts](../repository-checks.md#repository-scripts) |
| harness | 测试框架 | [Case evidence](../../05-design/ci.md#case-evidence) |
| oracle | 判定器 | [Transfer and closure](../../05-design/dotnet.md#transfer-and-closure) |
| reference oracle | 参考判定器 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| suite | 测试套件 | [Starting a new repository](../../../../README.md#starting-a-new-repository) |
| target | 目标 | [Supervising a .NET test target](../../../../scopes/eng/docs/03-requirements/dotnet.md) |

## 仓库布局与工具集成

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| adapter | 适配层 | [Before a commit](../repository-checks.md#before-a-commit) |
| bundle | 交付包 | [Component classification](../component-classification.md#component-classification) |
| child slot | 子槽位 | [Catalog verification](../repository-checks.md#catalog-verification) |
| native | 原生 | [Verification plan and native expansion](../../05-design/planning.md#verification-plan-and-native-expansion) |
| physical slot | 物理槽位 | [Worker handoff](../../../verification/README.md#worker-handoff) |
| selection | 选择集 | [From Node selection to retained evidence](../../05-design/node.md#from-node-selection-to-retained-evidence) |
| slot | 槽位 | [Repository design](../../../../README.md#repository-design) |

## 分布式系统

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| epoch | 代次编号 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| event | 事件 | [Event interface](../../04-contracts/agent-feedback.md#event-interface) |
| fault | 故障 | [Diagnostic projection](../../05-design/node.md#diagnostic-projection) |
| lease | 租约 | [TLA to C Development Workflow](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) |
| node | 节点 | [Work within one attempt](../../05-design/ci.md#work-within-one-attempt) |
| operation | 操作 | [Engineering CLI](../../../../README.md#engineering-cli) |
| order | 次序 | [Inputs](../../../../scopes/eng/docs/04-contracts/assessment.md#inputs) |
| service | 服务 | [Delivery contract](../component-classification.md#delivery-contract) |
| state | 状态 | [What is required](../traceability.md#what-is-required) |

## 构建与依赖

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| baseline | 基线 | [Starting a new repository](../../../../README.md#starting-a-new-repository) |
| build | 构建 | [Native build and test inputs](../../02-architecture/repository-layout.md#native-build-and-test-inputs) |
| exit code | 退出码 | [Cutover](../../02-architecture/engineering-platform.md#cutover) |
| exit status | 退出状态 | [Command results](../../../../scopes/eng/docs/06-acceptance/first-version.md#command-results) |
| frozen install | 冻结安装 | [Source and consumer](../../02-architecture/apm-packages.md#source-and-consumer) |
| inner build | 内层构建 | [Selection](../../05-design/dotnet.md#selection) |
| lock | 锁定 | [Ecosystem defaults](../repository-checks.md#ecosystem-defaults) |

## 原始资料与决策

| 英文 | 首选译法 | 英文原文 |
| --- | --- | --- |
| decision | 决策 | [Maintaining decisions and current rules](../document-governance.md#maintaining-decisions-and-current-rules) |
| engineering authority | 工程权责 | [Engineering authority and rollout](../../02-architecture/engineering-platform.md#engineering-authority-and-rollout) |
| human input | 人工输入 | [Human inputs](../../02-architecture/adr/0000-template.md#human-inputs) |
| original input | 原始输入 | [Original input](../document-governance.md#original-input) |
| original input protection | 原始输入保护 | [Original input protection](../../02-architecture/input-protection.md#original-input-protection) |
| proposal | 提议 | [Agent proposals and research](../../02-architecture/adr/0000-template.md#agent-proposals-and-research) |
