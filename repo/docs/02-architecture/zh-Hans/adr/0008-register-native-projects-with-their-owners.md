# ADR-0008 — 将原生项目与其责任主体进行关联注册

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0008-register-native-projects-with-their-owners.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已被取代

[ADR-0009](0009-distinguish-groups-components-and-projects.md) 于 2026-12-16 替换了项目总表中的相关术语及字段，原有决策内容保持不变。

在 [2026-12-16 的注册评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints) 中，维护者采纳了将所有原生项目（包括辅助工具和测试）进行注册的方案，并允许在一个 Project 下注册多个项目。

## 适用范围

仓库中原生项目的归属关系、身份标识及发现机制。[项目总表字段](../repository-layout.md#registration) 用于实现此选择，而自动化检出目录验证仍属于计划中的工作。

## 资料来源

### 人工输入

[目录结构与项目分组，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1) 描述了每个项目下的多项测试以及跨项目的测试。[注册评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints) 将覆盖率要求扩展至内部辅助工具。

### 先前的决策与约束

[ADR-0007](0007-register-governed-projects-in-pkl.md#decision) 规定每个 Project ID 仅对应一条原生条目。[ADR-0005](0005-keep-tests-with-their-owner.md#decision) 要求针对承诺实现该行为的项目或组件组进行测试。

### 智能体的提议与研究

智能体提议在 [Orders 示例](../../../06-acceptance/zh-Hans/groups.md#project-registrations) 中区分原生注册与独立治理。[检出目录探测](../../../06-acceptance/zh-Hans/verification/catalog/README.md#probe-for-missed-registrations) 能揭示仅凭项目总表评估无法发现的遗漏。

## 背景

应用程序可引用两个库：其一涉及内部构建细节，其二为受支持产品。两者均包含原生项目文件。仅凭引用既无法确定责任主体，也无法判断是否存在注册缺失。涉及多个项目的测试用例亦存在此问题。

## 决策驱动因素

确保遗漏可被检测，保持原生名称的权威性，并在实现细节变更时保留需求的归属关系。

## 考虑过的方案

| 注册 | 检测遗漏项 | 对归属关系的影响 |
| --- | --- | --- |
| 仅包含主要条目 | 每个额外的构建文件均需解析。 | 仅需少量修改，但父节点可能掩盖遗漏的子节点。 |
| 每个原生项目均作为一个独立的项目存在。 | 直接对比这两个项目枚举列表。 | 提取辅助组件会形成另一个治理边界。针对该组件组进行的测试需要单独的项目 ID。 |
| 所有属于其责任主体的原生项目 | 比较路径是否完全相同，并检查角色设置。 | 每个文件只能进行一次注册。辅助组件和测试用例可以更改，而无需调整责任主体。 |

## 决策

每个原生项目都应在其责任主体下进行唯一注册。主要注册条目提供项目 ID。辅助组件和测试用例保留其原生名称，并解析到其责任主体的作用域中。一个组件组可以直接注册测试用例，而无需获取主要注册条目。记录每个原生路径相对于其责任主体的关系，并将独立的契约保留在项目上。

## 后果

移动辅助组件或测试项目可能需要编辑项目总表。当辅助组件获得独立契约时，其角色和责任主体将在一次变更中同时改变。注册使该变更可见，即使文件位置保持不变。纯配置和测试夹具无需项目总表条目。确定哪些文件实际声明了项目，仍需依赖生态系统知识并评审存在歧义的用例。

## 确认

运行 [模式测试](../../../../tests/test_catalog.py) 和 [归属关系检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#declaration-discovery)。尝试在移除辅助注册功能的情况下执行 [CLI 用例](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#project-ownership)，并观察当某个组件组被某参与者声明为所属组时的情况。在这两种情况下，验证均须失败，且主标识符不得发生任何变化。

## 相关工件

- [注册与发现需求](../../../03-requirements/zh-Hans/groups.md#group-005)
- [已录入项目总表](../../../../verification/catalog/example.pkl)

## 替代关系

本文档扩展了[ADR-0007](0007-register-governed-projects-in-pkl.md)，以涵盖更多的原生项目。

[ADR-0009](0009-distinguish-groups-components-and-projects.md)取代了此项决策。
