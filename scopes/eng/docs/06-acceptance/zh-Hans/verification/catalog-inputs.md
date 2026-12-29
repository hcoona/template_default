# 目录清单输入探针

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../verification/catalog-inputs.md) · 简体中文机器译本，请以原文为准。

这些观测结果来自于在 WSL 环境下使用 SDK 11.0.101、运行时环境 11.0.1 以及 Pkl 0.33.1 构建的一个独立的 .NET 11 控制台原型。这些数据为[目录清单评估](../../../04-contracts/zh-Hans/catalog-evaluation.md)和[文件观测结果分析](../../../04-contracts/zh-Hans/project-inspection.md)提供了参考，但并不代表[CLI 验收测试](../first-version.md#catalog-evaluation)的最终结果。

<a name="reader-behavior"></a>

## 读者的行为习惯

使用 [hk.pkl](../../../../../../hk.pkl) 中指定的参数，为 [typed export](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export) 启动一个子进程。将该子进程的工作目录设置为示例检出目录，路径中需包含空格。分别捕获该子进程的标准输出和标准错误，然后等待其执行完成。

原始原型使用位置记录来存储目录清单、组件组以及组件信息。对于采用当前模式的回放数据，还需要包含所需的 `jointContracts` 映射以及包含 `participants` 和 `projects` 列表的联合契约记录。如果仅检查这两个映射，那么即使是未经修改的样本也会被拒绝接受。使用键值为字符串的字典来表示路径和契约，而路径则使用 `List<string>` 类型来存储。构造函数参数应设置为不可为空类型。对于相同的输入数据，可以比较两个 `System.Text.Json` 配置文件的内容。

- Baseline 采用驼峰命名法来命名属性，其他方面则使用默认设置。
- Strict 版本增加了 `AllowDuplicateProperties = false`、`RespectNullableAnnotations = true`、[`RespectRequiredConstructorParameters = true`](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/required-properties)和[`UnmappedMemberHandling = Disallow`](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/missing-members)这些选项。

对于每种检出目录变体，都应以安装为 `repo/repoCatalog.pkl` 的[示例文件](../../../../../../repo/verification/catalog/example.pkl)为起点，只需调整其模式路径即可。为了便于观察解码行为，在改变某个输入参数时，应保持原型读取器的配置不变。

| 检出目录变体 | 基线 | 严格的 |
| --- | --- | --- |
| 在原型阶段进行的样本测试 | 一个独立的组件和一个组件组 | 相同 |
| 在组件类中添加一个带有默认值的字符串属性 | 忽略了新添加的字段 | 已否决 |

对于当前这个示例，预计拥有更新后记录的这两位读者都会保留这份额外的联合契约。这一点可以与[键入输出测试结果](../../../../../../repo/tests/test_catalog.py)进行对比。

作为第二个控制案例，可以修改一个包含某个组件的 JSON 文档，将该文档的 `package.json` 文件设置为该项目的主要配置文件，同时将其中包含的列表和映射对象设置为空值。

| 文档变更记录 | 基线 | 严格的 |
| --- | --- | --- |
| 空目录清单 | 已解码 | 已解码 |
| 重复的根属性、组件键或主项目属性 | 已解码 | 已否决 |
| 将 `primaryProject` 重命名，或用空值替换该组件组映射。 | 已解码 | 已否决 |
| 空根节点、空的组件值或空的附加路径 | 返回空值或保留空数据 | 相同 |
| 未知的契约类型或 `../package.json` 文件 | 已解码 | 已解码 |
| 被截断的 JSON 数据，或连续出现的两个文档 | 已否决 | 已否决 |

解码完成后，应明确检查收集到的元素及其允许取的值。这些观测结果并未确定所交付工具应采用何种具体的 C# 表现形式。

<a name="file-observations"></a>

## 文件观测结果

以非特权用户身份，在一个临时创建的目录中，先比较 [`File.Exists`](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.exists) 与 `File.OpenRead`，然后再比较 `JsonDocument.Parse`。在开始每个测试用例之前，先创建一个包含 `{"name":"local"}` 的文件。在删除临时目录之前，务必恢复相应的权限设置。

| 变体 | 存在 | 打开并解析 |
| --- | --- | --- |
| 保持不变 | 真实 | 成功完成 |
| 文件缺失 | 错误 | `FileNotFoundException` |
| 包含该文件的目录的权限设置为 000。 | 错误 | `UnauthorizedAccessException` |
| 该文件的权限设置为 000。 | 真实 | `UnauthorizedAccessException` |
| 该文件仅包含 `{`。 | 真实 | `JsonReaderException` |

存在标志无法区分文件是缺失了，还是存储位置无法访问。应对每种受支持的宿主独立测试[可观察到的命令执行结果](../first-version.md#local-answer-and-checkout-verdict)，而无需考虑具体的异常类型。

<a name="file-format-parsers"></a>

## 文件格式解析器

要执行[项目拆分](../../../05-design/zh-Hans/first-version.md#projects-and-dependencies)操作，请使用该工具的独立副本及其对应的 MSTest 项目。使用已提交的[应用程序](../../../../src/packages.lock.json)和[测试](../../../../tests/Eng.Tests/packages.lock.json)锁定机制，通过 `--locked-mode` 选项来恢复测试项目。仅将 Tomlyn 引用从 `2.*` 更改为 `1.*` 会导致两个项目都出现 NU1004 错误；因此请在构建之前先恢复正确的引用设置。

| 输入内容 | 观测结果 |
| --- | --- |
| [脚本运行环境](../../../../../../pyproject.toml) | 当 Tomlyn 使用 `SyntaxParser.ParseStrict(text, validate: true)` 后接 `TomlSerializer.Deserialize<TomlTable>(text)` 时，系统会返回项目名称 `repository-automation`。 |
| 一个包含两个 `name` 键的 `[project]` 表格 | 即使出现了 `DuplicateKeyHandling.Error`，直接将数据反序列化为 `TomlTable` 时也会接受最后一个值；然而，嵌套字典则会被拒绝接收，因为严格的验证机制会在数据被实际存储之前就将其拒之门外。详见 [Tomlyn #149](https://github.com/xoofx/Tomlyn/issues/149)。 |
| 第二个带有不同键值的 `[project]` 标头 | 严格的验证规则拒绝了包含重复表格的文档。 |
| 在 YAML 映射中，有两个处于顶层级别的 `name` 值 | 在加载 `YamlStream` 时，系统拒绝了重复的数据。 |
| 冻结安装后的[部署记录](../../../../../../apm.lock.yaml) | 原始探针与那四个技能文件相匹配。[部署测试](../../../../tests/test_eng_cli.py)现在会检查这些文件以及 Copilot 钩子。目录记录中并不包含摘要信息。 |

重复执行[MSBuild 控制步骤](native-discovery.md#msbuild)，先进行直接构建，然后再进行本地包安装。[交付测试](../../../../tests/test_eng_delivery.py)会将包内每个库文件在其完整路径下的实际大小与已安装后的文件大小进行比较。针对不同平台的库文件，可以使用相同的文件名。

<a name="process-completion"></a>

## 进程结束

使用带有重定向流的子进程，并通过 `WaitForExitAsync` 方法合并输出流与错误流的数据。在同一个 MSTest 测试用例中，可以使用明确的信号来控制这两种[评估场景](../first-version.md#catalog-evaluation)。

- 首先将一个有效的空目录清单写入标准输出，然后将一条长度为 256 KiB、带有结束标记的字符串写入标准错误。接着等待标准输入中是否有新的数据到来。当父进程还在等待子进程完成操作时，它会读取那个结束标记；一旦父进程释放了对子进程的控制权，子进程就会解析该目录清单并返回退出码 23。
- 首先生成一个空目录清单，然后接着写入第二个 JSON 对象，最后以零状态退出程序。对于这种简单的输入情况，需要持续监控标准输出，直到程序真正退出为止。然而，在这个示例中，整个处理流程仍然处于待完成状态；即使在释放了标准输出监控工具后，尝试将所有接收到的字节解析为一个完整的文档也会失败。

这些观测结果用于测试相关流程及解析器的基本功能。[CLI 测试](../tests/README.md)用于控制数据流边界处的处理顺序，而[输出结果与程序退出状态的检查](../first-version.md#command-results)则通过独立的进程测试来完成。
