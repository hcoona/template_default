# 绑定到指定目标的 .NET 测试执行

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../dotnet.md) · 简体中文机器译本，请以原文为准。

[ENG-012](../../03-requirements/zh-Hans/dotnet.md#eng-012)从检出目录根目录处执行 `eng execute dotnet` 命令。在调用这一内部命令之前，[驱动程序](../../../../../repo/docs/05-design/zh-Hans/dotnet.md)会先准备相应的构建文件及原生版本选择项。建议使用合适的检出工具、可靠的稳定 Linux 发行版及 SDK、常规文件结构，并在发行版外部创建一个全新的私有目录。该命令不会读取任何目录清单，也不接受任意参数或用于过滤的测试用例列表。

## 指令

将私有文件 `selection.json` 的所有字节内容作为一个 UTF-8 格式的 JSON 对象，通过标准输入流发送出去。绑定操作如下：

- `checkout`、`candidate`（针对 CI 而言为具体的 Git 提交编号，而对于本地运行则使用 `worktree`）、`attempt`、`project`——这些数值都是相对于检出目录而言的，而 `projectHash` 则表示其他特定的值。`invocation` 则是每个项目所使用的唯一、简洁的 UUID。需要注意的是，这些本地标识符并不代表任何修订版本，也不意味着可以重复使用之前的运行结果。
- `tool` 和 `assemblyHash` 用于标识监督者。驱动程序还会检查整个作业的有效负载数据。`host` 关联着 `path`、`digest` 和 `version`，这些组件用于运行当前的 Dotnet 程序并选择相应的 SDK。
- `directory` 表示绝对目标位置，即 `framework` 在 `project-INVOCATION` 下被锁定后的、以 0 为起始位置的序号。需要将该项目 `restore.json` 文件中的 `restoreHash`、该目标位置对应的 `build.json` 文件中的 `buildHash`，以及 MSBuild 属性进行匹配。将 `assembly` 设为本次内部构建的精确 `TargetPath`，`targetHash` 设为该文件的哈希值，`payloadHash` 设为 `payload.json` 的哈希值。后者列出运行时文件、符号文件及各自的哈希值。
- 对于 xUnit 适配器而言，`runner` 就等于 `vstest`，否则就是 `mtp`。`cases` 是从驱动程序中选取出的非空且唯一的值。`listCommand` 和 `methodsCommand` 则是实际的发现参数列表，其中包含了宿主信息（对于 MTP 来说，这个参数为空）。`listingHash` 用于标识 `listing.txt` 文件中记录的原始发现结果的标准输出内容；`methodsHash` 则用于标识 VSTest 对应的 FQN 文件 `names.txt`，对于 MTP 而言，该字段值为空。所有这些标识符均应使用小写字母表示的 SHA-256 哈希值进行生成。

## 交付

以独占方式预留 `test.started`。拒绝已有或以链接形式存在的 `tests.trx`。仅调用一次选定的 dotnet 宿主，用参数列表分别传入程序集和目录。

- VSTest：`vstest ASSEMBLY --Logger:trx;LogFileName=tests.trx --ResultsDirectory:DIRECTORY`。
- MTP：`ASSEMBLY --results-directory DIRECTORY --report-trx --report-trx-filename tests.trx`。

使用[处理流程协议](command-results.md#process-boundary)。在提交原始数据 `order` 并进行预订报告 `dotnetExecution` 之后，还需提供包含程序内容的 `command`，如果观察到了相关现象，则需记录 `nativeExit`；当 TRX 数据可用时，也需填写 `drained` 和 `outputHash`。对于启动失败的情况，不得编造任何虚假的应对措施。非零的原生退出代码表示操作失败；在 Linux 系统中，退出代码为 128 或更高时也会导致操作中断，而报告缺失或数据流不完整同样会阻碍操作的完成。退出代码为 0 表示交付过程已经完成，且操作也取得了成功，但此时系统并不会验证处理结果是否正确。
