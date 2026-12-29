# 简体中文文档

[仓库概览](overview.md) · [按任务查找文档](README.md) · [工程 CLI 指南](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md) · [英汉术语表与翻译说明](glossary.md) · [英文首页](../../../../README.md)

本目录收录仓库和各组件的文档，以及相关的测试和验证指南。译文由本地 HY-MT1.5-7B 结合术语表生成，经 Qwen3.5-9B 对照原文机审，未经人工审校。每页都可以切换到原文。涉及命令、需求、决策和验收标准时，请以原文为准。

原始资料的译本保留发言人的身份和消息顺序。对话中助手提出的建议不代表维护者已采纳。

## 仓库文档

[文档指南](README.md)

### 原始资料译本

- [2026-12-14 初始构想](sources/2026-12-14_01_initial-idea.md)
- [TLA+ 到 C# 开发工作流](sources/2026-12-14_01_tla-to-csharp-workflow.md)
- [2026-12-14 工具选择](sources/2026-12-14_02_initial-tools-choices.md)
- [2026-12-14 依赖版本管理](sources/2026-12-14_03_dependency-version-management.md)
- [2026-12-14 目录结构与项目分组](sources/2026-12-14_04_directory-structure-project-group.md)
- [2026-12-28 单仓库](sources/2026-12-28_01_monorepo.md)

### 治理

- [组件分类](component-classification.md)
- [文档管理规范](document-governance.md)
- [仓库检查](repository-checks.md)
- [可追溯性](traceability.md)

### 架构

- [架构设计](../../02-architecture/zh-Hans/README.md)
- [APM 包](../../02-architecture/zh-Hans/apm-packages.md)
- [CI 验证](../../02-architecture/zh-Hans/ci.md)
- [文档结构](../../02-architecture/zh-Hans/documentation-layout.md)
- [工程权责与推广实施](../../02-architecture/zh-Hans/engineering-platform.md)
- [工程作用域](../../02-architecture/zh-Hans/engineering-scopes.md)
- [原始输入保护](../../02-architecture/zh-Hans/input-protection.md)
- [仓库布局](../../02-architecture/zh-Hans/repository-layout.md)

### 架构决策记录

- [架构决策记录](../../02-architecture/zh-Hans/adr/README.md)
- [ADR-NNNN — 标题](../../02-architecture/zh-Hans/adr/0000-template.md)
- [ADR-0001 — 通过原生项目 ID 查找测试](../../02-architecture/zh-Hans/adr/0001-locate-tests-by-project-id.md)
- [ADR-0002 — 按可见性和类型对组件组项目进行分类](../../02-architecture/zh-Hans/adr/0002-group-source-by-visibility-and-kind.md)
- [ADR-0003 — 使用原生项目标识符](../../02-architecture/zh-Hans/adr/0003-use-native-project-identities.md)
- [ADR-0004 — 将 eng 包作为 .NET 11 工具进行打包](../../02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md)
- [ADR-0005 — 确保测试由相应的责任主体负责执行](../../02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md)
- [ADR-0006 — 选择初始工具链](../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md)
- [ADR-0007 — 在 Pkl 中注册受管理的项目](../../02-architecture/zh-Hans/adr/0007-register-governed-projects-in-pkl.md)
- [ADR-0008 — 将原生项目与其责任主体进行关联注册](../../02-architecture/zh-Hans/adr/0008-register-native-projects-with-their-owners.md)
- [ADR-0009 — 区分组件组、组件和项目](../../02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)
- [ADR-0010 — 同步更新项目总表与 eng 内容](../../02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md)
- [ADR-0011 — 比较来自可信修订版的原始输入](../../02-architecture/zh-Hans/adr/0011-compare-original-inputs-from-a-trusted-revision.md)
- [ADR-0012 — 独立进行评审与验证工作](../../02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md)
- [ADR-0013 — 将联合契约与组件组分开处理](../../02-architecture/zh-Hans/adr/0013-separate-joint-contracts-from-groups.md)
- [ADR-0014 — 在 eng 中集中统一工程政策的解读工作](../../02-architecture/zh-Hans/adr/0014-engineering-authority.md)
- [ADR-0015 — 使用递归作用域槽位与仓库资产目录](../../02-architecture/zh-Hans/adr/0015-use-recursive-scope-slots.md)

### 需求

- [CI 验证证据](../../03-requirements/zh-Hans/ci.md)
- [通过验收来体现行为表现](../../03-requirements/zh-Hans/development.md)
- [静态文档](../../03-requirements/zh-Hans/documentation-site.md)
- [工程责任](../../03-requirements/zh-Hans/engineering-platform.md)
- [组件组](../../03-requirements/zh-Hans/groups.md)
- [联合契约](../../03-requirements/zh-Hans/joint-contracts.md)
- [物理作用域边界](../../03-requirements/zh-Hans/layout.md)
- [原始输入保护](../../03-requirements/zh-Hans/original-inputs.md)

### 契约

- [智能体生命周期反馈机制](../../04-contracts/zh-Hans/agent-feedback.md)
- [从本检出目录启动 eng](../../04-contracts/zh-Hans/bootstrap.md)
- [CI 检查及结果](../../04-contracts/zh-Hans/ci.md)
- [构建文档网站](../../04-contracts/zh-Hans/documentation-site.md)
- [原始输入契约](../../04-contracts/zh-Hans/original-inputs.md)

### 设计

- [提供有针对性的反馈](../../05-design/zh-Hans/agent-feedback.md)
- [交付一项自动化决策](../../05-design/zh-Hans/assessment.md)
- [检出目录 bootstrap](../../05-design/zh-Hans/bootstrap.md)
- [在 GitHub 上检查拉取请求](../../05-design/zh-Hans/ci.md)
- [从锁定恢复模式到 .NET 证据机制](../../05-design/zh-Hans/dotnet.md)
- [从运行时平台 Node 的选择到保留的证据](../../05-design/zh-Hans/node.md)
- [验证方案与原生扩展方案](../../05-design/zh-Hans/planning.md)
- [Pytest 执行边界](../../05-design/zh-Hans/pytest.md)
- [Ruby 原生证据](../../05-design/zh-Hans/ruby.md)

### 验收

- [CI 证据验收](../../06-acceptance/zh-Hans/ci.md)
- [开发验收](../../06-acceptance/zh-Hans/development.md)
- [静态网站验收](../../06-acceptance/zh-Hans/documentation-site.md)
- [工程责任验收](../../06-acceptance/zh-Hans/engineering-platform.md)
- [组件组验收场景](../../06-acceptance/zh-Hans/groups.md)
- [联合契约验收](../../06-acceptance/zh-Hans/joint-contracts.md)
- [物理作用域验收](../../06-acceptance/zh-Hans/layout.md)
- [原始输入验收](../../06-acceptance/zh-Hans/original-inputs.md)

### 运维

- [诊断检出目录的启动过程](../../07-operations/zh-Hans/bootstrap.md)

### 测试指南

- [仓库测试](../../06-acceptance/zh-Hans/tests/README.md)

### 验证资料

- [仓库验证](../../06-acceptance/zh-Hans/verification/README.md)
- [项目总表探针](../../06-acceptance/zh-Hans/verification/catalog/README.md)
- [组件布局探测工具](../../06-acceptance/zh-Hans/verification/component-layout.md)
- [工程责任审计](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md)

## 工程命令行工具 eng

[工程用 CLI](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)

### 架构

- [当命令能够响应时](../../../../scopes/eng/docs/02-architecture/zh-Hans/command-protocol.md)
- [共有归属关系解决方案](../../../../scopes/eng/docs/02-architecture/zh-Hans/ownership.md)
- [工程 CLI：职责与用例](../../../../scopes/eng/docs/02-architecture/zh-Hans/platform.md)

### 需求

- [一种自动化裁决](../../../../scopes/eng/docs/03-requirements/zh-Hans/assessment.md)
- [完成反馈](../../../../scopes/eng/docs/03-requirements/zh-Hans/completion.md)
- [监督 .NET 测试目标的运行](../../../../scopes/eng/docs/03-requirements/zh-Hans/dotnet.md)
- [第一版需求](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md)
- [放置位置及仓库环境](../../../../scopes/eng/docs/03-requirements/zh-Hans/layout.md)
- [监督 Node 成员命令的执行](../../../../scopes/eng/docs/03-requirements/zh-Hans/node.md)
- [规划一次变更](../../../../scopes/eng/docs/03-requirements/zh-Hans/planning.md)
- [运行选定的 pytest 工作进程](../../../../scopes/eng/docs/03-requirements/zh-Hans/pytest.md)
- [Ruby 测试套件的执行过程](../../../../scopes/eng/docs/03-requirements/zh-Hans/ruby.md)
- [已验证的作用域](../../../../scopes/eng/docs/03-requirements/zh-Hans/scopes.md)
- [追踪变更](../../../../scopes/eng/docs/03-requirements/zh-Hans/trace.md)
- [本地文档翻译](../../../../scopes/eng/docs/03-requirements/zh-Hans/translation.md)

### 契约

- [执行尝试评估](../../../../scopes/eng/docs/04-contracts/zh-Hans/assessment.md)
- [项目总表评估](../../../../scopes/eng/docs/04-contracts/zh-Hans/catalog-evaluation.md)
- [检出目录访问与项目查找功能](../../../../scopes/eng/docs/04-contracts/zh-Hans/checkout-access.md)
- [命令结果](../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md)
- [智能体状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)
- [Bound .NET 测试执行](../../../../scopes/eng/docs/04-contracts/zh-Hans/dotnet.md)
- [运行工程 CLI](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md)
- [布局与契约条款](../../../../scopes/eng/docs/04-contracts/zh-Hans/layout.md)
- [Bound Node 命令](../../../../scopes/eng/docs/04-contracts/zh-Hans/node.md)
- [变更影响分析与应对计划](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)
- [项目检查](../../../../scopes/eng/docs/04-contracts/zh-Hans/project-inspection.md)
- [限制 pytest 的执行范围](../../../../scopes/eng/docs/04-contracts/zh-Hans/pytest.md)
- [RSpec 的执行与结束流程](../../../../scopes/eng/docs/04-contracts/zh-Hans/ruby.md)
- [已验证的作用域视图](../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md)
- [决策与需求追溯](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)
- [在本地翻译文档](../../../../scopes/eng/docs/04-contracts/zh-Hans/translation.md)

### 设计

- [评估精化](../../../../scopes/eng/docs/05-design/zh-Hans/assessment.md)
- [阅读完成交接](../../../../scopes/eng/docs/05-design/zh-Hans/completion.md)
- [.NET 目标精化](../../../../scopes/eng/docs/05-design/zh-Hans/dotnet.md)
- [执行前两条命令](../../../../scopes/eng/docs/05-design/zh-Hans/first-version.md)
- [Node 命令精化](../../../../scopes/eng/docs/05-design/zh-Hans/node.md)
- [从 Git 观测结果出发制定计划](../../../../scopes/eng/docs/05-design/zh-Hans/planning.md)
- [工作进程的精细化](../../../../scopes/eng/docs/05-design/zh-Hans/pytest.md)
- [第一次交接：将验证结果移交给验收消费者](../../../../scopes/eng/docs/05-design/zh-Hans/scopes.md)
- [追溯精化](../../../../scopes/eng/docs/05-design/zh-Hans/trace.md)

### 验收

- [所有用例的评估结果](../../../../scopes/eng/docs/06-acceptance/zh-Hans/assessment.md)
- [检查完成证据](../../../../scopes/eng/docs/06-acceptance/zh-Hans/completion.md)
- [.NET 测试用例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/dotnet.md)
- [第一版验收场景](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md)
- [用例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/layout.md)
- [Node 执行用例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/node.md)
- [规划验收](../../../../scopes/eng/docs/06-acceptance/zh-Hans/planning.md)
- [原生执行用例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/pytest.md)
- [Ruby 验收](../../../../scopes/eng/docs/06-acceptance/zh-Hans/ruby.md)
- [已通过作用域验收](../../../../scopes/eng/docs/06-acceptance/zh-Hans/scopes.md)
- [追溯验收](../../../../scopes/eng/docs/06-acceptance/zh-Hans/trace.md)
- [翻译检查](../../../../scopes/eng/docs/06-acceptance/zh-Hans/translation.md)

### 测试指南

- [工程 CLI 测试](../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)

### 验证资料

- [项目总表归属关系检查](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md)
- [项目总表输入探针](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/catalog-inputs.md)
- [项目声明探针](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/native-discovery.md)

## 智能体完成事件

[智能体完成事件](../../../../scopes/agent-completion/docs/01-governance/zh-Hans/README.md)

- [需求 · 暂停并终止部署会话](../../../../scopes/agent-completion/docs/03-requirements/zh-Hans/deployment.md)

- [验收 · 生命周期声明](../../../../scopes/agent-completion/docs/06-acceptance/zh-Hans/deployment.md)

## 行为开发

[行为发展](../../../../scopes/develop-behavior/docs/01-governance/zh-Hans/README.md)

- [需求 · 行为开发需求](../../../../scopes/develop-behavior/docs/03-requirements/zh-Hans/workflow.md)

- [验收 · 编写与交付](../../../../scopes/develop-behavior/docs/06-acceptance/zh-Hans/workflow.md)

- [测试指南 · 行为开发检查](../../../../scopes/develop-behavior/docs/06-acceptance/zh-Hans/tests/README.md)

## 原始输入保护

[原始输入钩子](../../../../scopes/protect-inputs/docs/01-governance/zh-Hans/README.md)

- [需求 · 钩子交付方式](../../../../scopes/protect-inputs/docs/03-requirements/zh-Hans/deployment.md)

- [验收 · 钩子验收](../../../../scopes/protect-inputs/docs/06-acceptance/zh-Hans/deployment.md)

## 架构决策评审

[架构决策评审](../../../../scopes/review-adr/docs/01-governance/zh-Hans/README.md)

- [需求 · 架构决策评审](../../../../scopes/review-adr/docs/03-requirements/zh-Hans/review.md)

- [验收 · ADR 评审验收](../../../../scopes/review-adr/docs/06-acceptance/zh-Hans/review.md)

- [测试指南 · 评审 ADR 测试结果](../../../../scopes/review-adr/docs/06-acceptance/zh-Hans/tests/README.md)

## 文档评审

[文档评审](../../../../scopes/review-docs/docs/01-governance/zh-Hans/README.md)

- [需求 · 文档评审](../../../../scopes/review-docs/docs/03-requirements/zh-Hans/review.md)

- [验收 · 文档评审验收](../../../../scopes/review-docs/docs/06-acceptance/zh-Hans/review.md)

- [测试指南 · 文档评审测试](../../../../scopes/review-docs/docs/06-acceptance/zh-Hans/tests/README.md)

## 验证评审

[验证评审](../../../../scopes/review-verification/docs/01-governance/zh-Hans/README.md)

- [需求 · 验证评审](../../../../scopes/review-verification/docs/03-requirements/zh-Hans/review.md)

- [验收 · 验证、评审、验收](../../../../scopes/review-verification/docs/06-acceptance/zh-Hans/review.md)

- [测试指南 · 验证评审测试](../../../../scopes/review-verification/docs/06-acceptance/zh-Hans/tests/README.md)
