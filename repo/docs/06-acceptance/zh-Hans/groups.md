# 组件组验收场景

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../groups.md) · 简体中文机器译本，请以原文为准。

这些场景描述了与目录清单语法无关的归属关系及发现机制。每种变体都是从所给出的示例出发进行描述的。

假设存在这样一个组件组 `Checkout`：其中包含两个私有应用程序 `Orders` 和 `Billing`，一个公共库 `Checkout.Client`，以及一个私有 APM 包 `checkout-review`。另一个组件组 `Pricing` 则拥有资源 `TaxRates`。

## GROUP-001

通过 [Group](../../../verification/catalog/Catalog.pkl) 细化 [GROUP-001](../../03-requirements/zh-Hans/groups.md#group-001)。组件组的成员关系是由包含它的组件映射来确定的，而不是由依赖关系来决定的。

TLA+: [DirectGroups](../../../specs/GroupOwnership.tla) → [DirectMembership](../../../verification/CheckGroupOwnership.cfg)

请查看[直接会员资格](../../03-requirements/zh-Hans/groups.md#group-001)相关信息。所有变体都应以原始示例为起点进行尝试。

| 变体 | 预期观测结果 |
| --- | --- |
| 查找 `Checkout` 及它的四个成员 | 这四个成员都是可被发现的，且每个成员都指向 `Checkout`。 |
| 添加一个独立的库 | 即使没有组件组，它的标识也是有效的。 |
| 在保留相同测试套件的前提下，移除某个组件组中的最后一个直接依赖组件 | 应拒绝空组件组。[联合契约](joint-contracts.md#joint-001)属于一种独立的责任主体类型。 |
| 让 `Orders` 模块使用 `TaxRates` 数据，并在测试中验证这一功能的正确性。 | `TaxRates` 仍然只属于 `Pricing` 模块。 |
| 将 `Orders` 声明为这两个组件组的直接成员 | 无论评审者首先遇到的是哪条声明，这种冲突都是显而易见的。 |
| 将 `Checkout.Client` 移至另一个组件组中 | 该组件的 ID 保持不变，此次转让并不会引发任何发布决策的变更。 |

## GROUP-002

通过 [shared behavior](../../02-architecture/zh-Hans/documentation-layout.md) 细化 [GROUP-002](../../03-requirements/zh-Hans/groups.md#group-002)。该组件组承担着共同的职责，所有参与者都与这一职责紧密相关。

TLA+: [RequirementsFor](../../../specs/GroupOwnership.tla) → [SharedRequirement](../../../verification/CheckGroupOwnership.cfg)

对于[组件组保证](../../03-requirements/zh-Hans/groups.md#group-002)来说，假设 `Checkout` 承诺只有当 `Billing` 记录了相应的收费信息后，该订单才会被标记为已支付。

从任意一个应用程序开始，都可以找到相同的需求——即延迟收费的验收用例，以及该组合模型中所规定的相关属性。如果有一条跟踪记录显示在收费之前订单就已经完成支付，那么这就违反了该属性规定；而如果有一条跟踪记录先记录了收费操作，那么就符合这一排序规则。在这个模型中，既不需要客户端库，也不需要 APM 插件来参与处理这些逻辑。

在配置了两位参与者的相关参数后，运行[联合模型测试夹具](../../../tests/test_ownership.py)。如果从搜索范围内移除某位参与者，其相关数据导入操作应保持未完成状态；更改“Billing”的收费规则后，查询结果必须发生相应变化；同时，系统中不能存在同名但功能不同的模块，以免这些模块掩盖已修改的规则所带来的影响。

## GROUP-003

通过 [Tests](../../01-governance/zh-Hans/component-classification.md) 细化 [GROUP-003](../../03-requirements/zh-Hans/groups.md#group-003)。测试套件的位置决定了其责任主体，而非被使用的组件本身。

TLA+: [OwnedBy](../../../specs/GroupOwnership.tla) → [OwnershipAndCoverage](../../../verification/CheckGroupOwnership.cfg)

比较这些测试项目中的[归属关系与覆盖范围](../../03-requirements/zh-Hans/groups.md#group-003)值。

| 测试项目 | 被测试的保证项 | 责任主体 | 被测试的组件 |
| --- | --- | --- | --- |
| `Orders.UnitTests` | 指令输入验证 | `Orders` | `Orders` |
| `Orders.IntegrationTests` | Orders API 能够正确地报告被拒绝的支付请求。 | `Orders` | `Orders`, `Billing` |
| `Checkout.EndToEndTests` | [付费订单保证](#group-002) | `Checkout` | `Orders`, `Billing` |

查询属于 `Orders` 组件的测试时，会得到前两个项目；而查询涉及 `Billing` 功能的测试时，则会得到后两个项目。即使某个组件本身没有自己的测试用例，这两种查询结果也必须能够被区分开来。

## GROUP-004

通过 [ReadLocal](../../../../scopes/eng/src/Checkout.cs) 细化 [GROUP-004](../../03-requirements/zh-Hans/groups.md#group-004)。在确定项目的具体性质之前，应先解决最接近的边界问题。

TLA+: [LocalOwners](../../../specs/GroupOwnership.tla) → [NestedScopes](../../../verification/CheckGroupOwnership.cfg)

请检查[嵌套归属关系](../../03-requirements/zh-Hans/groups.md#group-004)。以 `Orders` 中包含一个独立支持的公共库 `Rules` 为例，进一步拓展这个案例。为该公共库定义一个需求、相应的模型、验证输入数据以及测试用例。假设在父产品中不会刻意包含测试文件或子模块的源代码。所有后续案例都应以此示例为起点进行展开。

| 变体 | 预期观测结果 |
| --- | --- |
| 列出每个作用域所拥有的产物 | `Rules` 负责管理这四个新增组件。三个原有的测试套件仍由 [GROUP-003](#group-003) 所在的责任主体负责管理；而这两个新增组件则直接归 `Checkout` 所有。 |
| 将整个 `Orders` 组件组移出该组件组。 | 这两个组件都不属于任何组件组，它们各自的产物会随它们一同存在。“付费订单需求”及其对应的测试套件仍属于 `Checkout`。请重新检查与这些参与者相关的引用内容。 |
| 只需将 `Rules` 的访问权限设置为私有即可。 | 该库仍保持其原有的责任主体、组件组及测试责任主体设定，其测试规则也依旧有效。 |
| 删除 `Rules` 项目的主项目文件，但保留其测试文件。 | 报告一个尚未解决的问题：无论是 `Orders` 组件还是 `Checkout` 组件，其对应的测试用例都尚未被编写。 |
| 将名为 `Checkout` 的组件添加到同名的组件组中。 | 通过这种区分方法，可以明确哪些测试属于某个组件组，哪些测试属于该组件本身。 |
| 修改父库的[MSBuild 覆盖设置](../../02-architecture/zh-Hans/repository-layout.md#msbuild-imports) | 请检查这两条导入路径。只有目标库才应该应用这些覆盖设置。如果将相同的覆盖配置放在其源代码目录之上，那么在测试、辅助函数以及子模块的运行过程中，很可能会出现意外的继承现象。 |
| 为父类和子类分别提供不同的实现方式。将一个文件添加到父类实现中，将另一个文件添加到子类实现中。 | 检查父模块的编译输入文件或包内容。这两种文件都不会通过隐式发现机制被纳入最终产品中。在[Python 档案](../../../tests/test_component_layout.py)中，可以查看父模块的字节数据及其名称。 |
| 分别选择位于作用域 `scopes/Orders` 以及 `scopes/Orders/scopes/Rules` 下的这两个组件的检测目录中的测试用例，同时也要选择作用域 `scopes/Checkout` 下的测试用例。 | 每次运行仅会收集属于其自身作用域的测试套件。需要对比收集到的测试用例，包括那些在不同作用域中具有相同文件名的测试用例。 |
| 仅删除 `scopes/Checkout/scopes/Orders/tests/` 目录。 | `Orders` 没有对应的测试套件。因此，在为其编写测试用例时，绝不能将子对象的测试用例视为父对象的测试用例。 |
| 将 `scopes/Orders/scopes/Rules` 从组件组映射中移出，将其单独放入 `scopes/Checkout/scopes/Orders/scopes/Rules` 这一独立映射中，同时确保相关文件的位置不变。 | 即使每次注册都是唯一的，也要拒绝那些会员资格信息不匹配的情况。 |
| 将任何责任主体注册到另一责任主体的直接 `tests/` 目录下或该目录之下。 | 拒绝接受这种相互矛盾的边界设定。请分别检查[目录和文件的查找结果](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#catalog-boundaries)；[测试代码及辅助函数的注册信息](#project-registrations)仍然有效。 |

使用[原生工具探针](verification/component-layout.md)来检查每种工具实际选择了哪些测试用例。在移动某个测试套件时，需要比较移动前后各测试用例的名称及执行结果，包括那些被跳过的测试用例。

## GROUP-005

通过 [contracts](../../../verification/catalog/Catalog.pkl) 细化 [GROUP-005](../../03-requirements/zh-Hans/groups.md#group-005)。按照责任主体和使用情况对各项声明进行对比分析，从而区分那些未得到履行的承诺与那些属于私密性质的承诺。

TLA+: [Audience](../../../specs/CatalogReview.tla) → [PerUseAudience](../../../verification/CheckCatalogReview.cfg)

请参阅[发现与策略选择](../../03-requirements/zh-Hans/groups.md#group-005)相关内容。每个变体都应从一个私有的 Node.js 工作区开始构建，该工作区需明确列出其成员构成，并且不能拥有独立的包入口点。该组件组的客户端会暴露一个公共库以及一个内部命令；其应用程序则在另一个子目录中注册了一个用于构建的内部辅助工具。只有客户端和应用程序才被视为主项目。

### 发现

| 变体 | 预期观测结果 |
| --- | --- |
| 为这个工作区指定一个包名。 | 保留两个主要注册记录和一个辅助注册记录。只有客户端和应用程序拥有组件 ID，而工作区仅使用这些组件 ID。 |
| 将一个有作用域的 Node.js 包放置在一个名为 `Client` 的目录中。 | 该组件的作用域保持不变，它不会属于任何额外的组件组。 |
| 删除该应用程序的主要项目文件，但保留辅助文件。 | 请报告丢失的文件。辅助工具无法提供替代文件。 |
| 将两个组件的 Python 项目分别命名为 `order.parser` 和 `Order_Parser` | 即使在不同的组件组中，经过归一化处理后，也应拒绝这种碰撞情况。 |
| 在应用程序的顶层或内部添加一个独立的组件 | 在同一变更记录中注册其主组件。嵌套组件会保留自身的 ID 和测试用例。 |
| 为该辅助工具提供独立的支持保障，而无需为其添加任何文件。 | 将辅助注册替换为属于该组件的主项目。其原生名称现在会生成一个组件 ID。如果同时保留这两种注册方式，将会导致问题。 |
| 在不进行注册的情况下构建一个内部构建项目 | 报告具体文件。其父目录和使用该文件的构建都不能代替注册。 |

<a name="project-registrations"></a>

### 项目注册

请使用[订单与检出目录测试套件](#group-003)。从文件本身及其责任主体这两个角度，分别查找其中包含的所有声明。以下路径均以责任主体为基准进行相对定位。

| 责任主体 | 项目路径 | 是否提供了组件 ID？ |
| --- | --- | --- |
| 组件 `Orders` | `src/Orders.csproj` | 是的，`Orders` |
| 组件 `Orders` | `Rules/Orders.Rules.csproj` | 不 |
| 组件 `Orders` | `tests/Orders.UnitTests/Orders.UnitTests.csproj` | 不 |
| 组件 `Orders` | `tests/Orders.IntegrationTests/Orders.IntegrationTests.csproj` | 不 |
| 组件 `Orders` | `tests/Orders.TestUtilities/Orders.TestUtilities.csproj` | 不 |
| 组件组 `Checkout` | `tests/Checkout.EndToEndTests/Checkout.EndToEndTests.csproj` | 不 |

这两个测试套件都引用了 `Orders.TestUtilities` 这个库，而该库本身并不包含任何测试用例。这三处引用都被列在同一个列表中。我们需要在不移动该库也不改变其责任主体的情况下，为它添加一个测试用例。同时，目录清单和组件 ID 也保持不变。

即使该测试套件包含了两个组件，它仍然属于同一个组件组。如果删除其中任何一个组件的注册信息，就会在该文件中产生错误。如果仅重新命名辅助组件并更新其注册信息，那么该组件的 ID 并不会发生任何变化。

对于单个检出目录的行为，可参考[CLI 验收用例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-002)。

### 支持承诺

| 变体 | 预期观测结果 |
| --- | --- |
| 只需将客户端库的访问权限设置为私密即可。 | 客户端放弃了公共库的选择，因此该命令变为私有的。ID、组件组、源代码位置以及测试环境均保持不变。 |
| 忽略库的使用者，仅保留该私有命令。 | 一项要求图书馆读者报告缺失信息的政策。仅靠命令以及各种发布选项是无法填补这一空缺的。 |
| 仅更改发布设置即可。 | 支持承诺也没有发生变化。 |

<a name="comparing-revisions"></a>

### 比较各修订版本

对于每种变体，都应使用与已注册客户相同的有效基础信息。

| 候选修订版本 | 预期观测结果 |
| --- | --- |
| 将该客户端移至另一个组件组，同时保留其组件 ID 不变。 | 会员资格变更。客户仍保留其身份标识及已进行的测试结果，未出现任何成员被移除的情况。 |
| 仅更改目标读者群体或发布标志即可。 | 没有任何 ID 被添加或删除。 |
| 在保持客户文件仍保存在已注册的父目录中的同时，删除该客户的注册信息。 | 通过对所有责任主体的清单进行对比，可以发现那份丢失的 ID。发现程序仍需对剩余的清单进行处理。 |
| 仅更改组件 ID | 原有的 ID 会消失，一个新的 ID 会出现。需要另行操作来完成重命名操作。 |
| 无法读取两个目录清单中的一个，或者无法确定哪个项目是主项目 | 这种比较并没有得出明确的结论。因此，不要将所有之前的组件都视为已被移除。 |
| 成功处理了候选版本清单为空的情况 | 所有之前的编号均已消失。这种对比并不能说明这些删除行为是否是故意为之。 |
