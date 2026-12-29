# 目录清单探针

> [中文目录](../../../../01-governance/zh-Hans/index.md) · [原文](../../../../../verification/catalog/README.md) · 简体中文机器译本，请以原文为准。

这些示例演示了如何将[GROUP-005](../../groups.md#group-005)应用于[ADR-0009](../../../../02-architecture/zh-Hans/adr/0009-distinguish-groups-components-and-projects.md)。该[仓库目录清单](../../../../../repoCatalog.pkl)以及这个虚构示例中所使用的类型声明是完全相同的。

<a name="typed-export"></a>

## 导出为文本格式

在仓库根目录下，对检出目录执行该[钩子](../../../../../../hk.pkl)，同时对临时检出目录中的[回归测试用例](../../../../../tests/test_catalog.py)也执行相同的操作。

```sh
mise exec -- hk check --all --step catalog-schema
mise exec -- uv run --locked pytest repo/tests/test_catalog.py
```

[Export.pkl](../../../../../verification/catalog/Export.pkl) 会根据[模式的组件类型](../../../../../verification/catalog/Catalog.pkl)导入整个目录清单。它会将该目录清单本身渲染为一个 JSON 对象，以便[相应的读取器](../../../../02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md#decision)进行解析。开发者需要在[repoCatalog.pkl](../../../../../repoCatalog.pkl)中一次性定义所有组件组、组件以及联合契约。一个组件组至少包含一个成员，而[联合契约](../../joint-contracts.md#joint-001)仅包含参与方信息以及可选的验证项目。

在钩子中设置的[Pkl CLI 选项](https://pkl-lang.org/main/current/pkl-cli/index.html)会禁用 `PklProject` 的发现功能，将可使用的模块限制为标准库以及检出目录下的文件，并排除对资源的读取操作。该导出工具提供了自己专用的 JSON 渲染器。不过，对模式或导出工具本身的任何修改仍然需要进行评审。

| 输入内容 | 直接将输入数据以 JSON 格式进行渲染 | 导出为文本格式 |
| --- | --- | --- |
| 实际应用案例 | 所有注册信息 | 相同的注册信息 |
| 未指定类型的模块，其中包含空映射 | 看起来这个目录清单是空的。 | 未通过模块类型检查 |
| 无效的目标受众，以及一个会返回空映射的自定义[`output.text`](https://pkl-lang.org/main/current/language-reference/index.html)函数 | 看起来这个目录清单是空的。 | 在无效声明处失败，通过 hk 运行时也一样 |
| 由外部资源或模块提供的检出目录路径 | 解决了示例路径相关的问题 | 在输入阶段就出现了问题。 |

这些测试还会在有效的目录清单旁边放置一个无效的 `PklProject` 文件，但配置好的导出操作仍然能够成功完成。

## 重新执行声明检查操作

渲染整个[示例文件](../../../../../verification/catalog/example.pkl)，包括由[Catalog.pkl](../../../../../verification/catalog/Catalog.pkl)生成的所有声明内容。

```sh
mise exec -- pkl eval -f json repo/verification/catalog/example.pkl
```

应包含一个独立组件以及 `Checkout` 组件组中的四个成员。这五个主要项目指定了需要检查文件以获取组件 ID 的位置。[模式测试](../../../../../tests/test_catalog.py)会验证 `Orders` 组件组所拥有的那四个额外项目，以及 `Checkout` 组件组所拥有的那个组项目，在[注册示例](../../groups.md#project-registrations)中也会进行相应的检查。只有客户端同时拥有公共库和内部应用程序。如果契约映射为空，则表示没有提供任何承诺或约定。

在临时副本中，分别尝试这些不同的变体。请注意，渲染过程很可能会失败。

- 添加一个未声明的属性，省略 `primaryProject`，或者为其设置一个空值。
- 在一个对象中重复使用某个组件键、`primaryProject` 属性或契约键。
- 如果将 `lib` 或 `private` 拼写错误，或者将 `../Other/eng.csproj` 作为主项目来使用，也会导致此类问题。
- 在 `additionalProjects` 中重复该路径，或包含责任主体的 `primaryProject`。
- 将主项目放在 `tests/` 目录下，或者为某个组件组在其自身的 `tests/` 目录之外创建一个单独的文件。

对于某个组件而言，需要将 `tests/Unit.csproj` 文件中的路径更改为 `src/Unit.csproj`。这两种路径都是有效的。如果该文件定义了测试套件，请另行参考[测试套件的放置规则](../../../../01-governance/zh-Hans/component-classification.md#tests)。

保留组件组成员，同时在 `scopes/Checkout/scopes/Client` 添加顶层组件。该示例**可以通过**类型检查，因为两个键位于不同的映射中。最终的根目录与标识检查需要合并后的清单。仅凭相对路径约束无法判定文件系统中的包含关系。

<a name="evaluation-and-inspection"></a>

## 评估与检查

[Pkl 测试](../../../../../tests/test_catalog.py)通过使用那些会修改模式的临时模块来执行[目录清单契约](../../../../../../scopes/eng/docs/04-contracts/zh-Hans/catalog-evaluation.md)。

| 输入内容 | 通过该仓库的 Pkl CLI 观察到的结果 |
| --- | --- |
| 仅 `amends "Catalog.pkl"` 文件 | 当 `components`、`groups` 和 `jointContracts` 这些映射为空时，完整渲染过程仍能成功完成。 |
| 有效的 `Orders` 记录，但随后的 `Client` 信息所对应的受众范围无效。 | 读取 `components["Orders"].primaryProject` 的操作成功，但尝试渲染整个模块时出现了失败。 |
| 在 `package.json` 中注册的 `Client` 对象不存在，或者其名称不符合要求，要么使用了错误的名称，要么格式不正确。 | 这四次全面评估得出的注册结果都是一样的。 |

这些测试用于观察评估器的运行情况。相应的命令行为请参见[命令场景](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#local-answer-and-checkout-verdict)和[CLI 测试](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)。

<a name="checking-the-current-repository"></a>

## 检查当前的仓库

运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_eng_cli.py`。这些[测试用例](../../../../../../scopes/eng/tests/test_eng_cli.py)在检出目录之外共享同一个已构建的版本。对于需要使用匹配工具进行重复查询的情况，可以直接使用这些[命令](../../../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)。

| 检查 | 证据 |
| --- | --- |
| `test_repository_catalog` | 在当前工作目录清单上执行 `eng verify catalog` 命令，该命令会检查所有未被忽略的本地添加内容；如果检测到错误，可查看相应的诊断信息路径。 |
| `test_documented_context` | 将[文档中规定的查找方式](../../../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md#context)与实际的 JSON 数据进行对比，同时也会参考相关的指导原则。 |
| `test_partial_catalog_change` | 先完成一次有效的注册操作，但在工作树中留下一个无效的修改记录，之后再撤销这些操作。[提交前的预处理步骤](../../../../../../hk.pkl)以及直接使用 CLI 进行操作时，会接收到不同的输入数据；无论最终结果如何，这两种情况下文件的两个版本都会被保留下来。 |
| `test_ignored_helper_is_local_to_one_checkout` | 在同一个提交中，如果两个工作树不同，那只是因为其中一个工作树中包含了被忽略的辅助文件。只有刚刚克隆出来的工作树才会报告缺少目标注册信息，而两个主项目中的查找操作都能成功完成。 |

最后两种情况使用了一次性 Git 仓库。请参阅[应使用哪个检出目录进行验证](../../../../01-governance/zh-Hans/repository-checks.md#catalog-verification)。

<a name="probe-for-missed-registrations"></a>

## 检测遗漏的注册

在使用[本地工具](../../../../01-governance/zh-Hans/overview.md#local-checks)进行临时检出目录操作时，从未修改的目录清单开始，对每个变体分别执行 `mise exec -- hk check --all` 命令和 `eng verify catalog` 命令。然后将模式检查结果与[发现检查](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#discovery)的结果进行对比。

| 变体 | `hk check --all` | `eng verify catalog` |
| --- | --- | --- |
| 继续使用原有的[已注册项目](../../../../../repoCatalog.pkl)及根目录配置设置。 | 通过 | 未显示任何诊断信息，正常通过 |
| 添加一个未注册的 `Client/package.json` 文件 | 通过 | 报告该文件并导致测试失败。 |
| 将该文件添加到 `scopes/review-adr/Client/` 目录下即可。 | 通过 | 报告嵌套文件并导致测试失败 |
| 在 `scopes/review-adr/tests/Extra.csproj` 文件中添加一个测试项目。 | 通过 | 报告未注册的测试项目，并导致测试失败。 |
| 删除 `scopes/review-adr/src/review-adr/apm.yml` 文件 | 通过 | 报告缺失的主项目，并导致任务失败。 |

对于每个 Node.js 示例，请使用 `{"name":"local-client","version":"1.0.0","private":true}` 进行配置。测试项目也应使用相同的声明方式。

```xml
<Project Sdk="Microsoft.NET.Sdk">
    <PropertyGroup>
        <TargetFramework>net11.0</TargetFramework>
        <IsTestProject>true</IsTestProject>
    </PropertyGroup>
</Project>
```

每个文件应以换行符结尾。在将文件放入检测目录之前和之后，都需要进行检查。在这五种情况下，生成的目录清单内容是完全相同的；只有通过对比检出目录的观测结果，才能区分它们之间的差异。

## 检查项目发现结果

在渲染样本时，系统不会读取原生文件。请使用这些输入数据进行[目录清单验证](../../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-002)操作。为这五个主要项目分别指定以下原生名称。

| 位置 | 预期的组件 ID |
| --- | --- |
| `scopes/eng` | `eng` |
| `scopes/Checkout/scopes/Orders` | `Orders` |
| `scopes/Checkout/scopes/Client` | `@example/checkout` |
| `scopes/Checkout/scopes/Parser` | `Order_Parser` 中的 `order-parser` |
| `scopes/Checkout/scopes/Worker` | `Checkout.csproj` 文件中的 `Checkout` 部分 |

在指定的路径下创建另外四个项目：组件组项目以及 `OrderAudit` 验证项目。该联合契约通过 ID 而不是路径来引用 `eng` 和 `Orders` 这两个模块。在 `scopes/Checkout` 目录下添加一个工作区清单文件，在 `scopes/Checkout/tests/Orders.csproj.in` 目录下添加一个模板文件，并安装相应的依赖项。相同的五个组件 ID 应该能够被正确识别。组件组 `Checkout` 与名为 `Checkout` 的组件必须使用不同的测试路径进行测试。对于在两个已识别的清单之间存在差异的情况，应使用[评审模型](../README.md#catalog-review)作为测试路径。
