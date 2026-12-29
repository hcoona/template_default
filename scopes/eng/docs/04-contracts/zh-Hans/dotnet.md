# Bound .NET 测试执行

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../dotnet.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-012](../../03-requirements/zh-Hans/dotnet.md#eng-012) 从检出目录根路径执行 `eng execute dotnet` 命令。在调用该内部命令之前，[驱动程序](../../../../../repo/docs/05-design/zh-Hans/dotnet.md) 会先完成构建及原生版本的选型工作。建议使用合适的检出工具、稳定的 Linux 发行版及 SDK，同时确保使用常规文件结构，并在发行版外部创建一个全新的私有目录。该命令不会读取项目总表信息，也不接受任意参数或用于过滤的测试用例列表。

## 顺序

通过标准输入将私有文件 `selection.json` 的所有字节作为单个 UTF-8 JSON 对象发送过来。绑定操作如下：

- `checkout`、`candidate`（CI 环境下的确切 Git 提交或本地运行时的 `worktree`）、`attempt`、相对于检出目录的 `project` 以及 `projectHash`。`invocation` 是每个项目专用的全新紧凑 UUID。本地标记既非修订版，也不代表可复用结果。
- `tool` 和 `assemblyHash` 用于识别监督程序，驱动程序还会检查整个作业的有效负载数据；`host` 包含正在运行的 .NET 程序及所选 SDK 的 `path`、`digest` 和 `version` 等信息。
- `directory` 是绝对目标槽位，即 `project-INVOCATION` 下锁定还原中 `framework` 的从零开始序数。需匹配项目 `restore.json` 的 `restoreHash`、槽位 `build.json` 的 `buildHash` 及 MSBuild 属性。`assembly` 须等于该内层构建的确切 `TargetPath`，其文件 `targetHash` 以及列出运行时和符号文件及其哈希的 `payload.json` 的 `payloadHash` 均须一致。
- 对于 xUnit 适配层而言，`runner` 等同于 `vstest`；否则则为 `mtp`。`cases` 是从相关驱动程序中选取出的非空且唯一的值。`listCommand` 与 `methodsCommand` 表示实际的发现参数列表，其中包含主机信息（对于 MTP 而言，这些参数为空）。`listingHash` 用于标识 `listing.txt` 中所记录的原始发现结果；`methodsHash` 用于指定 VSTest 所使用的 FQN 文件路径 `names.txt`，而对于 MTP 而言，该参数为空。在整个文本中，均应使用小写的 SHA-256 编码格式进行表示。

## 交付

专门保留 `test.started`；拒绝之前的或关联的 `tests.trx` 选项。使用包含程序集名称和目录路径作为参数的列表，调用所选定的 DotNet 宿主程序一次。

- VSTest：`vstest ASSEMBLY --Logger:trx;LogFileName=tests.trx --ResultsDirectory:DIRECTORY`。
- MTP：`ASSEMBLY --results-directory DIRECTORY --report-trx --report-trx-filename tests.trx`。

请使用 [进程协议](command-results.md#process-boundary)。在预留报告 `dotnetExecution` 及原始 `order` 之后，还需提供包含程序的 `command`、观测到的 `nativeExit`（如有）、以及 TRX 中可用的 `drained` 和 `outputHash`。失败的启动不存在虚构的退出代码；非零原生退出代码即表示失败；Linux 中断（128 或以上）、缺失报告或不完整流同样阻止完成。退出代码为零要求交付完整且进程成功，但这并不验证用例结果。
