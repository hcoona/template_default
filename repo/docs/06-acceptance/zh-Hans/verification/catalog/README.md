# 项目总表探针

> [中文目录](../../../../01-governance/zh-Hans/index.md) · [原文](../../../../../verification/catalog/README.md) · [术语表](../../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

这些示例演示了如何针对[ADR-0009](../../../../02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)应用[GROUP-005](../../groups.md#group-005)规范。该[仓库项目总表](../../../../../repoCatalog.pkl)及虚构示例中所使用的类型声明是完全相同的。

<a name="typed-export"></a>

## 导出为文本格式

在仓库根目录下，对检出目录运行[钩子](../../../../../../hk.pkl)，并对临时检出目录中的[回归用例](../../../../../tests/test_catalog.py)执行相应操作。

```sh
mise exec -- hk check --all --step catalog-schema
mise exec -- uv run --locked pytest repo/tests/test_catalog.py
```

[Export.pkl](../../../../../verification/catalog/Export.pkl) 使用 [Schema 模块类型](../../../../../verification/catalog/Catalog.pkl) 导入整个项目总表，并将项目总表本身渲染为一个 JSON 对象供 [匹配读取器](../../../../02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision) 匹配读取。作者在 [repoCatalog.pkl](../../../../../repoCatalog.pkl) 中一次性声明组件组、组件和联合契约。一个组件组至少包含一个成员。一个 [联合契约](../../joint-contracts.md#joint-001) 仅包含参与者引用和可选的验证项目。

钩子中使用的 [Pkl CLI 选项](https://pkl-lang.org/main/current/pkl-cli/index.html) 禁用了 `PklProject` 发现，将模块限制为标准库及检出目录下的文件，并排除了资源读取。该导出自带 JSON 渲染器。对模式或导出本身的任何更改仍需评审。

| 输入 | 输入的直连 JSON 渲染 | 导出为文本格式 |
| --- | --- | --- |
| 工作示例 | 所有注册信息 | 相同注册信息 |
| 具有空映射的未指定类型模块 | 看起来是一个空的项目总表 | 未通过模块类型检查 |
| 无效的目标受众，以及返回空映射的自定义 [`output.text`](https://pkl-lang.org/main/current/language-reference/index.html) 格式数据 | 看起来这个项目总表是空的。 | 在无效声明处失败，包括通过 hk 方式 |
| 由外部资源读取或模块提供的项目路径 | 解析示例路径 | 输入失败 |

这些测试还会在有效的项目总表旁放置一个无效的 `PklProject` 对象，但配置的导出操作依然成功。

## 重新进行声明检查

渲染整个 [示例文件](../../../../../verification/catalog/example.pkl)，其中包含由 [Catalog.pkl](../../../../../verification/catalog/Catalog.pkl) 生成的所有声明。

```sh
mise exec -- pkl eval -f json repo/verification/catalog/example.pkl
```

应包含一个独立组件及 `Checkout` 的四个成员。这五个主项目指定了需检查以获取组件 ID 的文件。[模式测试](../../../../../tests/test_catalog.py) 检查 `Orders` 拥有的四个额外项目，以及 [注册示例](../../groups.md#project-registrations) 中 `Checkout` 拥有的组件组项目。仅客户端同时拥有公共库和内部应用；空契约映射表示未提供任何承诺。

在临时副本中分别尝试这些变体。预期渲染将失败。

- 添加未声明的性质，省略 `primaryProject` 或其值为空。
- 在一个对象中重复组件键、`primaryProject` 属性或契约键。
- 拼写错误 `lib` 或 `private`，或将 `../Other/eng.csproj` 设置为主项目。
- 在 `additionalProjects` 中重复该路径，或包含责任主体的 `primaryProject`。
- 将主项目置于 `tests/` 目录下，或为某个组件组在其自身的 `tests/` 目录之外创建文件。

对于某个组件，需将 `tests/Unit.csproj` 中的路径更改为 `src/Unit.csproj`，两者均为有效路径。若该文件定义了测试套件，应另行检查 [测试套件的放置规则](../../../../01-governance/zh-Hans/component-classification.md#tests)。

在 `scopes/Checkout/scopes/Client` 处添加顶级组件，同时保留组成员关系。此操作**通过**样本类型检查。这两个键位于不同的映射中，因此最终的根节点与身份检查需结合完整的项目枚举列表进行。仅凭相对路径约束无法确立文件系统的包含关系。

<a name="evaluation-and-inspection"></a>

## 评估与检查

[Pkl 测试](../../../../../tests/test_catalog.py) 利用修改模式的临时模块来验证 [项目总表契约](../../../../../../scopes/eng/docs/04-contracts/zh-Hans/catalog-evaluation.md)。

| 输入 | 通过仓库的 Pkl CLI 观察到该现象 |
| --- | --- |
| 仅 `amends "Catalog.pkl"` | 当 `components`、`groups` 和 `jointContracts` 映射为空时，完整渲染可成功完成。 |
| 先输入有效的 `Orders`，再输入受众无效的 `Client`。 | 读取 `components["Orders"].primaryProject` 成功，但渲染整个模块失败。 |
| `Client` 在 `package.json` 中未注册、已注册但名称无效，或格式错误。 | 四次全面评估得出的注册结果均一致。 |

这些测试用于观察评估器。有关对应的命令行为，请参阅 [命令场景](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict) 和 [CLI 测试](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)。

<a name="checking-the-current-repository"></a>

## 检查当前的仓库状态

运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_eng_cli.py`。这些 [测试用例](../../../../../../scopes/eng/tests/test_eng_cli.py) 共享一个位于检出目录之外的已锁定构建。对于使用匹配工具进行重复查找的情况，请直接使用 [相应命令](../../../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)。

| 检查 | 证据 |
| --- | --- |
| `test_repository_catalog` | 对工作树运行 `eng verify catalog`，包含所有未被忽略的本地新增内容；若执行失败，请检查诊断信息路径。 |
| `test_documented_context` | 将 [文档中规定的查找方式](../../../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md#context) 与实际 JSON 进行对比，包括继承的指导原则。 |
| `test_partial_catalog_change` | 先执行一次有效的注册，再在工作树中保留一次无效的编辑，随后撤销它们。[提交前步骤](../../../../../../hk.pkl) 与直接 CLI 调用会看到不同的输入。无论结果如何，两种文件版本均得以保留。 |
| `test_ignored_helper_is_local_to_one_checkout` | 同一提交下的两个干净工作树因忽略的辅助文件而不同。仅新鲜克隆的工作树报告缺失的注册目标。两个主项目的查找均成功。 |

最后两个用例使用一次性 Git 仓库。请参阅 [验证哪个检出目录](../../../../01-governance/zh-Hans/repository-checks.md#catalog-verification)。

<a name="probe-for-missed-registrations"></a>

## 探测遗漏的注册操作

在使用 [本地工具](../../../../01-governance/zh-Hans/overview.md#local-checks) 进行临时检出目录时，请从未变更的项目总表开始，对每个变体分别执行 `mise exec -- hk check --all` 和 `eng verify catalog` 命令。将模式检查结果与 [发现性检查](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#discovery) 结果进行对比。

| 变体 | `hk check --all` | `eng verify catalog` |
| --- | --- | --- |
| 使用未变更的 [已注册项目](../../../../../repoCatalog.pkl) 及根配置。 | 通过 | 无诊断信息，判定为通过 |
| 添加未注册的 `Client/package.json` 文件 | 通过 | 报告该文件并判定失败 |
| 改为将该文件添加至 `scopes/review-adr/Client/` 目录下 | 通过 | 报告该嵌套文件并判定失败 |
| 在 `scopes/review-adr/tests/Extra.csproj` 处添加测试项目 | 通过 | 报告未注册的测试项目，并导致测试失败。 |
| 删除 `scopes/review-adr/src/review-adr/apm.yml` 文件 | 通过 | 报告主项目缺失的情况，并导致任务失败。 |

对于每个 Node.js 示例，请使用 `{"name":"local-client","version":"1.0.0","private":true}` 进行声明；测试项目也应采用此声明方式。

```xml
<Project Sdk="Microsoft.NET.Sdk">
    <PropertyGroup>
        <TargetFramework>net11.0</TargetFramework>
        <IsTestProject>true</IsTestProject>
    </PropertyGroup>
</Project>
```

每个文件应以换行符结尾。需在将文件放入暂存区之前和之后进行检查。在所有五种用例中，渲染后的项目总表内容均保持一致，唯有对检出目录进行独立观测方能区分差异。

## 检查项目发现情况

渲染样本时不会读取原生文件。请使用这些输入数据执行 [项目总表验证](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-002) 场景。为这五个主项目指定以下原生名称。

| 位置 | 预期的组件 ID |
| --- | --- |
| `scopes/eng` | `eng` |
| `scopes/Checkout/scopes/Orders` | `Orders` |
| `scopes/Checkout/scopes/Client` | `@example/checkout` |
| `scopes/Checkout/scopes/Parser` | `Order_Parser` 中的 `order-parser` |
| `scopes/Checkout/scopes/Worker` | `Checkout` 组件位于 `Checkout.csproj` 中。 |

在声明路径下创建另外四个项目、一个组件组项目以及名为 `OrderAudit` 的验证项目。联合契约通过 ID 而非路径引用 `eng` 和 `Orders`。在 `scopes/Checkout` 处添加工作区声明文件，在 `scopes/Checkout/tests/Orders.csproj.in` 处添加模板及已安装的依赖项。这五个组件 ID 必须能够解析。组件组 `Checkout` 与名为 `Checkout` 的组件必须保持独立的测试根目录。对于两个已解析的项目枚举列表之间的变更，应使用 [评审模型](../README.md#catalog-review) 进行处理。
