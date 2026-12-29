# ADR-0009 — 区分组件组、组件和项目

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0009-distinguish-groups-components-and-projects.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

在[2026-12-16 的命名评审会议](#human-inputs)中，维护者批准了这些术语的选用方案以及目录清单的更新内容。

## 作用域

仓库的归属关系、注册流程以及 `eng` 所使用的术语，还有评审指南与行为规范。

## 来源

<a name="human-inputs"></a>

### 人类输入

[目录结构，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1)中介绍了共享规范及重复测试的内容。而[注册评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints)则涉及辅助工具、测试项目以及独立契约的相关信息。

智能体关于命名评审的总结，2026-12-16。维护者指出，“project”这个词汇的三种不同用法难以区分，因此建议使用更明确的名称，并最终批准了智能体提出的词汇方案及其在整个仓库中的应用方案。

### 先前决策与约束

[ADR-0005](0005-keep-tests-with-their-owner.md)要求将测试套件交给保证责任的负责主体手中。[ADR-0007](0007-register-governed-projects-in-pkl.md)规定必须将文件存放在不同的目录中，并明确各方在身份确认及支持方面的责任。[ADR-0008](0008-register-native-projects-with-their-owners.md)要求每个项目都必须明确指定负责主体，包括那些提供协助的人员。

### 智能体提案与相关研究

该智能体建议将“项目”这一术语专门用于描述生态系统相关概念，而将另外两个概念根据其功能来进行命名。[Orders 示例](../../../06-acceptance/zh-Hans/groups.md#project-registrations)通过一个库、两个测试套件以及一个共享辅助工具来验证这种区分方式的有效性。

## 背景

添加测试项目需要进行注册操作。这一过程无需为需求创建新的责任主体，也不需要另行安排支持保障措施。将这两者都称为“项目”，会导致“注册项目”这一表述产生歧义。如果使用相同的目录清单字段来记录成员信息与文件详情，那么工具系统中也会出现类似的歧义。

## 决策依据

读者应当清楚哪些对象需要被保证，应该使用哪个标识符进行注册，以及数据应该保存在哪个文件中。这些名称必须能够在不同的应用系统、库文件、APM 包以及测试环境中被正确识别和使用。

## 备选方案

| 术语表 | 对注册及身份认证的影响 |
| --- | --- |
| 组件组、项目、原生项目 | 保留原有的模式。省略某个限定条件会决定是否需要生成新的 ID。 |
| 组件组、项目与目标构建 | 区分责任主体与构建输入。一个软件包可以包含多个目标，而 APM 包则无需进行任何构建操作。 |
| 组件组、组件、项目 | 为每个对象指定一个独特的名称，并保持生态系统相关术语的一致性。这需要对目录清单及相关文档进行同步修改。 |

<a name="decision"></a>

## 决策

使用一份包含三个不同概念的 Pkl 目录清单。

- **组件组**汇集相关组件，可以负责共享保证和测试项目。**组件组路径**标识其根目录。
- **组件**拥有独立的契约。**组件 ID** 取自唯一主项目在所属生态系统中的名称。其他项目也要注册到该组件名下。所支持的用途和受众应与成员关系和发布信息分开记录。
- **项目**由其生态系统声明。使用责任主体的类型、标识符和相对于该主体的**项目路径**来定位。

无论是独立的组件还是属于某个组件组的组件，都可以使用 `components` 这一概念进行描述。一个组件会声明其所属的 `primaryProject`，同时还可以选择性地声明其他 `additionalProjects`。而一个组件组自身的 `projects` 列表中仅包含它直接拥有的项目。

## 影响

同一个组件组中的不同组件可以使用相同的名称。调用方会保留责任主体的类型。即使项目文件保持不变，将某个辅助组件提升为独立的组件也会导致其注册信息发生变更。组件在移动过程中也可以保留原有的 ID。目录清单中的使用方必须同时采用这些新的字段格式。模式本身无法检测到缺失的文件，也无法自动推断出责任主体的类型。

## 确认方法

运行[目录清单检查](../../../06-acceptance/zh-Hans/verification/catalog/README.md)和[归属关系模型检查](../../../06-acceptance/zh-Hans/verification/README.md)。对于没有主项目的组件，以及拥有主项目的组件组，应予以拒绝。还需检查[同名组件问题](../../../06-acceptance/zh-Hans/groups.md#group-004)，并确保注册第二个测试套件时组件 ID 不会发生变更。检出目录的核对工作仍需要依赖[CLI 验收测试用例](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#project-ownership)来完成。

## 相关产物

- [组件的身份认定及技术支持承诺](../../../01-governance/zh-Hans/component-classification.md)
- [注册](../repository-layout.md#registration)
- [标识符与引用](../../../01-governance/zh-Hans/traceability.md#identifiers-and-references)

## 替代关系

本文档取代了[ADR-0007](0007-register-governed-projects-in-pkl.md)和[ADR-0008](0008-register-native-projects-with-their-owners.md)。关于责任主体在本地进行配置的决策依然有效。[ADR-0013](0013-separate-joint-contracts-from-groups.md)新增了联合契约的相关规定，并要求每个组件组至少包含一名直接成员。
