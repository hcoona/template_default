# 项目总表输入探针

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../verification/catalog-inputs.md) · [术语表](../../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

以下是在 WSL 环境下，针对一个独立的 .NET 11 控制台原型所进行的观测结果，该原型使用 SDK 11.0.101、运行时 11.0.1 以及 Pkl 0.33.1。这些观测结果用于 [项目总表评估](../../../04-contracts/zh-Hans/catalog-evaluation.md) 和 [文件观测](../../../04-contracts/zh-Hans/project-inspection.md)，而非 [CLI 验收](../first-version.md#catalog-evaluation) 的结果。

<a name="reader-behavior"></a>

## 读取器行为

使用 [hk.pkl](../../../../../../hk.pkl) 中的参数启动 [类型化导出](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export) 的子进程。将其工作目录设置为包含空格的示例检出目录。分别捕获标准输出和标准错误，并等待完成。

原始原型使用位置记录表示项目总表、组件组和组件。对于当前模式的重放，还需包含必需的 `jointContracts` 映射以及包含 `participants` 和 `projects` 列表的联合契约记录。仅针对两个映射的严格读取器将拒绝甚至未修改的样本。使用字符串键字典表示映射路径和契约，使用 `List<string>` 表示列表中的路径。使用非空构造函数参数。在相同输入下比较两种 `System.Text.Json` 配置。

- 基线使用驼峰命名的属性名称及其他默认设置。
- 严格模式添加 `AllowDuplicateProperties = false`、`RespectNullableAnnotations = true`、[`RespectRequiredConstructorParameters = true`](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/required-properties) 以及 [`UnmappedMemberHandling = Disallow`](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/missing-members)。

对于每种检出变体，均以安装为 `repo/repoCatalog.pkl` 的 [示例](../../../../../../repo/verification/catalog/example.pkl) 为起点，并调整其模式路径。为隔离解码行为，在更改单个输入时保持原型读取器固定。

| 检出变体 | 基线 | 严格 |
| --- | --- | --- |
| 在原型阶段进行的样品测试 | 一个独立组件和一个组件组 | 相同 |
| 在组件类中添加一个带有默认值的字符串属性 | 忽略了这个新字段。 | 被拒绝 |

对于当前样本，预期所有读取更新后记录的读取器均保留该额外的联合契约。请对比 [键入导出测试](../../../../../../repo/tests/test_catalog.py)。

作为第二种对照，变更一个包含单个组件的 JSON 文档，将其 `package.json` 设为主项目，并将所有列表和映射置空。

| 文档版本差异 | 基线 | 严格 |
| --- | --- | --- |
| 空项目总表 | 已解码 | 已解码 |
| 重复的根性质、组件键或主项目性质 | 已解码 | 被拒绝 |
| 重命名 `primaryProject` 或将 groups 映射替换为 null | 已解码 | 被拒绝 |
| 空根节点、空组件值或空附加路径 | 返回空值或保留空数据 | 相同 |
| 未知的契约类型或 `../package.json` 文件 | 已解码 | 已解码 |
| 被截断的 JSON 数据或连续出现的两个文档 | 被拒绝 | 被拒绝 |

解码完成后，应明确检查收集到的元素及其允许取值。这些观测结果并未确定所交付工具应采用何种具体的 C# 表示形式。

<a name="file-observations"></a>

## 文件观测结果

在无权用户可丢弃的目录中，比较 [`File.Exists`](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.exists) 与先调用 `File.OpenRead` 再调用 `JsonDocument.Parse` 的结果。每个用例应以包含 `{"name":"local"}` 的文件开始。在删除临时目录前恢复权限。

| 变体 | 存在 | 打开并解析 |
| --- | --- | --- |
| 保持不变 | 真实的 | 成功完成 |
| 文件缺失 | 错误 | `FileNotFoundException` |
| 所包含目录的权限设置为 000。 | 错误 | `UnauthorizedAccessException` |
| 该文件的权限设置为 000。 | True | `UnauthorizedAccessException` |
| 该文件仅包含 `{` 符号。 | True | `JsonReaderException` |

“存在标志”无法区分文件缺失与存储不可访问。针对每台受支持的主机，应独立测试其[可观测到的命令执行结果](../first-version.md#local-answer-and-checkout-verdict)，无需考虑具体的异常类型。

<a name="file-format-parsers"></a>

## 文件格式解析器

若要验证[项目拆分](../../../05-design/zh-Hans/first-version.md#projects-and-dependencies)，请使用该工具的独立副本及其 MSTest 项目。使用已提交的[应用程序](../../../../src/packages.lock.json)和[测试](../../../../tests/Eng.Tests/packages.lock.json)锁定，通过 `--locked-mode` 恢复测试项目。仅将 Tomlyn 引用从 `2.*` 改为 `1.*` 会导致两个项目均报 NU1004 错误，因此必须在构建前恢复引用。

| 输入 | 观测结果 |
| --- | --- |
| [脚本环境](../../../../../../pyproject.toml) | Tomlyn 的 `SyntaxParser.ParseStrict(text, validate: true)` 后接 `TomlSerializer.Deserialize<TomlTable>(text)`，返回项目名称 `repository-automation`。 |
| 包含两个 `name` 键的 `[project]` 表 | 直接将数据反序列化为 `TomlTable` 时，即使设置了 `DuplicateKeyHandling.Error`，也会接受最后一个值；而嵌套字典则会拒绝该输入。严格校验会在数据实例化之前将其剔除。详见 [Tomlyn #149](https://github.com/xoofx/Tomlyn/issues/149)。 |
| 第二个带有不同键的 `[project]` 表头 | 严格校验拒绝了该重复表格。 |
| YAML 映射中的两个顶级 `name` 值 | 加载 `YamlStream` 时拒绝了重复项。 |
| 冻结安装后的[部署记录](../../../../../../apm.lock.yaml) | 原始探针匹配了这四个技能文件。[部署测试](../../../../tests/test_eng_cli.py) 现在会检查这些文件以及 Copilot 钩子。目录记录不包含摘要。 |

重复执行 [MSBuild 控制步骤](native-discovery.md#msbuild)，先进行直接构建，再进行本地包安装。[交付测试](../../../../tests/test_eng_delivery.py) 将对比包内每个库文件的全路径与其安装后的字节数据。不同平台的库文件可以共用文件名。

<a name="process-completion"></a>

## 流程完成

使用带有重定向流的子进程，通过 `WaitForExitAsync` 合并输出与错误流的读取。在同一 MSTest 探测中，利用显式信号控制两个 [评估用例](../first-version.md#catalog-evaluation)。

- 向标准输出写入一个有效的项目总表，随后向标准错误写入一条带有结束标记的 256 KiB 行。等待标准输入中出现一行数据。当子任务仍处于挂起状态时，父进程读取了该结束标记；在父进程释放子进程后，文档被解析，子进程返回退出码 23。
- 写入一个空的项目总表，随后写入第二个 JSON 对象，并以零退出。针对此小输入，需保持标准输出读取器处于挂起状态，直至观察到退出。合并后的任务仍为挂起状态。释放读取器后，将完整字节流解析为单个文档失败。

这些观测结果测试了进程与解析器的原语。[CLI 测试](../tests/README.md)控制流边界处的完成顺序，并在独立的进程测试中检查 [输出与退出](../first-version.md#command-results)。
