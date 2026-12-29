# 架构决策记录

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/README.md) · 简体中文机器译本，请以原文为准。

对于那些其决策理由日后可能具有重要意义的选项，应使用 ADR 来进行决策。合适的候选版本包括那些需要耗费大量资源才能进行回退的修改、在不同可行设计方案之间的权衡，以及那些会影响到系统共享边界的变化。而那些常规性的修复措施以及具体的实现细节，则应该直接包含在代码或相关设计文档中。

<a name="index"></a>

## 索引

| 记录 | 决策 | 状态 | 现行规则 | 验证手段 |
| --- | --- | --- | --- | --- |
| [ADR-0004](0004-package-eng-as-a-dotnet-tool.md) | 将 eng 打包为 .NET 11 工具 | 已采纳 | [以工具形式分发 eng](../../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-003) | [测试 · 区分两个已安装的构建版本](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-003) |
| [ADR-0005](0005-keep-tests-with-their-owner.md) | 将测试与其责任主体放在一起 | 已采纳 | [将测试与其责任主体放在一起](../documentation-layout.md#components-and-tests) | [测试 · 隔离父作用域、子作用域和组件组的输入](../../../06-acceptance/zh-Hans/groups.md#group-004) |
| [ADR-0006](0006-select-the-initial-ecosystem-toolchains.md) | 选择各生态系统的初始工具链 | 已采纳 | [选择生态系统默认设置](../../../01-governance/zh-Hans/repository-checks.md#ecosystem-defaults) | [评审 · 发现遗漏的特定角色诊断信息](../../../06-acceptance/zh-Hans/ci.md#ci-001) |
| [ADR-0009](0009-distinguish-groups-components-and-projects.md) | 区分组件组、组件和项目 | 已采纳 | [注册组件组、组件及项目](../repository-layout.md#registration) | [测试 · 拒绝遗漏主项目或辅助项目的注册](../../../06-acceptance/zh-Hans/groups.md#group-005) |
| [ADR-0010](0010-evolve-the-catalog-and-eng-together.md) | 同步演进目录清单与 eng | 已采纳 | [同步修改目录清单与读取器](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks) | [测试 · 拒绝过时的读取器](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-004) |
| [ADR-0011](0011-compare-original-inputs-from-a-trusted-revision.md) | 将原始输入与某个可信修订版本中的原始输入进行比较 | 已提议 | — | — |
| [ADR-0012](0012-review-verification-changes-independently.md) | 独立评审验证机制的变更 | 已采纳 | [评审对标准和检查机制的变更](../../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks) | [评审 · 在 CI 通过时发现被删除的保证](../../../06-acceptance/zh-Hans/ci.md#ci-001) |
| [ADR-0013](0013-separate-joint-contracts-from-groups.md) | 区分联合契约与拥有成员的组件组 | 已采纳 | [仅组件组可拥有成员](../../../03-requirements/zh-Hans/joint-contracts.md#joint-001) | [测试 · 拒绝成员声明和无效引用](../../../06-acceptance/zh-Hans/joint-contracts.md#joint-001) |
| [ADR-0014](0014-engineering-authority.md) | 由 eng 统一解释工程策略 | 已采纳 | [区分调用方与决策方](../engineering-platform.md#where-to-add-behavior) | [测试 · 阻止出现第二套脚本命令入口](../../../06-acceptance/zh-Hans/engineering-platform.md#platform-001) |
| [ADR-0015](0015-use-recursive-scope-slots.md) | 采用递归的作用域目录结构和独立的仓库资产目录 | 已采纳 | [安排直属子作用域和仓库资产的位置](../repository-layout.md#physical-layout) | [测试 · 拒绝同步添加的分类层](../../../06-acceptance/zh-Hans/layout.md#layout-001) |

<details>
<summary>已被取代的决策</summary>

| 记录 | 决策 | 状态 |
| --- | --- | --- |
| [ADR-0001](0001-locate-tests-by-project-id.md) | 根据原生项目 ID 定位测试 | 已被取代 |
| [ADR-0002](0002-group-source-by-visibility-and-kind.md) | 按可见性和类型对源项目分组 | 已被取代 |
| [ADR-0003](0003-use-native-project-identities.md) | 使用原生项目标识 | 已被取代 |
| [ADR-0007](0007-register-governed-projects-in-pkl.md) | 在 Pkl 中注册受治理的项目 | 已被取代 |
| [ADR-0008](0008-register-native-projects-with-their-owners.md) | 将原生项目注册到各自的责任主体名下 | 已被取代 |

</details>

<a name="writing-a-record"></a>

## 编写记录

1. 选择相应的[作用域](../documentation-layout.md)，然后从受影响的组件组或组件中找到相关记录并建立链接。
2. 将[共享模板](0000-template.md)复制到该作用域的 ADR 目录中，文件名应为 `NNNN-short-title.md`。使用从 `0001` 开始的未使用的本地编号序列进行命名；请保留 `0000` 作为模板的专用编号。在合并文件之前，需解决可能出现的编号冲突问题，以确保已发布的编号序列的稳定性。
3. 请按照[来源引用规则](../../../01-governance/zh-Hans/traceability.md#recording-the-basis-for-a-decision)填写该模板。
4. 将链接、标题以及初始状态添加到本地索引中。对于已被验收的记录，在该行中添加一条代表性的当前规则以及一个测试用例链接。这两者都是指向相应标题的 Markdown 链接，其中第二个链接需要指向该记录的验收编号，并将其标记为 `Test:` 或 `Review:`，同时还需要为该记录指定相应的区分条件。`Test:` 目标需要在此责任主体的索引中包含一个命名的自动化测试路径，而不仅仅是一个标题或一项人工任务。`Review:` 标签并不意味着必须执行相应的操作。所有义务和限制都应在 `Confirmation` 环节中得到明确处理。请参考[已接受的约束条件](../../../01-governance/zh-Hans/document-governance.md#constraints-for-accepted-decisions)。对于提案而言，这两个字段可以保留为空格。历史记录条目无需添加当前链接。

<a name="revisiting-a-choice"></a>

## 重新审视一个选择

遵循[决策生命周期](../../../01-governance/zh-Hans/document-governance.md#maintaining-decisions-and-current-rules)进行操作。ADR 团队负责掌握其状态变化情况，并在相应的变更记录中更新其索引条目。

## 设计参考资料

该索引及工作流程借鉴了[Helix 的 ADR 指南](https://github.com/jm424/helix/blob/82600879ce026c967eada162b9380021270009f5/docs/adr/README.md)和[模板](https://github.com/jm424/helix/blob/82600879ce026c967eada162b9380021270009f5/docs/adr/0000-template.md)。而[MADR 模板](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md)则为决策依据及确认环节提供了参考。
