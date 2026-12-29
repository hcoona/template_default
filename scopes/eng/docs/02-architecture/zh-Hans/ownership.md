# 统一解析归属关系

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ownership.md) · 简体中文机器译本，请以原文为准。

在通过验证的检出目录中，向 `scopes/review-adr/Client/package.json` 文件中添加一个未注册的、带有名称的包。此时，对该清单进行的验证以及直接查询应该都会失败；而查询 `scopes/review-adr/tests/test_install.py` 时，仍然能够获取到其责任主体信息。[本地查找场景](../../06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict) 测试涵盖了上述三种观测结果。

这些命令在归属关系决策上具有共同性。每个命令都会自行选择所需的作用域进行观测。如果为每次查找操作都生成完整的清单，那么测试查询就会依赖于一个与之无关的目录。而如果允许每个命令自行解读清单内容，那么它们对于同一个文件可能会得出不同的判断结果。

<a name="shared-responsibilities"></a>

## 共同承担的责任

每次调用都会使用来自某个稳定检出目录的观测结果。在[这两种执行模式](#delivery)中，这些职责均由 CLI 负责承担。

| 责任 | 输入与输出结果 | 失效边界 |
| --- | --- | --- |
| 检出目录访问权限 | 解决[路径及文件观测结果相关问题](../../04-contracts/zh-Hans/checkout-access.md)。根据需求提供候选路径信息以及扫描完成情况。 | 将读取失败的情况与已知的数据缺失情况区分开来。同时保留那些出现读取失败的数据路径段。 |
| 目录清单评估 | 整体评估[该目录清单](../../../../../repo/repoCatalog.pkl)。需提供其中所列的根节点信息、成员关系、参与方信息以及项目注册详情，包括每个组件对应的主要项目信息。 | 部分结果无法支持任何独断的结论。当磁盘上的项目文件被证明是无效的时，仍应遵守事先规定的边界范围。 |
| 项目检查 | 可利用[文件观测结果](../../04-contracts/zh-Hans/project-inspection.md)来解读项目声明，其中包括身份验证证据以及明确的测试声明。如需确认文件是否匹配，请参考[部署锁定机制](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)。 | 在文件中记录未解决的证据。目录清单中的成员无法对不确定的声明进行核实。 |
| 归属关系确定 | 结合声明内容与观测结果，才能确定项目文件所对应的[唯一标识符](../../06-acceptance/zh-Hans/verification/README.md#case-collisions)、[作用域边界](../../06-acceptance/zh-Hans/verification/README.md#catalog-boundaries)以及准确的注册信息。 | 一个出现故障的节点仍然会影响到其所属的子树。一旦发生读取错误，且该错误可能导致某个竞争 ID 被隐藏起来，那么就无法得出任何关于该节点归属关系的正确结论。 |

[目录清单契约](../../04-contracts/zh-Hans/catalog-evaluation.md)将注册行为与身份证据区分开来。例如，目录清单负责确定主文件，项目检查环节提供文件的名称，而归属关系确认机制则用于判断该名称是否对应于一个唯一的组件。

经过验证后，[经过验证的作用域树](../../04-contracts/zh-Hans/scopes.md#navigation)会继续使用原有的声明内容。该仓库用于存储顶层作用域信息，但它并不属于用于查找注册责任主体的索引中的条目。

<a name="where-the-commands-diverge"></a>

## 命令的差异

这些命令需要完整的一组已注册的身份声明信息。为了确保唯一性，读取所需的各项声明信息可能会跨越不同的组件边界。而识别出所有未注册的文件则属于另一项独立的任务。每个命令都会自行判断其所需的证据是否足够。[结果契约](../../04-contracts/zh-Hans/command-results.md)将这一决策映射为相应的响应及流程终止行为。而[命令协议](command-protocol.md)则会判断当前所掌握的证据是否足以支持产生该响应。

### ENG-001 · 背景信息

确定所请求路径及其最深层的声明边界。对于普通路径，需将确定的责任主体与其本地测试根目录以及[继承的指导规则](../../06-acceptance/zh-Hans/verification/README.md#path-queries)结合起来进行判断；而对于候选清单，则需要检查相关文件及其对应的证据，并在返回责任主体之前核实该路径下是否存在有效声明。

context 命令负责给出本地查询结果和指引诊断信息。即使缺少某条指引，也可以报告已知的责任主体。[`LocalAnswer`](../../06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) 检查本地结果是否独立于整个检出目录的判定。[`LocalRegistration`](../../06-acceptance/zh-Hans/verification/README.md#declaration-discovery) 将单个清单与更大范围扫描中的同一文件比较。[部署场景](../../06-acceptance/zh-Hans/first-version.md#deployment-records)独立于 APM 审计检查部署证据。

<a name="eng-002--catalog-verification"></a>

### ENG-002 · 目录清单的验证

对[被检测到的文件](../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)应用项目检查及归属关系确认机制。需将检测结果与相应的注册信息进行双向核对。这样一来，即使在没有已注册的项目引用这些文件的情况下，也能及时发现那些未完成注册的客户端文件。

该验证命令负责生成检出目录的验证结果。即使扫描不完全，也仍能在被观察到的路径上发现相关问题；而未访问过的路径本身并不能证明此位置不存在任何问题。可以使用 [`ExactFindings` 与 `ExactRegistration`](../../06-acceptance/zh-Hans/verification/README.md#declaration-discovery) 命令来检查这些情况。

<a name="delivery"></a>

## 交付

[ENG-003](../../03-requirements/zh-Hans/first-version.md#eng-003) 将这些命令集成到了一个 [.NET 工具](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md)中。只有当有开发者提出请求时，才会对安装流程进行修改。

对于[ENG-004](../../03-requirements/zh-Hans/first-version.md#eng-004)来说，调用方[会选择相应的可执行文件](../../04-contracts/zh-Hans/execution.md#repository-checks)进行操作。已安装的工具可以用于多个检出目录；负责开发 CLI 的开发者也可以同时进行本地构建。所有命令在每次执行时都会读取调用方所指定的检出目录内容。如果目录清单出现错误，必须将其传递给读取命令的程序，这样才能诊断出问题所在。
