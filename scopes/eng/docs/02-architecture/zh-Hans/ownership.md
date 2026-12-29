# 共有归属关系解决方案

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ownership.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

在通过验证的检出目录中，添加一个未注册且具名的包至 `scopes/review-adr/Client/package.json`。此时，对该包的验证或直接查询其声明文件均应失败；而查询 `scopes/review-adr/tests/test_install.py` 时，仍应能获取其责任主体。[本地查找场景](../../06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict)涵盖了上述三种观测结果。

这些命令共享归属关系决策。每个命令自行确定所需的观测范围。若为每次查找操作构建完整的项目枚举列表，测试查询将依赖于无关目录。若允许各命令对声明文件进行不同解读，则它们可能对同一文件产生分歧。

<a name="shared-responsibilities"></a>

## 共同承担的责任

每次调用都会使用来自某个稳定检出目录的观测结果。在这两种[执行模式](#delivery)下，这些职责均由 CLI 负责承担。

| 职责 | 输入与结果 | 失效边界 |
| --- | --- | --- |
| 检出目录访问权限 | 解析[路径与文件观测结果](../../04-contracts/zh-Hans/checkout-access.md)。按需提供候选路径及扫描完整性信息。 | 将读取失败与已知缺失区分开来，并保留失败的路径片段。 |
| 项目总表评估 | 整体评估[项目总表](../../../../../repo/repoCatalog.pkl)，提供声明的根节点、成员关系、参与者引用及项目注册信息（含各组件的主项目）。 | 部分结果无法确立唯一主张。当磁盘上的项目文件被证实无效时，须保留已声明的边界。 |
| 项目审查 | 利用[文件观测结果](../../04-contracts/zh-Hans/project-inspection.md)解读项目声明，包括身份证据和显式测试声明。查阅[部署锁定](../../03-requirements/zh-Hans/first-version.md#copies-and-fixtures)以确认文件匹配情况。 | 在文件层面记录未决证据。项目总表成员身份无法解决不确定的声明。 |
| 归属关系解析 | 结合声明与观测结果，解析[唯一标识](../../06-acceptance/zh-Hans/verification/README.md#case-collisions)、[作用域边界](../../06-acceptance/zh-Hans/verification/README.md#catalog-boundaries)以及项目文件的确切注册信息。 | 损坏的子节点仍约束其子树。任何可能掩盖竞争 ID 的读取失败，都会导致无法在任何地方得出肯定的归属结论。 |

[项目总表契约](../../04-contracts/zh-Hans/catalog-evaluation.md)将注册与身份证据分离。例如，项目总表选定主文件，项目审查提供其名称，而归属解析则判定该名称是否标识了唯一组件。

[已验证的作用域树](../../04-contracts/zh-Hans/scopes.md#navigation)在验证后沿用相同的主张。仓库包含顶层作用域，但并非用于检索注册责任主体的索引表中的条目。

<a name="where-the-commands-diverge"></a>

## 在这些命令出现分歧的地方

这些命令需要完整的一套已注册的身份主张信息。为了确保唯一性，读取相关的声明数据可能需要跨越不同的组件边界。识别出所有未注册的文件则是另一项独立的工作。每个命令都会自行判断其拥有的证据是否足够。>[结果契约](../../04-contracts/zh-Hans/command-results.md)会将这一决策映射为相应的响应及程序退出逻辑，而>[命令协议](command-protocol.md)则会根据所需的证据来验证是否应该产生这样的响应。

### ENG-001 · 背景信息

解析请求路径及其最深层的声明边界。对于普通路径，结合解析后的责任主体、本地测试根目录及[继承的指导](../../06-acceptance/zh-Hans/verification/README.md#path-queries)。对于候选声明文件，检查该文件及其适用证据，并在该确切路径验证主张后返回责任主体。

上下文命令拥有本地答案与诊断信息。它可报告已知责任主体缺失的指导片段。[`LocalAnswer`](../../06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) 检查是否独立于检出判定。[`LocalRegistration`](../../06-acceptance/zh-Hans/verification/README.md#declaration-discovery) 将单个声明文件与更广泛扫描中的同文件进行比较。[部署场景](../../06-acceptance/zh-Hans/first-version.md#deployment-records) 独立于 APM 审计检查部署证据。

<a name="eng-002--catalog-verification"></a>

### ENG-002 · 项目总表验证

对[被观察文件](../../04-contracts/zh-Hans/checkout-access.md#candidate-inventory)应用项目检查及归属关系确认流程。需将检测结果与注册记录进行双向比对。这样一来，即使在没有已注册项目引用这些文件的情况下，也能识别出示例中那些未完成注册的客户端。

验证命令拥有检出结果的判定权。即使扫描不完整，仍可在观测路径上确立发现；仅凭未访问路径无法提供缺失证据。请使用 [`ExactFindings` 和 `ExactRegistration`](../../06-acceptance/zh-Hans/verification/README.md#declaration-discovery) 检查这些用例。

<a name="delivery"></a>

## 交付

[ENG-003](../../03-requirements/zh-Hans/first-version.md#eng-003) 将这两个命令封装在一个 [.NET 工具](../../../../../repo/docs/02-architecture/zh-Hans/adr/0004-package-eng-as-a-dotnet-tool.md) 中。仅当贡献者提出请求时，才更新安装程序。

对于 [ENG-004](../../03-requirements/zh-Hans/first-version.md#eng-004)，调用方 [选择匹配的可执行文件](../../04-contracts/zh-Hans/execution.md#repository-checks)。已安装的工具可服务于多个检出目录；负责 CLI 的贡献者可并行运行本地构建。所有命令每次均读取调用方的检出目录。若项目总表损坏，必须将其传递给读取端以诊断错误。
