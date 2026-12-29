# ADR-0009 — 区分组件组、组件和项目

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0009-distinguish-groups-components-and-projects.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者在 [2026-12-16 命名评审](#human-inputs) 中批准了术语及项目总表的迁移。

## 适用范围

仓库的归属关系、注册流程，以及 `eng` 所使用的术语、评审指南和行为模型。

## 资料来源

<a name="human-inputs"></a>

### 人工输入

[目录结构与项目分组，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1) 描述了通用规范及重叠测试；[注册评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints) 涵盖辅助工具、测试项目及独立契约。

智能体关于命名评审的总结，2026-12-16。维护者指出，“项目”一词的三种用法难以区分，遂要求使用更明确的名称，并批准了智能体提出的词汇方案及其在整个仓库中的应用。

### 先前的决策与约束

[ADR-0005](0005-keep-tests-with-their-owner.md) 规定将测试套件归属于保证责任的负责主体；[ADR-0007](0007-register-governed-projects-in-pkl.md) 分离了目录放置、身份标识与支持承诺；[ADR-0008](0008-register-native-projects-with-their-owners.md) 要求每个项目（包括辅助工具）必须指定明确的负责主体。

### 智能体的提议与研究

智能体提议将"project"一词专门用于生态系统声明，而将另外两个概念按其角色命名。[Orders 示例](../../../06-acceptance/zh-Hans/groups.md#project-registrations)通过一个库、两个测试套件以及一个共享辅助工具来验证这种区分。

## 背景

添加测试项目需要进行注册操作。这一过程无需为需求指定新的责任主体，也不需要增加额外的支持保障措施。将这两者都称为“项目”，会导致“注册项目”这一表述产生歧义。如果使用相同的项目总表字段来记录成员信息与文件声明内容，工具系统也会出现类似的混淆现象。

## 决策驱动因素

读者应当明确知晓：哪个对象承担保证义务、应使用何种标识符、以及应注册哪个文件。这些名称必须适用于跨生态系统的各类应用、库、APM 交付包及测试。

## 考虑过的方案

| 条款与条件 | 对注册及身份认证的影响 |
| --- | --- |
| 项目组、项目、原生项目 | 保留原有模式。省略任一限定词将决定是否需要生成新的标识符。 |
| 组件组、项目与目标构建 | 区分责任主体与构建输入。一个包可包含多个目标，而 APM 交付包无需构建。 |
| 组件组、组件、项目 | 为每个对象指定唯一的名称，并保持生态系统相关的术语规范。这需要对项目总表及相关文档进行同步更新。 |

<a name="decision"></a>

## 决策

使用包含三个不同概念的格式化 Pkl 项目总表。

- 一个**组件组**会汇集相关的组件，并可拥有共同的保证措施及测试项目。其**组件组路径**用于标识该组的核心所在。
- 某个**组件**拥有独立的契约。其**组件 ID**来源于该组件的主项目的生态系统名称。如需为该组件注册其他项目，请分别记录这些项目的用途及目标受众，并将其与组件的成员资格及发布信息区分开来。
- 一个**项目**由其生态系统声明。通过其责任主体的类型、标识符以及相对于该主体的**项目路径**来定位它。

对于独立的组件以及组件组中的成员，均应使用 `components` 这一分类。一个组件会声明其 `primaryProject`，同时还可以选择性地声明 `additionalProjects`。而一个组件组自身的 `projects` 列表中仅包含该组件组直接拥有的项目。

## 后果

一个组件组与一个组件可以具有相同的名称。调用方会保留责任主体的类型。即使项目文件保持不变，将某个辅助组件提升为独立的组件也会导致其注册信息发生变更。组件的移动操作可以使其 ID 保持不变。项目总表中的消费者必须同时采用这些新的字段格式。当前的模式无法检测到缺失的文件，也无法自动确定责任主体。

## 确认

运行 [项目总表检查](../../../06-acceptance/zh-Hans/verification/catalog/README.md) 和 [归属关系模型](../../../06-acceptance/zh-Hans/verification/README.md)。拒绝没有主项目的组件，以及拥有主项目的组件组。检查 [同名用例](../../../06-acceptance/zh-Hans/groups.md#group-004)，确保注册第二个测试套件时组件 ID 保持不变。检出目录对账仍需执行 [CLI 验收用例](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#project-ownership)。

## 相关工件

- [组件的身份标识与支持承诺](../../../01-governance/zh-Hans/component-classification.md)
- [注册](../repository-layout.md#registration)
- [标识符与引用信息](../../../01-governance/zh-Hans/traceability.md#identifiers-and-references)

## 替代关系

本文档取代 [ADR-0007](0007-register-governed-projects-in-pkl.md) 和 [ADR-0008](0008-register-native-projects-with-their-owners.md)。责任主体本地化部署的决策依然有效。[ADR-0013](0013-separate-joint-contracts-from-groups.md) 新增联合契约，并要求每个组件组至少包含一个直接成员。
