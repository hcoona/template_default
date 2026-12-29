# ADR-0005 — 确保测试由相应的责任主体负责执行

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0005-keep-tests-with-their-owner.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者在 [2026-12-15 布局评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints) 中采纳了方案 B。

关于本决策中各责任主体的当前名称，请参见 [ADR-0009](0009-distinguish-groups-components-and-projects.md#decision)。

## 适用范围

本决策的作用域涵盖项目或组件组为其自身需求维护测试用例的场景。[ADR-0007](0007-register-governed-projects-in-pkl.md) 探讨了如何在检出目录中识别这些测试用例的责任主体。

## 资料来源

### 人工输入

[目录结构与项目分组，第一轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1) 第 2 至 4 段介绍了跨类别组件组、重叠的测试覆盖情况以及共享规范。

### 先前的决策与约束

即使项目属于某个组件组或包含其他项目，每个测试套件也必须有明确的责任主体。

### 智能体的提议与研究

智能体提出了以下方案 A 和方案 B。[组件组模型](../../../../specs/GroupOwnership.tla) 独立于路径描述归属关系，而 [原生工具探测](../../../06-acceptance/zh-Hans/verification/component-layout.md) 用于检查将测试与原生项目并列放置的效果。

## 背景

两个测试可针对 Orders 和 Billing 验证不同的保证，其中一项属于 Orders，另一项属于 Checkout。若将第二个测试套件分配给任一应用程序，则会掩盖该共享需求。

## 决策驱动因素

无需通过测试套件的名称或依赖关系来推测其责任主体；避免将测试纳入隐式的构建或打包输入中；对比调整项目归属后的影响。

## 考虑过的方案

| 测试安排 | 如何确定责任主体 | 是什么在驱动变更 |
| --- | --- | --- |
| 将 `tests/<project-id>/` 与 `group-tests/` 分离存放 | 源文件应位于相同的布局根目录下，或通过独立目录来标识其所属组。 | 项目测试路径在重新分类后依然有效；迁移操作会分别处理源代码与测试。 |
| A. 项目内部的 `tests/` 目录与 `group-tests/` 目录 | 使用包含该项目或组的目录，但两者需使用不同的目录名称。 | 无论哪种情况，均有一个项目子树会发生移动。 |
| B. 责任主体本地的 `tests/` 目录 | 直接使用包含该测试根目录的项目或组件组。 | 与选项 A 的操作方式相同：无论在何种作用域下，使用相对路径均有效。 |

<a name="decision"></a>

## 决策

采用方案 B：根据实际需求，为每个组件组和项目指定相同的本地路径，包括 `docs/`、`specs/`、`verification/` 和 `tests/`。一个测试套件可覆盖多个项目，其责任主体即为承诺该行为的作用域。`tests/` 目录下的名称属于该测试套件责任主体的本地命名空间。

例如，在扁平布局下，该组件组及另外两个应用程序可采用如下路径结构：集成测试和端到端测试均涉及 Orders 和 Billing。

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

解析 `tests/` 前需先确定责任主体。测试套件归属于包含其本地测试根目录的作用域。测试内的测试夹具不构成项目，未解决的子项无法将其测试传递给父项。

## 后果

转移操作会同时移动项目及其测试，与责任主体相关的相对链接保持稳定。若仅将测试套件移至另一责任主体的 `tests/` 下，则推断出的责任主体将发生变化。评审时必须检查引用的需求是否依然有效；仅凭已执行的项目列表无法检测此错误。

移动测试后，需检查原生构建和包构建的输入。例如，.NET 项目文件可位于 `src/` 旁，而独立的 `tests/` 树则另置一处。[相关探针](../../../06-acceptance/zh-Hans/verification/component-layout.md) 说明了为何合适的边界划分取决于生态系统。

嵌套组件组及包含不同责任主体测试套件的原生测试项目布局方案尚待确定。

## 确认

检查 [两个具有相同参与者的测试套件](../../../06-acceptance/zh-Hans/groups.md#group-003) 与示例的对应关系。对于 [嵌套场景](../../../06-acceptance/zh-Hans/groups.md#group-004)，在 `Orders` 下添加 `Rules`。验证 `Rules.Tests` 属于 `Rules`，且将其项目树复制到测试夹具中不会增加责任主体。

[模型检查](../../../06-acceptance/zh-Hans/verification/README.md)用于确认在边界范围已明确的情况下各元素之间的归属关系。原生探针则会针对选定的构建和包输入进行检测。[CLI 测试](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)则通过检出目录来验证项目各元素的归属关系是否正确。

## 相关工件

- [组件组需求](../../../03-requirements/zh-Hans/groups.md)
- [文档结构](../documentation-layout.md#components-and-tests)
- [工程 CLI 作用域](../../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md)

## 替代关系

本文件取代了[ADR-0001](0001-locate-tests-by-project-id.md)。
