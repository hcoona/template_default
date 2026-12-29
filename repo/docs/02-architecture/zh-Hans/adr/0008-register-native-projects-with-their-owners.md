# ADR-0008 — 将原生项目注册到各自的责任主体名下

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0008-register-native-projects-with-their-owners.md) · 简体中文机器译本，请以原文为准。

## 状态

已被取代

[ADR-0009](0009-distinguish-groups-components-and-projects.md) 于 2026-12-16 替换了目录清单中的词汇及字段设置。原有的决策内容保持不变。

在[2026-12-16 日的注册评审中](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints)，维护者决定允许所有原生项目进行注册，包括辅助工具和测试脚本；此外，一个项目下允许多个项目进行注册。

## 作用域

仓库中原生项目的归属关系、身份识别以及发现机制。[目录清单字段](../repository-layout.md#registration)用于实现这一功能，而自动检出目录的验证功能目前仍属于计划中的工作内容。

## 来源

### 人类输入

[目录结构，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1)中介绍了每个项目所包含的测试内容以及跨多个项目的测试安排。而[注册评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints)则将覆盖范围的需求扩展到了内部辅助功能。

### 先前决策与约束

[ADR-0007](0007-register-governed-projects-in-pkl.md#decision)要求为每个项目 ID 选择一个原生组件组作为测试对象。[ADR-0005](0005-keep-tests-with-their-owner.md#decision)则要求在能够体现预期行为的项目或组件组中开展测试。

### 智能体提案与相关研究

在[订单示例](../../../06-acceptance/zh-Hans/groups.md#project-registrations)中，该智能体提出应将原生注册与独立治理区分开来。而[检出目录探针](../../../06-acceptance/zh-Hans/verification/catalog/README.md#probe-for-missed-registrations)则能够揭示那些仅通过目录清单评估无法发现的遗漏问题。

## 背景

一个应用程序可以引用两个库：其中一个涉及内部的构建细节，另一个则对应于受支持的产品。这两个库都包含原生项目文件。然而，仅凭引用信息，既无法判断这些库的实际责任主体，也无法确定是否存在注册缺失的情况。当某个测试用例涉及多个项目时，也会出现同样的问题。

## 决策依据

确保遗漏之处能够被及时发现，保持原生名称的权威性，并在实现细节发生变化时明确对应需求的责任主体。

## 备选方案

| 注册 | 检测遗漏项 | 对归属关系的影响 |
| --- | --- | --- |
| 仅包含主要条目 | 每个额外的构建文件都需要被解析和处理。 | 只需要进行一些小小的修改，家长就可以隐藏那些被遗漏的孩子。 |
| 每个原生项目都作为一个独立的项目来处理。 | 直接对比这两份清单即可。 | 提取辅助组件会形成另一个管理边界。针对这类组件的测试需要使用单独的项目 ID。 |
| 所有属于这些责任主体的原生项目 | 比较路径是否完全相同，并检查角色分配是否正确。 | 每个文件只能进行一次注册。辅助程序和测试脚本可以随时更改，而无需增加新的责任主体。 |

## 决策

每个原生项目都应在其对应的责任主体下进行注册。主要记录项应包含项目 ID；辅助文件和测试用例可保留其原有的名称，并被关联到其所属责任主体的作用域中。一个组件组可以直接注册测试用例，而无需先创建主要记录项。所有原生文件的路径都应以其对应的责任主体为基准进行记录，而独立的契约则应单独保存在项目中。

## 影响

移动辅助项目或测试项目可能需要进行目录清单的编辑。当一个辅助项目被赋予独立的契约时，其角色和责任主体会同时发生变更。通过注册操作，这种变更就能被系统识别出来，即使相关文件的位置没有发生变化。对于纯配置文件和测试夹具而言，其实并不需要在目录清单中进行任何记录。不过，要确定哪些文件真正属于某个项目，仍然需要具备相关的生态系统知识，并对那些存在歧义的情况进行逐一评审。

## 确认方法

运行[模式测试](../../../../tests/test_catalog.py)和[归属关系检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#declaration-discovery)。尝试在移除了辅助注册功能的情况下，以及在一个组件组被某个参与者声明为所属组的情况下，执行[CLI 测试用例](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#project-ownership)。在这两种情况下，验证过程都必须失败，且主 ID 不得发生任何变化。

## 相关产物

- [注册与发现需求](../../../03-requirements/zh-Hans/groups.md#group-005)
- [目录清单](../../../../verification/catalog/example.pkl)

## 替代关系

该方案对[ADR-0007](0007-register-governed-projects-in-pkl.md)进行了扩展，以涵盖更多的原生项目。

[ADR-0009](0009-distinguish-groups-components-and-projects.md) 文件优先于本决策。
