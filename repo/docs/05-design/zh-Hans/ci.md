# 在 GitHub 上检查拉取请求

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../ci.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[工作流](../../../../.github/workflows/ci.yml)为该仓库配置了一个 Linux 作业，以实施所提出的 [CI 协议](../../02-architecture/zh-Hans/ci.md)。该作业在一次执行尝试中运行所有检查。重试单个失败消息需要再次运行整个流程，但无需在多个作业或多次尝试的报告中进行筛选。即便后续将这些检查拆分，[每项检查的契约](../../04-contracts/zh-Hans/ci.md#request)仍允许独立重试。

## 请求并检出目录

在打开、重新打开、同步及编辑事件中，使用 [`pull_request`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request)。编辑可能更改目标分支，这也会重新运行标题相关的检查。使用由 GitHub 托管的运行器，仅以只读方式访问内容，不使用仓库密钥，且不共享构建缓存。通过 [完整提交 ID](https://docs.github.com/en/actions/reference/security/secure-use) 固定操作。

使用 [检出目录](https://github.com/actions/checkout)，保留完整历史记录且不使用持久化凭据。将事件的合并提交作为候选版本。使用 [mise](https://github.com/jdx/mise-action) 安装锁定工具并运行 [CI 命令](../../../scripts/ci.py)。[过渡性驱动程序](../../02-architecture/zh-Hans/engineering-platform.md#cutover)协调运行过程；[eng assess](assessment.md)决定最终的完全自动化判定结果。传递以下值作为数据。

| 值 | 源 | 使用 |
| --- | --- | --- |
| 候选版本 | `github.sha` | 在验证前后，将完整 ID 与干净检出目录进行比对。 |
| 目标与源 | `github.event.pull_request.base.sha` 和 `head.sha` | 按顺序匹配合并对象的两个父提交。不匹配会导致请求的比较无法解决。 |
| 执行尝试 | [仓库、运行 ID 及执行尝试](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#github-context) | 为每项观测结果确定对应的运行日志条目。 |

<a name="work-within-one-attempt"></a>

## 在一次执行尝试内完成工作

在检出目录之外的临时存储区启动，且保持选择集与 [CI-001](../../03-requirements/zh-Hans/ci.md#ci-001) 的结果分离。修订版标识已检入的输入。在同一执行尝试中记录解析后的工具、选定的 .NET SDK、已安装的运行环境以及 [实际 CLI 构建](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#building-on-demand)。根据相对路径识别特定于运行环境的依赖项，因为可移植程序集与特定于平台的程序集可能共享文件名。

| 检查 | 选择集与观测结果 |
| --- | --- |
| 文件 | 运行候选代码的 `hk check --all` 命令。 |
| 消息 | 遍历完整的历史记录，执行 `git rev-list head ^base` 命令。对于每个提交 ID，读取该提交对象中第一行空行之后的内容，并在临时文件上运行候选者的 `hk run commit-msg` 命令。如果遇到错误信息，继续执行后续操作。 |
| 仓库与模型 | 在执行之前，先收集所有节点的 pytest ID。在共享环境中，可以根据 `tlc` 标记对节点进行分组，然后分别运行相应的测试用例。对于被单独锁定的测试项目，其测试用例会按照未过滤的状态进行执行。[pytest 插件](../../../tests/ci_pytest.py)会分别记录测试用例的设置阶段、执行阶段和清理阶段的[报告结果](https://docs.pytest.org/en/stable/reference/reference.html#pytest.hookspec.pytest_runtest_logreport)，同时保留参数 ID 以及被跳过的用例信息。 |
| 原生：Node.js | 对于基于 pnpm 的工作区或常规的 Node 测试文件，应在新建的克隆环境中 [检查实际提交的代码树](../../../scripts/node.py)，并包含锁定的安装、选中的成员命令以及所有检测到的 Vitest 用例。 |
| 原生：Ruby | 在完成 Node 或 Node.js 检查后，需在独立的克隆环境中逐一验证每个 [gem 及其对应的 RSpec 会话](ruby.md)。 |
| 原生技术：.NET | 在单独的临时目录中 [构建测试项目](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites)。在锁定恢复模式下获取目标框架。对于每个框架，分别构建内部项目，检查其 MSBuild 测试标志，并使用独立的报告运行选定的 `TargetPath`。 |

在每个结果中保留 Node 版本信息。在成员命令执行前，先选择并验证项目的所有运行时，而不仅仅是 PATH 上的第一个。缺少某个运行时不得抑制对其余部分的检查。

这两个原生生态系统共同贡献于 [模型](../../../specs/CIEvidence.tla) 中的同一原生检查。在 pnpm 工作区中，使用 `pnpm -r list --depth -1 --json` 确定成员资格，而非仅产生结果的子集。对于 Vitest 5，运行 `list --no-static-parse` 以包含通过辅助工具注册的测试。对比成员 `tests/` 下的路径及由 ` > ` 连接的完整名称。独立检查 [缺失的文件](../../../tests/test_node.py) 与 Git 的一致性。某个包的构建或测试失败不会取消独立步骤。[Node 命令交接](node.md) 使用与 pytest 操作相同的选定 CLI。清理后的干净树无法证明某个包钩子从未写入过文件。

对于 .NET 项目，[为每个内部测试目标指定运行器](dotnet.md)，并在发现之前选择运行器。对于 Microsoft.Testing.Platform 项目，需将 `--list-tests json` 输出的 ID 与 [TRX 报告](https://learn.microsoft.com/en-us/dotnet/core/testing/microsoft-testing-platform-extensions-test-reports#visual-studio-test-reports-trx) 中的 `testId` 进行匹配。xUnit v3 运行器报告的 UID 可能与 TRX GUID 不同。对于使用 xUnit VSTest 适配层的项目，两个阶段均使用 SDK 的 `dotnet vstest`。在运行测试前，将 `--ListFullyQualifiedTests` 指定的方法集与固定 SDK 的英文 `--ListTests` 行对应的责任主体进行匹配。保留每个唯一的全名（含参数），以匹配 TRX 的 `testName`。格式不明、行名歧义或方法集不一致会导致匹配缺失。

[SDK 在每次发现事件中仅列出每种方法一次，而非每个程序集](https://github.com/microsoft/vstest/blob/v18.12.0/src/vstest.console/Processors/ListFullyQualifiedTestsArgumentProcessor.cs)。即使无源代码见证，也需对方法调用请求诊断信息。若方法重复，需包含该程序集下方的完整发现消息（含最后一批）。每行显示内容在所有批次中必须恰好出现一次，并与单独列表相符。文件中每种方法的频率必须等于包含该方法的批次数量。顺序无关紧要。保留原始文件摘要。源路径仅用于绑定，此比较无需源路径。在发现行中，重复的 `CodeFilePath` 视为缺失，而非首尾值。拒绝批次证明中的其他重复字段。升级时重新核对这些映射。切勿为让不完整运行通过而切换比较键。

对于基于索引的 C# 见证，仅凭程序集及其编译输入是不够的。仅当选定的 ID 与匹配的原生方法及文件证据对应时，才进行绑定。MTP 模式 1 提供可选的 `type.methodName` 和 `location.file`。切勿解析 MTP 显示标签或将 UID 的拼写视为方法名。即使同一方法的两个行，其标签也可能无关、缺失或相同。保留标签用于诊断。在规范化前检查原始发现文档。拒绝歧义的选填字段。若仅元数据存在歧义或不可用（例如包含未配对代理的文件或方法），则运行已识别的用例并保留其结果后退出；对于 [CI-002](../../03-requirements/zh-Hans/ci.md#ci-002)，保留源引用不可用。对于 xUnit VSTest 适配层，从方法列表的诊断流中捕获所选 SDK 的 [发现消息](https://github.com/microsoft/vstest/blob/main/docs/RFCs/0007-Editors-API-Specification.md)。将批次和完成状态与独立的行选择及程序集路径匹配。使用 `FullyQualifiedName`、`DisplayName` 和 `CodeFilePath`，而非 C# 语法的 Python 近似。诊断信封是 SDK 特定的：升级时重新检查。缺少位置证据会阻碍绑定，而非原生测试套件的执行。报告中仅保留规范化的 `nativeLocations`，而非原始诊断日志。此检查验证报告的源关联，而非语义覆盖。

即使失败后，也须完成各项独立检查。例如，浅层历史记录可能导致消息覆盖范围未闭合，而文件检查与测试仍可运行。若基础历史中可见的根提交均为无父提交的直接提交，即便头部历史被截断，也须检查这些可见的传入消息；否则，缺失的基础祖先提交中可能已包含这些提交。

[计划](../../../scripts/ci.py)：从 Git 快照中创建 pytest 环境。对于那些将 pytest 配置直接放在责任主体 `tests/` 目录下的项目，需要为这些配置创建单独的锁定机制，并使用相同的临时 uv 环境来执行测试集合和运行器任务。确保共享测试运行器及相关脚本与仓库中使用的 Python 版本保持一致；将模块路径匹配到最近的测试项目，其余模块则共享同一环境。如果某个测试集合执行失败，不会影响其他环境的运行。对于那些包含无法读取或格式错误的测试声明文件的模块，应将其放在单独的未处理分区中；在 pytest 导入这些模块进行测试之前，应先排除这些目录，即使它们被配置为共享目录也是如此。如果某个必要的预处理步骤（如读取提交对象）失败，那么整个流程就会终止，而尚未启动的消息钩子也不会被执行。

[执行适配层](pytest.md) 监督这些阶段。检查 `pytestExecutions` 以获取已封存的分配、命令及原生会话记录，包括每个 [可选的模型进程](pytest.md#model-enrollment)。`models` 出口仅属于有序的模型工作进程，须单独检查每个额外出口。用例与配置绑定仍保留在原有的逻辑测试套件中。

当 Pytest 发出具有与父节点相同节点 ID 和阶段的 `SubtestReport` 时，在投影日志中，[pytest_coverage](../../../scripts/ci.py) 会将报告映射到 [Summary](../../../specs/CIProtocol.tla) 所使用的阶段结果。单一的父节点通过即确立完成。用任何非通过的子节点结果替换该通过结果。保留冲突的父节点结果，即使所有子节点均通过，也需报告缺失的父节点。此投影依赖于结果集合而非其顺序。它无法检测已完成测试中遗漏的迭代；请使用收集的参数或检查该测试中的预期场景集。

配置了 pytest `testpaths` 模式但未收集到任何测试用例，即使其他根目录提供了全套测试套件，仍会留下缺口；同时，请将 Git 中的 [约定式测试文件](../../06-acceptance/zh-Hans/tests/README.md#adding-a-pytest-suite) 与已收集的路径进行对比。此举旨在捕获被遗漏的根目录或被忽略的模块，而非已收集模块内部缺失的单个函数。保留从失败发现中已知的缺失用例，但切勿将其作为完整选择依据。原生构建失败会为未运行的测试套件留下失败和缺口。请分别对比每个必需用例及进程退出状态。在日志中报告 [失败与缺口](../../03-requirements/zh-Hans/ci.md#ci-003)，仅当完全通过时才成功退出。评估前被中断的作业不提供通过判定。

使用 `mise exec -- uv run --locked pytest repo/tests/test_ci.py` 执行 [本地用例](../../../tests/test_ci.py)。若要重放合并操作，请以非 root Linux 用户身份，在支持 POSIX 权限的文件系统中检出包含完整历史记录的合并提交；以 root 用户身份跳过的权限测试无法判定为完全通过。请仔细评审并确认 [本地配置](../../01-governance/zh-Hans/overview.md#local-checks) 的正确性，随后使用 `mise install --locked` 安装所有工具，并运行 `mise exec -- uv run --locked -m repo.scripts ci --base BASE --head HEAD --candidate MERGE --attempt LOCAL` 命令。请将占位符替换为完整的对象 ID 及唯一的本地运行标签，并保留日志。此操作独立于 [主机验收](../../06-acceptance/zh-Hans/ci.md#github-integration) 进行。

<a name="native-overlap"></a>

## 原生重叠部分

[PLATFORM-013](../../03-requirements/zh-Hans/engineering-platform.md#platform-013) 改变的是调用方的等待时间，而非[计划](planning.md)、原生命令或独立的检查流程。当[NativeWindow](../../../specs/NativeWindow.tla)启动时，会先进行原生操作，此时不会发送任何共享请求。

利用根目录 `pnpm-workspace.yaml` 文件的存在作为时序提示（`MayOverlap`）。混合矩阵的原生阶段可能耗时较长；默认情况下，切勿仅为 .NET 添加竞争。该提示无法证明工作区的有效性。无论是否存在有效计划或工作区文件，原生阶段始终使用 [node.required](../../../scripts/node.py)。

- `Start` 用于区分新创建的 pytest 监督进程与未启动的进程；`Submit` 用于发起一次交互操作。在串行处理路径中，调用方会直接使用 `communicate` 函数进行通信；而对于并行处理场景，应将该调用提交给某个私有 I/O 线程。如果线程启动失败，需关闭相关管道，回收子进程，并记录产生的延迟及观察到的退出状态。切勿为获取执行回执而重新运行测试。
- 作为 [调用方](../../../scripts/ci.py) 的前台进程在调用任何适配器之前接管工作。`Dotnet`、`Node` 和 `Ruby` 按顺序记录独立的检查点。失败的 Node 步骤无法取消 gem 发现。即使检查未发现工作，也要关闭原生序列。同一调用方拥有所有可变观察结果。传输层仅包含进程和序列化的执行指令。`Drain` 结束该交换，可能在任何检查点之前。传输错误不能算作回复。
- `Join` 结束共享集合。等待传输及子进程完成，记录退出状态，检查任何响应并投影 [工作进程的证据](pytest.md#closure)。仅对确切的预分发失败保留现有的诊断路径。`Isolate` 代表序列中后续的所有 Python 项目（可能无项目）。在串行路径上或若共享交换无法启动，则在 Python 之后运行待处理的原生阶段。`Bind` 在 [评估](assessment.md) 之前连接已关闭的阶段。内部适配步骤不推进这些阶段边界。

应使用稳定、可靠的检出目录以及不可变的作业工具。将 .NET 构建输出设置为私密状态，同时将 Node 和 Ruby 的安装环境置于各自的克隆目录中。此外，还需确保每个 Gem 的源代码目录和临时目录均为私密状态。在评审共享的 pytest 消费者时，需检查是否存在冲突性写操作，以及是否会对原生系统产生副作用。虽然日志记录可能会交错显示，但应通过标识符来逐一核对每个结构化处理结果。需要注意的是，进度保障并不涉及资源或时间的确定性承诺，仅表示相关作业最终会按照计划被调度执行、命令会正常完成且管道连接会正常关闭。

<a name="case-evidence"></a>

## 用例证据

对于本地重放，请在现有目录中追加 `--report /fresh/external/path.json` 参数。该命令会拒绝已存在的路径或位于检出目录中的路径；若不添加此参数，将保留由 `Evidence:` 命名的新临时文件。若无完整报告，中断的运行即视为未通过。同时请保留运行日志，其中标识了生成的可执行文件及其他诊断信息。

需将 [评估及其接纳](assessment.md#reading-evidence) 与各个适配层的结果分开检查。利用报告中的 `requirements` 按责任主体和 ID 定位保证项。候选方案的验收索引定义了运行前的代表性检查；将其关联至实际选定的用例或交付出口，对于 TLA+ 路径则关联至观测到的配置。缺失的绑定即便该模块其他测试通过也会留下缺口。手动路径无自动判定。遵循关联结果与处理出口；仅选择并非成功。作用域、归属、模型契合度及精化仍需评审。

在 `test-python` 和 `ci` 中，[作业交接](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#one-job-build) 的过程相同。`prepare_eng` 会在任一工作进程启动前，于新的私有存储空间中准备一个已锁定的 [直接构建](../../../scripts/bootstrap.py)。该过程共享本地任务的构建器，但不共享其缓存。需从环境中移除 pytest 报告的目标路径。构建时不评估项目总表。仅在成功后发布启动路径及相对有效载荷摘要。部分输出并非选择结果。在验证有效载荷前，须记录观测到的进程退出码。零退出码但缺失文件属于数据缺口，而非未知的进程结果。若启动本身失败，严禁伪造退出码。

在全量 CI 中，[verify_trace](../../../scripts/ci.py) 在运行 [`eng verify trace`](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md) 前需重新校验选择。须匹配进程退出码及 [两组声明](../../06-acceptance/zh-Hans/verification/README.md#trace-evidence)。需求与决策应分别进行项目枚举列表处理。即使自动测试框架指向仅支持手动的用例，也须保留结构化声明以供评审。即使仅基于文件内容的钩子拒绝其测试套件归属，也须收集结构可读的测试链接。缺失的收集项无法提供空对比。

[文件检查](../../../scripts/acceptance.py)、CI 项目枚举列表以及 [追溯适配层](../../../scripts/trace_input.py) 均会根据各自的输入构建一个新的 `document_index`。每个索引表都会对路径进行一次排序。对于每个名称，需访问该名称本身及其逻辑父项，从而确保每个文档根目录的子序列顺序与通过 `Path.is_relative_to` 过滤所得结果一致，涵盖位置错误或非 Markdown 格式的文件。系统保留完整的文件集以用于链接和见证。适配层通过标准输入接收项目枚举列表，既不运行 Git 也不处理 Pkl；仅在需要发现文件或进行错误处理时，才导入 `subprocess` 模块。

将实际被接受的指导信息、责任主体字段以及证据所属主体字段与快照中经过验证的作用域信息以及本地文件中的观测结果进行比较；[报告消费者](../../../scripts/trace_report.py)检查这些字段的内容；对于自动匹配的情况，需将观测到的证据所属主体的直接测试套件与该声明作用域的有效测试套件及测试路径（按完整路径段）进行对比，且仅比较所提供的信息，切勿在驱动程序中推断归属关系，也不得使用不同的追溯方式来限定此响应；无论顺序如何，均独立拒绝重复项或字段变更；仅在成功时记录进程退出至 `exits.trace`、接受声明至 `decisionDeclarations` 以及限定后的 `trace`；即使追溯失败，若有观测到的绑定信息，仍保留在 `requirements` 中，此时它们属于未限定的声明而非有效图结构的证明；继续执行独立的测试套件；较窄范围的 `test-python` 驱动程序不会发出完整执行尝试的追溯或计划请求。

在完整的执行尝试中，[verify_plan](../../../scripts/ci.py) 会在分派之前将 [发现计划](planning.md) 绑定到该请求。查阅 `impact` 以获取评审提示，并结合符合条件的 `trace` 与 `plan` 以了解全部义务。被拒绝的响应会留下缺口，而非部分计划。参见 `exits.plan` 以观察进程退出。`expansion` 包含传入的提交、pytest 环境及模块输入、恢复的框架、内层构建角色、Node 版本、成员以及声明的命令。需将这些记录与 `selected`、`outcomes` 和 `exits` 进行比对，而不仅限于总数。这些记录仅针对该执行尝试；无需先前的快照即可请求所有当前检查。

每个共享工作进程中的 [会话夹具](../../../tests/worktrees.py) 在返回路径之前，将其观测结果与该选择进行匹配；缺失或变更的构建会阻碍使用，而非无关测试。驱动程序还将这两条记录与其原始内存选择进行对比。在 `inputs` 中，比较 `eng build`、`eng build repository` 和 `eng build models`；这三者需要相同的文件摘要，执行操作以及完整执行尝试中的 `eng build trace` 和 `eng build plan` 也是如此。检查日志中的每个启动路径；缺失的组装摘要会留下缺口。两条观测结果无需同时到达；它们并非针对另一次检出或新执行尝试的自动匹配。

工作流请求一个 JSON 文件，即使判定结果失败，也会以包含运行 ID 和尝试次数（14 天）的名称上传该文件。对比 `request` 与实时父用例、候选用例及尝试次数。检查 `tools`、`inputs` 项目枚举列表、`selected` IDs、`outcomes`、`exits`、`failures` 和 `gaps`。项目与目标或 Node 运行时位于 suite 键中。Python 用例 ID 包含阶段信息；切勿将阶段或运行时子测试计为额外选中的用例。`subtests` 记录按测试套件、父阶段和结果分类的子报告计数，而非参数值。对于 gem inspect [rubyExecutions](ruby.md)，检查 RSpec IDs 及风格、发现、安装、监督者和原生退出状态。对于 .NET 检查 [dotnetSetup 与 dotnetExecutions](dotnet.md#transfer-and-closure)。对于 Node 工作区检查 [nodeSetup、nodeExecutions 和 nodeDiagnostics](node.md#reading-a-report)。原生命令及其监督者均需有退出状态。报告投影并非 Vitest 草稿文件的副本。原始日志、工作目录和无关环境变量不属于工件。将私有数据排除在测试 ID 之外。缺失的上传需要调查；候选生成的工件无法证明其自身检查器的完整性。

对于本地变更，请运行 `mise exec -- uv run --locked -m repo.scripts review-scope --base BASE`。[Git 读取器](../../../scripts/review.py) 无需导入测试套件驱动即可运行，因此能够报告被删除的适配层。它将工作树（包括非忽略的新增内容）与上一提交进行比较，展示被删除项、标准变更及自动化变更。仅修改 `mise.lock` 即可替换 hk。对于由 mise 安装的 npm 工具，还需检查 `aube-lock.yaml` 中的依赖图：同一工具版本可能解析出不同的包。请同时包含所有名称：`uv.lock`、`pnpm-lock.yaml`、`apm.lock.yaml` 以及 NuGet 的 `packages.lock.json` 和 `packages.<project>.lock.json`，且不限深度。同样需标记工作区及解析输入项：`pnpm-workspace.yaml`、`nuget.config` 和 `dotnet-tools.json`。还需包含 Ruby gemspecs、Gemfile 及其锁定文件、Rakefile、`.bundle/config`、`.standard.yml`、`.rspec` 和 `.rspec-local`。在不运行解析器的情况下匹配名称，并在完整差异中审查自定义路径。同时检查 [待处理路径](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md#reading-the-answer)，以识别在工作树中被抵消的暂存编辑。对于 C# 项目，需检查构建输入和项目总表变更，并遵循 MSBuild 提示，核实继承覆盖的实际范围。读取器与自动化变更亦指向 [权限边界](../../02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)。CI 针对确切的基线（base）和候选项（candidate）记录这些提示。重命名会暴露这两条路径。这并非依赖图，不能替代完整差异，也不能作为省略测试的理由。请使用 [独立评审程序](../../../../scopes/review-verification/src/review-verification/SKILL.md)。

## 使用运行记录

请将结果与其请求关联。[重新运行](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs) 会保留原始事件的修订版信息。一旦新的执行尝试开始，请等待该执行尝试完成。切勿从先前的工作区读取结果。

在评审时，需将请求的基准、头部、合并版本及选定执行尝试与运行记录进行比对；若目标已更新，重新运行旧作业无法检查新合并，此时应获取当前合并的新 PR 事件；若不存在匹配的运行记录（包括因合并冲突导致无法执行的情况），验证状态仍保持开放。参见 [CI-002](../../06-acceptance/zh-Hans/ci.md#ci-002)。

本次集成涵盖 PR 事件。直接推送、合并队列、基于基础推送的自动刷新以及合并时的强制检查均不在其作用域内。[独立评审人](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)仍需检查工作流变更并自行执行检查。
