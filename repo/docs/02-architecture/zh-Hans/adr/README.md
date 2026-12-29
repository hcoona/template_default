# 架构决策记录

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/README.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

对于其决策理由日后可能具有重要意义的选项，应使用架构决策记录（ADR）进行记录；适合纳入 ADR 的候选版本包括：需要付出高昂代价的修改、在可行设计方案之间的权衡选择，以及涉及共享边界调整的变更。常规性修复措施或具体的实现细节，则应与代码或相关设计文档一同保存。

<a name="index"></a>

## 索引表

| 记录 | 决策 | 状态 | 现行规定 | 测试框架 |
| --- | --- | --- | --- | --- |
| [ADR-0004](0004-package-eng-as-a-dotnet-tool.md) | 将 eng 包作为 .NET 11 工具进行分发 | 已采纳 | [将 eng 作为工具进行分发](../../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-003) | [测试：区分两种不同的构建版本](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-003) |
| [ADR-0005](0005-keep-tests-with-their-owner.md) | 确保测试由其责任主体负责 | 已采纳 | [保持测试由责任主体执行](../documentation-layout.md#components-and-tests) | [测试：隔离父组件、子组件及组件组的输入](../../../06-acceptance/zh-Hans/groups.md#group-004) |
| [ADR-0006](0006-select-the-initial-ecosystem-toolchains.md) | 选择初始工具链 | 已采纳 | [选择生态系统默认值](../../../01-governance/zh-Hans/repository-checks.md#ecosystem-defaults) | [评审：发现遗漏的特定角色诊断信息](../../../06-acceptance/zh-Hans/ci.md#ci-001) |
| [ADR-0009](0009-distinguish-groups-components-and-projects.md) | 区分组件组、组件与项目 | 已采纳 | [注册组件、组件组与项目](../repository-layout.md#registration) | [测试：若缺少主键或辅助键，则拒绝该记录](../../../06-acceptance/zh-Hans/groups.md#group-005) |
| [ADR-0010](0010-evolve-the-catalog-and-eng-together.md) | 同步演进项目总表与 eng 内容 | 已采纳 | [同步修改项目总表与阅读器](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks) | [测试：拒绝过时的阅读器](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-004) |
| [ADR-0011](0011-compare-original-inputs-from-a-trusted-revision.md) | 比较来自可信修订版的原始输入 | 已提议 | — | — |
| [ADR-0012](0012-review-verification-changes-independently.md) | 独立评审并验证变更 | 已采纳 | [评审标准与检查项的变更](../../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks) | [评审：尽管 CI 状态为绿色，仍发现有一项保证被移除](../../../06-acceptance/zh-Hans/ci.md#ci-001) |
| [ADR-0013](0013-separate-joint-contracts-from-groups.md) | 将联合契约与成员组区分开 | 已采纳 | [为组件组预留成员资格](../../../03-requirements/zh-Hans/joint-contracts.md#joint-001) | [测试：拒绝无效成员及引用](../../../06-acceptance/zh-Hans/joint-contracts.md#joint-001) |
| [ADR-0014](0014-engineering-authority.md) | 将 eng 工程政策解读集中由 eng 负责 | 已采纳 | [区分调用方与授权主体](../engineering-platform.md#where-to-add-behavior) | [测试：阻止第二个脚本命令接口](../../../06-acceptance/zh-Hans/engineering-platform.md#platform-001) |
| [ADR-0015](0015-use-recursive-scope-slots.md) | 使用递归作用域槽位及仓库资产目录 | 已采纳 | [直接子节点与仓库资源](../repository-layout.md#physical-layout) | [测试：拒绝同步分类层](../../../06-acceptance/zh-Hans/layout.md#layout-001) |

<details>
<summary>已被取代的决策</summary>

| 记录 | 决策 | 状态 |
| --- | --- | --- |
| [ADR-0001](0001-locate-tests-by-project-id.md) | 通过原生项目 ID 定位测试用例 | 已被取代 |
| [ADR-0002](0002-group-source-by-visibility-and-kind.md) | 按可见性与类型对项目进行组件组划分 | 已被取代 |
| [ADR-0003](0003-use-native-project-identities.md) | 使用原生项目标识符 | 已被取代 |
| [ADR-0007](0007-register-governed-projects-in-pkl.md) | 在 Pkl 中注册受管项目 | 已被取代 |
| [ADR-0008](0008-register-native-projects-with-their-owners.md) | 为原生项目及其责任主体完成注册手续 | 已被取代 |

</details>

<a name="writing-a-record"></a>

## 撰写记录

1. 选择[作用域](../documentation-layout.md)，并从受影响的组件或组件组中添加对该记录的引用链接。
2. 将[共享模板](0000-template.md)复制到该作用域的 ADR 目录中，文件名为 `NNNN-short-title.md`。使用从 `0001` 开始的未使用的本地编号序列；保留 `0000` 作为模板专用编号。在合并前解决并发编号冲突，并保持已发布的编号稳定。
3. 依据[来源引用规则](../../../01-governance/zh-Hans/traceability.md#recording-the-basis-for-a-decision)填写模板。
4. 将链接、标题及初始状态添加至本地索引。对于已采纳的记录，在该行添加一条代表性的现行规则及一个测试框架链接；两者均为指向标题的相对 Markdown 链接。第二个链接应指向验收 ID，标记为 `Test:` 或 `Review:`，并命名区分性用例。`Test:` 目标需在责任主体的索引中包含命名的自动化路由，而不仅仅是标题或手动义务。`Review:` 标签绝不表示执行。在 `Confirmation` 部分覆盖所有义务与限制；参见[已采纳的约束](../../../01-governance/zh-Hans/document-governance.md#constraints-for-accepted-decisions)。提议的两列单元格留作破折号。历史条目无需现行链接。

<a name="revisiting-a-choice"></a>

## 重新审视一个选择

遵循[决策生命周期](../../../01-governance/zh-Hans/document-governance.md#maintaining-decisions-and-current-rules)进行操作。ADR 自身负责维护其状态，并应在同一变更中更新索引表中的对应条目。

## 设计参考资料

索引表与工作流参考了 [Helix 的 ADR 指南](https://github.com/jm424/helix/blob/82600879ce026c967eada162b9380021270009f5/docs/adr/README.md) 及 [模板](https://github.com/jm424/helix/blob/82600879ce026c967eada162b9380021270009f5/docs/adr/0000-template.md)。[MADR 模板](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md) 为决策驱动因素与确认环节提供了依据。
