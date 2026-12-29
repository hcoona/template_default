# ADR-0005 — 将测试与其责任主体放在一起

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0005-keep-tests-with-their-owner.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

在[2026-12-15 的布局评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints)中，该维护者选择了选项 B。

关于本决策中列出的各责任主体当前名称，请参阅[ADR-0009](0009-distinguish-groups-components-and-projects.md#decision)。

## 作用域

项目中某个组件组用于存放其自身需求对应的测试用例。[ADR-0007](0007-register-governed-projects-in-pkl.md)文档探讨了如何在检出目录中明确指定这些需求对应的责任主体。

## 来源

### 人类输入

[目录结构，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1)中第 2 至 4 段介绍了组件组、重叠的测试覆盖范围以及共享的规范文件。

### 先前决策与约束

即使一个项目属于某个组件组或包含其他项目，每个测试套件也都需要有一个明确的负责主体。

### 智能体提案与相关研究

该智能体提出了以下两种方案。[组件组模型](../../../../specs/GroupOwnership.tla)能够独立于具体路径来描述归属关系，而[原生工具检测方法](../../../06-acceptance/zh-Hans/verification/component-layout.md)则用于验证在原生项目中添加测试代码所带来的实际效果。

## 背景

有两个测试可以同时测试订单处理和计费功能，但它们分别针对不同的保证条件进行验证。其中一个测试属于订单处理模块，另一个则属于检出目录模块。如果将第二个测试套件应用于任意一个应用程序，就会导致那些被两个模块共用的需求被忽略。

## 决策依据

无需通过测试套件的名称或依赖关系来猜测其责任主体。避免将测试包含在隐式的构建或打包过程中。对比项目位置调整所带来的影响。

## 备选方案

| 测试位置 | 如何确定责任主体 | 需要移动的内容 |
| --- | --- | --- |
| 将 `tests/<project-id>/` 与 `group-tests/` 分开处理 | 可以通过相同的布局根目录来匹配相应的源文件，或者通过其独立的目录来识别该组件组。 | 项目测试路径在重新分类后依然有效。迁移操作会将源代码与测试文件分开处理。 |
| A. 项目本地的 `tests/` 组件组与 `group-tests/` 组件组 | 可以使用这些组件组，其中每个组件组都使用不同的目录名称。 | 无论哪种情况，都有一个项目子树会发生移动。 |
| B. 责任主体本地的 `tests/` 目录 | 立即使用包含测试根目录的该组件组。 | 与选项 A 相同的操作方式。无论在哪种作用域中，使用相对路径都是可行的。 |

<a name="decision"></a>

## 决策

建议采用方案 B。根据实际需求，为每个组件组及项目指定相同的 `docs/`、`specs/`、`verification/` 和 `tests/` 作用域路径。一个测试套件可以包含多个项目，其责任主体即为该测试套件所对应的那个作用域。`tests/` 目录下的文件名称仅对该测试套件的责任主体具有局部意义。

例如，在采用扁平布局的情况下，该组件组以及另外两个应用程序可以具有如下路径结构。无论是集成测试还是端到端测试，都会涉及到“订单”和“计费”这两个功能模块。

```text
Checkout/
    docs/06-acceptance/
    specs/
    verification/
    tests/Checkout.EndToEndTests/
    Orders/
        src/Orders.csproj
        tests/Orders.UnitTests/
        tests/Orders.IntegrationTests/
    Billing/
```

在解析 `tests/` 目录之前，首先需要确定其责任主体。该测试套件属于其中包含它的那个作用域；测试中的测试夹具并不会启动一个新的项目；未解决的子测试套件无法将其测试用例传递给它的父测试套件。

## 影响

迁移操作会同时移动项目及其对应的测试套件。与责任主体相关的链接地址保持不变；但如果仅将某个测试套件移至另一责任主体的 `tests/` 目录下，那么该测试套件的责任主体信息将会发生改变。在评审过程中，务必检查相关需求是否仍然正确。目前，现有的项目管理工具无法检测到这种错误。

在迁移测试代码后，需要检查原生构建及打包相关配置。例如，.NET 项目文件可以存放在 `src/` 目录中，而测试代码则可以单独放在 `tests/` 目录中。[相关研究资料](../../../06-acceptance/zh-Hans/verification/component-layout.md)说明了为何合适的目录结构会因开发生态系统不同而有所差异。

关于如何将包含不同责任主体所开发的测试套件的原生测试项目组织成组件组，并对其进行安排，目前尚无定论。

## 确认方法

请将[这两组参与人员完全相同的测试套件](../../../06-acceptance/zh-Hans/groups.md#group-003)与示例进行对比。对于[嵌套场景](../../../06-acceptance/zh-Hans/groups.md#group-004)，需要在 `Orders` 下添加 `Rules` 字段。同时要确认 `Rules.Tests` 确实属于 `Rules` 类别，并且将其项目结构复制到测试夹具中时，不会为该测试套件分配新的责任主体。

[模型检查](../../../06-acceptance/zh-Hans/verification/README.md)针对已确定边界的情况，用于验证归属关系是否正确。原生探针则会检测选定的构建输入项和包文件。而[CLI 测试](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)则会在检出目录的环境中，验证项目的发现机制及归属关系判断是否准确。

## 相关产物

- [组件组需求](../../../03-requirements/zh-Hans/groups.md)
- [文档布局](../documentation-layout.md#components-and-tests)
- [工程作用域 CLI](../../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md)

## 替代关系

本文档取代了[ADR-0001](0001-locate-tests-by-project-id.md)。
