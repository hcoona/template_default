# 组件组验收场景

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../groups.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

这些场景描述了独立于项目总表语法的归属关系与信息发现机制。每种变体均从其所述示例出发。

假设存在一个名为 `Checkout` 的组件组，包含两个私有应用 `Orders` 和 `Billing`，一个公共库 `Checkout.Client`，以及一个私有 APM 包 `checkout-review`。另一个组件组 `Pricing` 拥有 `TaxRates`。

## GROUP-001

通过 [Group](../../../verification/catalog/Catalog.pkl) 细化 [GROUP-001](../../03-requirements/zh-Hans/groups.md#group-001)。组件组的成员关系由外围组件映射声明，而非依赖关系。

TLA+: [DirectGroups](../../../specs/GroupOwnership.tla) → [DirectMembership](../../../verification/CheckGroupOwnership.cfg)

检查 [直接成员资格](../../03-requirements/zh-Hans/groups.md#group-001)。每个变体均从原始示例开始。

| 变体 | 预期观测结果 |
| --- | --- |
| 查找 `Checkout` 及其四个成员。 | 所有四个成员均可被发现，且均指向 `Checkout`。 |
| 添加一个独立的库 | 即使没有组件组，其身份也是有效的。 |
| 在保留共享测试套件的前提下，移除组件组的最后一个直接组件。 | 拒绝空组件组。[联合契约](joint-contracts.md#joint-001) 是独立的责任主体类型。 |
| 让 `Orders` 模块使用 `TaxRates` 数据，并在测试中对其进行验证。 | `TaxRates` 仍仅属于 `Pricing`。 |
| 将 `Orders` 声明为这两个组件组的直接成员。 | 无论审核人员首先遇到哪一项声明，该冲突均显而易见。 |
| 将 `Checkout.Client` 移至另一个组件组。 | 其组件 ID 保持不变。此次迁移不会引发任何发布决策。 |

## GROUP-002

通过 [共享行为](../../02-architecture/zh-Hans/documentation-layout.md) 细化 [GROUP-002](../../03-requirements/zh-Hans/groups.md#group-002)。该组件组承担唯一的共享义务，参与者均回溯至该义务。

TLA+: [RequirementsFor](../../../specs/GroupOwnership.tla) → [SharedRequirement](../../../verification/CheckGroupOwnership.cfg)

关于 [组件组保证](../../03-requirements/zh-Hans/groups.md#group-002)，假设 `Checkout` 承诺：仅在 `Billing` 记录匹配收费后，订单方可被标记为已支付。

从任一应用程序出发，定位相同的需求、延迟收费的验收用例以及组合模型中的性质。若追溯显示收费前订单已支付，则违反该性质；若追溯显示先记录收费，则满足此顺序约束。在此模型中，客户端库与 APM 包均无需扮演角色。

运行[联合模型测试夹具](../../../tests/test_ownership.py)，同时确保两位参与者的配置均已正确设置。如果从搜索范围内移除某位参与者，其相关导入配置必须保持未解决状态；更改“Billing”的收费规则后，测试结果必须发生相应变化；同名但属于不同模块的组件，不得掩盖已修改的规则设置。

## GROUP-003

通过 [测试](../../01-governance/zh-Hans/component-classification.md) 细化 [GROUP-003](../../03-requirements/zh-Hans/groups.md#group-003)。测试套件的位置决定责任主体，而非受测组件集合。

TLA+: [OwnedBy](../../../specs/GroupOwnership.tla) → [OwnershipAndCoverage](../../../verification/CheckGroupOwnership.cfg)

比较这些测试项目的 [归属关系与覆盖情况](../../03-requirements/zh-Hans/groups.md#group-003)。

| 测试项目 | 待测保证 | 责任主体 | 被执行的组件 |
| --- | --- | --- | --- |
| `Orders.UnitTests` | 顺序输入校验 | `Orders` | `Orders` |
| `Orders.IntegrationTests` | Orders API 能够正确报告支付被拒绝的情况。 | `Orders` | `Orders`, `Billing` |
| `Checkout.EndToEndTests` | [付费订单保证](#group-002) | `Checkout` | `Orders`, `Billing` |

查询归属于 `Orders` 的测试用例会返回前两个项目；查询执行 `Billing` 的测试用例会返回后两个项目。即使某个组件自身没有专属测试用例，这两种查询也必须能够区分开来。

## GROUP-004

通过 [ReadLocal](../../../../scopes/eng/src/Checkout.cs) 细化 [GROUP-004](../../03-requirements/zh-Hans/groups.md#group-004)。在考虑项目身份之前，先解析最近的边界。

TLA+: [LocalOwners](../../../specs/GroupOwnership.tla) → [NestedScopes](../../../verification/CheckGroupOwnership.cfg)

检查[嵌套归属](../../03-requirements/zh-Hans/groups.md#group-004)。以在 `Orders` 内部扩展一个独立支持的公共库 `Rules` 为例。为该库定义需求、模型、验证输入及测试用例。假设父产品中不包含测试文件或子源代码的刻意引入。所有用例均以此示例为起点。

| 变体 | 预期观测结果 |
| --- | --- |
| 列出每个作用域所拥有的工件 | `Rules` 拥有全部四个新增项。原有的三个测试套件保留 [GROUP-003](#group-003) 中的责任主体。这两个组件均直接隶属于 `Checkout`。 |
| 将整个 `Orders` 子树移出该组。 | 这两个组件均不属于任何组，其各自的工件紧随其后；“付费订单”需求及其测试套件仍保留在 `Checkout` 中。请重新检查对参与者的引用。 |
| 仅将 `Rules` 改为私有。 | 该库保留其身份、组件组及测试责任主体。其测试仍沿用测试规则。 |
| 删除 `Rules` 主项目文件，并保留其中的测试。 | 报告未解决的组件问题：`Orders` 与 `Checkout` 均未获取到其测试。 |
| 将名为 `Checkout` 的组件添加至同名的组件组中。 | 查找机制可区分归属于组件的测试与归属于组件组的测试。 |
| 修改父库的 [MSBuild 覆盖设置](../../02-architecture/zh-Hans/repository-layout.md#msbuild-imports)。 | 检查两条导入链。仅目标库应接收其覆盖配置。若将相同的覆盖配置置于其源目录之上，则必须在测试、辅助函数及子评估中暴露出意外的继承行为。 |
| 为父组件与子组件提供不同的实现。向父组件实现添加一个文件，向子组件实现添加另一个文件。 | 检查父组件的编译输入或包内容。这两个文件均不应通过隐式发现机制进入产物。在 [Python 归档](../../../tests/test_component_layout.py) 中，需核对父模块的字节数据及其名称。 |
| 分别选择位于组件组相对路径 `scopes/Orders` 和 `scopes/Orders/scopes/Rules` 下的两个成员测试，以及组件组 `scopes/Checkout` 的测试。 | 每次运行仅收集其自身的测试套件。对比收集到的用例，包括在不同作用域中文件名相同的用例。 |
| 仅删除 `scopes/Checkout/scopes/Orders/tests/`。 | `Orders` 无本地测试套件。对其测试的请求绝不应将子组件的测试计入父组件。 |
| 将 `scopes/Orders/scopes/Rules` 从组映射移至独立映射，路径为 `scopes/Checkout/scopes/Orders/scopes/Rules`，且不移动文件。 | 即使每个注册都是唯一的，也要拒绝成员身份不匹配的情况。 |
| 将任何责任主体注册为另一责任主体直接下属的 `tests/` 成员。 | 拒绝存在冲突的边界。需分别检查 [目录和文件查找](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#catalog-boundaries)，[测试和辅助注册](#project-registrations) 保持有效。 |

使用 [原生工具探针](verification/component-layout.md) 检查每个工具实际选择的内容。移动测试套件时，对比移动前后用例名称和结果，包括被跳过的用例。

## GROUP-005

通过 [contracts](../../../verification/catalog/Catalog.pkl) 细化 [GROUP-005](../../03-requirements/zh-Hans/groups.md#group-005)。按责任主体和使用场景比较声明，区分缺失的承诺与私有声明。

TLA+: [Audience](../../../specs/CatalogReview.tla) → [PerUseAudience](../../../verification/CheckCatalogReview.cfg)

检查 [发现和策略选择](../../03-requirements/zh-Hans/groups.md#group-005)。每个变体从一个私有的 Node.js 工作区开始，该工作区显式列出成员且没有独立的包入口点。组的客户端暴露公共库和内部命令；其应用程序在单独的子目录中拥有已注册的内部构建辅助工具。只有客户端和应用程序是主项目。

### 发现

| 变体 | 预期观测结果 |
| --- | --- |
| 为该工作区指定一个包名 | 保留两个主要注册项和一个辅助注册项。仅客户端和应用程序拥有组件 ID，工作区仅消费这些组件 ID。 |
| 将一个具有作用域的 Node.js 包放置于名为 `Client` 的目录中 | 组件 ID 保持其作用域，不贡献任何额外的组件组。 |
| 删除应用程序的主项目文件，但保留辅助项。 | 报告缺失的文件。辅助项无法提供替代身份。 |
| 为两个组件分别指定 Python 项目名称 `order.parser` 和 `Order_Parser` | 即使在不同的组件组中，归一化后若发生冲突也应予以拒绝。 |
| 在应用程序顶层或内部添加一个独立组件 | 在同一变更中注册其主项目。该嵌套组件保留其自身 ID 及测试用例。 |
| 为辅助项提供独立的支持承诺，而无需附加任何文件。 | 将辅助注册替换为属于其自身组件的主项目。该组件的原生名称现在可作为组件 ID 使用。同时保留这两种注册方式会导致失败。 |
| 在未注册的情况下构建内部项目 | 请报告确切文件。其上级目录以及使用该文件的构建均无法提供注册信息。 |

<a name="project-registrations"></a>

### 项目注册

请使用 [Orders and Checkout suites](#group-003)。需从文件及其责任主体两个方向进行双向查找。以下所有路径均以责任主体为基准的相对路径。

| 责任主体 | 项目路径 | 是否提供组件 ID？ |
| --- | --- | --- |
| 组件 `Orders` | `src/Orders.csproj` | 是的，`Orders` |
| 组件 `Orders` | `Rules/Orders.Rules.csproj` | 否 |
| 组件 `Orders` | `tests/Orders.UnitTests/Orders.UnitTests.csproj` | 否 |
| 组件 `Orders` | `tests/Orders.IntegrationTests/Orders.IntegrationTests.csproj` | 否 |
| 组件 `Orders` | `tests/Orders.TestUtilities/Orders.TestUtilities.csproj` | 否 |
| 组件组 `Checkout` | `tests/Checkout.EndToEndTests/Checkout.EndToEndTests.csproj` | 否 |

两个 Orders 测试套件均引用了 `Orders.TestUtilities` 库，该库自身不包含任何测试。所有三项声明均出现在同一列表中。请在不移动该库或更改其责任主体的前提下向其中添加测试。目录和组件 ID 保持不变。

即使该测试套件涉及两个成员，它仍属于该组件组。删除任意一项注册都会导致该文件报错。仅重命名辅助成员并更新其注册信息，组件 ID 保持不变。

对于单个检出目录的操作行为，请参考[CLI 验收用例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-002)。

### 支持承诺

| 变体 | 预期观测结果 |
| --- | --- |
| 仅将客户端库的受众范围改为私有。 | 客户端放弃了对公共库的选择，其命令保持私有。标识符、组件组、源代码位置及测试位置均保持不变。 |
| 省略库受众范围，保留私有命令。 | 一项要求库受众报告缺失信息的策略。命令及任何发布标志均无法填补该缺口。 |
| 仅更改发布设置。 | 支持承诺未发生变更。 |

<a name="comparing-revisions"></a>

### 比较修订版

每种变体均使用与已注册客户端相同的有效基线。

| 候选修订版。 | 预期观测结果 |
| --- | --- |
| 将客户端移至另一组件组，同时保留其组件 ID。 | 成员变更：客户端保留其身份标识及测试数据，未报告任何移除操作。 |
| 仅更改库受众范围或发布标志。 | 未添加或移除任何 ID。 |
| 在保留客户端文件位于已注册父组件组内的情况下，撤销该客户端的注册。 | 对比所有责任主体的项目枚举列表可发现缺失的 ID，发现过程仍需处理剩余的声明文件。 |
| 仅更改组件 ID | 原有的 ID 消失，新的 ID 出现。需另行建立重命名意图。 |
| 无法读取两个项目总表中的任一表，或无法解析主项目。 | 比较结果无法确定。切勿将所有先前组件报告为已移除。 |
| 成功解析明确为空的候选对象枚举列表。 | 所有先前 ID 均已缺失。此次比较未说明这些移除是否出于故意。 |
