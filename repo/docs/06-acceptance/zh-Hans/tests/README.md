# 仓库测试

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

在仓库根目录运行 `mise exec -- uv run --locked pytest repo/tests/` 命令。若省略 `repo/tests/`，则包含 [pyproject.toml](../../../../../pyproject.toml) 中列出的组件测试套件。

| 需要检查的内容 | 测试 |
| --- | --- |
| [检出 bootstrap 目录](../../../04-contracts/zh-Hans/bootstrap.md) | [选择集判定器与实际任务](../../../../tests/test_bootstrap.py) |
| 仓库命令与 CI 报告 | [钩子命令](../../../../tests/test_scripts.py) 与 [CI 证据](../../../../tests/test_ci.py) |
| 智能体完成 | [主机事件](../../../../tests/test_agent_feedback.py)、[冻结绑定](../../../../tests/test_apm.py) 与 [相关性](../../../../../scopes/eng/tests/test_completion.py) |
| 原始输入保护 | [钩子决策](../../../../tests/test_protect_inputs.py) 与 [APM 安装](../../../../tests/test_apm.py) |
| 项目注册与测试隔离 | [项目总表模式](../../../../tests/test_catalog.py) 与 [组件布局](../../../../tests/test_component_layout.py) |
| 有限模型与预期的反例 | 适用于[仓库](../verification/README.md)和[eng](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md)配置的[TLC 运行器](../../../../tests/tlc.py)及[用例](../../../../tests/test_ownership.py) |

Pytest 加载 [worktrees.py](../../../../tests/worktrees.py) 以在测试套件间隔离 Git 和 APM 测试夹具；[CI 命令](../../../../scripts/ci.py) 同样加载 [ci_pytest.py](../../../../tests/ci_pytest.py) 以记录测试发现和执行。在共享测试套件中，所有 CLI 消费者均验证并使用 [同向构建](../../../05-design/zh-Hans/ci.md#case-evidence)。[额外模型工作进程](../../../05-design/zh-Hans/pytest.md) 没有此类测试夹具。需将 [工作进程交接](../../../../tests/test_worker_handoff.py) 与 [原生执行](../../../../../scopes/eng/tests/test_execution.py) 分开进行演练；还需通过完整的调用方测试 [重叠与回退](../../../../tests/test_native_window.py)，因为独立的检查无法演练该调度。普通的 pytest 会话按需构建其自身工具，且两种模式均不会回退到搜索路径上的安装。

## 核实保证事项

[工作区路径检查](../../../../tests/test_acceptance.py)会将声明的负责主体和路径与同一检出目录中的[经过验证的作用域证据](../../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md)进行对比。该钩子会在不启动 CLI 的情况下检查声明的路径。预检通过并不意味着整个检出目录的归属关系已经确认。

运行 `mise exec -- uv run --locked -m repo.scripts check-acceptance --json` 以执行声明；在受信任的检出目录中运行 `mise run --quiet --raw eng -- verify trace` 以处理合格的图。[交接测试](../../../../tests/test_trace_evidence.py) 演练消费者故障，并将返回的责任主体字段与实际本地查询结果进行比对。[规划测试](../../../../tests/test_selection.py) 演练 [尝试交接](../../../05-design/zh-Hans/planning.md)，包括被省略的目标和用例。这些关注点不会将文件查询转变为仅受影响的测试选择器。[路由测试](../../../../tests/test_acceptance.py) 涵盖不完整的映射、责任主体、命名及模型选择。对于合并操作，请检查 [尝试报告](../../../05-design/zh-Hans/ci.md#case-evidence) 中的 `requirements`；在 `selected`、`outcomes` 和 `exits` 中查找每个 `checks` 和 `modelChecks` 条目。对于 C#，除目标的编译输入外，还需核对 [原生位置](../../../../tests/test_native_locations.py) 是否与声明文件一致。交付脚本记录进程退出状态而非用例 ID；手动义务项包含原因但仍需单独评审。

<a name="adding-a-pytest-suite"></a>

## 添加 pytest 测试套件

对于共享根环境的测试套件，需将责任主体的测试根路径添加到 [pyproject.toml](../../../../../pyproject.toml) 中的 `tool.pytest.testpaths` 配置项。请将环境内的源代码纳入其中，并更新代码检查与类型检查的选择项。仅注册不足以运行测试。请在根目录下执行 `mise exec -- uv run --locked pytest --collect-only -q`，将生成的预期 ID 与实际结果进行比对。

在任何 `tests/` 目录下，仅当模块贡献了至少一个被收集的用例时，才保留 `test_*.py` 和 `*_test.py` 文件；CI 会报告每个缺失的模块，包括受跟踪的文件及未被忽略的新增文件。请将支持代码存入不同命名的文件中，并将测试夹具模板作为数据文件存储；手动测试套件和辅助工具无需占位用例。

<a name="isolated-python-projects"></a>

## 独立的 Python 项目

若产品需要不同的 Python 版本或依赖集，请将其原生测试保留在独立锁定的项目 `<owner>/tests/pyproject.toml` 中。声明 `[project]`（含解释器及测试依赖）、包含测试路径的 `[tool.pytest]`，并在责任主体下注册此声明文件。提交相邻的 `uv.lock` 文件，确保其不在共享 uv 工作区中，也不在根 pytest 选择范围内。使用 Python 3.11 或更高版本以支持 `tomllib`，并锁定兼容的 pytest 9 及其 pluggy 依赖：该插件监听 `pytest.SubtestReport` 及完整的钩子调用。升级时请重新检查这些接口。该项目专用于原生测试，而非仓库自动化的第二个环境。

在仓库根目录运行 `mise exec -- uv run --locked -m repo.scripts test-python` 以覆盖所有环境，或针对单个环境使用 `mise exec -- uv run --locked --project <owner>/tests -m pytest <owner>/tests`。检查组件文档中规定的前置条件。CI 会在每个隔离项目的全新环境中发现**执行前**执行阶段的用例，并独立于 pytest 配置检查模块与 Git 的一致性。缺失锁定文件、测试套件为空或在错误环境中收集用例，均会导致漏洞。根测试套件仍需同时包含常规用例和 TLC 用例。

为实际运行的平台选择特定的操作系统用例，并在文档中记录相关平台信息及限制条件。对于受支持的主机而言，如果缺少某个先决条件，也不能将其视为操作系统层面的限制；任何被跳过的用例都不应被视为已被覆盖。

## 组件模型

若要将已审查的参数化 TLC 系列与常规测试或有序测试结合使用，请遵循[模型注册](../../../05-design/zh-Hans/pytest.md#model-enrollment)流程。需检查原始输入数据与断言内容，并保留所有配置设置。切勿注册那些会构建或使用共享工具、写入共享文件，或依赖于其他测试结果的测试用例。比较时，应关注逻辑结果与实际执行情况，而不仅仅是工作进程的执行耗时。

将组件的用例保留在其专属的 pytest 测试套件中，并使用 `@pytest.mark.tlc` 标记模型运行；调用 [run_tlc](../../../../tests/tlc.py) 时，传入责任主体的根目录、全新的 `tmp_path`、模块名称以及不带扩展名的配置名称；将规范文件置于 `specs/` 目录下，将配置文件置于 `verification/` 目录下；[Python 运行器](../../../../scripts/ci.py) 会将 Git 中的 `verification/*.cfg` 项目枚举列表与实际通过此辅助函数提供给 TLC 的路径进行比对；同时保留本地枚举列表测试：它们能提供更快的反馈；临时判定器无法覆盖已提交的配置；对于完整运行，请使用 `expect_states`；对于负向用例，断言应包含退出状态和精确的违反情况，而不仅仅是非零退出状态；使用 `expect_invariant` 来区分初始状态违反与后续违反；生成的判定器可以使用临时责任主体，并显式提供 `timeout` 和 `fingerprint`；对于 `PrintT` 输出，请传递 `trace=tmp_path / "expected.txt"` 并比对观测到的行以及模型判定结果；切勿复用先前运行的文件。

对于[共享协议](../groups.md#group-002)而言，应将配置信息保留在其责任主体处，仅将参与该协议的根目录传递给 `run_tlc(..., participants=(orders, billing))` 函数。这样，TLC 在搜索时只会包含每个参与者的 `specs/` 目录，而不会包含其验证封装文件或所有组件组的成员文件。采用这种配置方式，各目录中的模块文件名必须保持唯一性，尤其是责任主体的 `specs/` 和 `verification/` 目录。此外，从模型导入过程中并不会自动生成项目总表或测试选择列表。

<a name="nodejs-workspaces"></a>

## Node.js 工作区

在采用 Node 时，需在仓库的 mise 配置文件中固定 Node 和 pnpm 版本并锁定；在根目录 `pnpm-workspace.yaml` 中选定包并提交 `pnpm-lock.yaml`；确保生成的输出文件不纳入 Git。用于共享开发工具的私有工作区声明文件不属于组件；实际使用的包（包括示例消费者）应注册到责任主体的 catalog 中。

从**干净、可信的检出目录**使用 `mise exec -- uv run --locked -m repo.scripts test-node` 开始，该命令检查已提交的 HEAD，而非未提交的编辑内容。对于 `mise ls --project --json node` 列出的每个项目所选 Node 版本，需使用新的克隆，验证 `node --version`，并保持结果独立；若声明多个 Node 行，请使用 mise 数组，并在运行检查前对每个版本执行锁定和安装。每次检出均执行冻结安装，并按顺序依次执行每个 pnpm 成员声明的 `lint`、`typecheck`、`test`、`build` 和 `test:delivery` 脚本。保持交付检查在本地进行；它们可以消耗打包归档，但绝不允许发布该归档。

若要将 `test:delivery` 作为文件见证引用，请使用单一直接脚本（如 `node tests/verify.mjs`，路径前加 `./` 亦可接受）。文件应位于选定成员的 `tests/` 下，路径段仅由 ASCII 字母、数字、点、连字符和下划线组成，禁止遍历。包含选项、重定向、Shell 运算符、注释或其他参数的命令仍作为成员步骤运行，但提及文件并不等同于验证该文件。

具有测试的成员必须对其代码进行类型检查。`typecheck` 脚本应以 TypeScript 编译器结尾，并转发 `--listFiles --pretty false` 参数，将常规测试文件包含在编译中。对于 JavaScript 测试，请使用 `allowJs` 选项，并在文件开头添加 `// @ts-check` 注释，以便该配置随文件生效。运行器会同时检查编译器输入和运行时发现的内容。请单独评审编译器设置及任何被抑制的诊断信息。安装和构建过程可能会执行原生包中的钩子。在提交之前，请使用包自身的命令进行修改。将生命周期代码保留在包的 `build/` 目录中，检查代码保留在 `tests/` 目录中；仓库命令仍保留在 [共享入口点](../../../../scripts/__main__.py)。

使用 `"test": "vitest run"` 命令，并在成员的 `tests/` 目录下使用 Vitest 5 编写测试用例。CI 收集动态用例，将其相对文件路径和嵌套名称与 JSON 报告进行匹配。在测试文件路径后保留 `::` 作为分隔符。CI 要求每个符合 `*.test.*` 或 `*.spec.*` 格式的 JavaScript 或 TypeScript 常规文件都必须贡献。缺少工作区、排除的文件、重复的用例标识符或跳过的用例均无法通过。测试夹具数据应使用非测试后缀。没有测试的工作区成员无需声明虚拟测试命令。请单独验证根工作区之外的示例。

两个调用方均使用所选的[eng 工作进程](../../../../../scopes/eng/docs/04-contracts/zh-Hans/node.md)进行测试。若需进行本地记录，可在 `test-node` 命令中添加 `--report /fresh/external/path.json` 选项。详情请参阅[检查内容](../../../05-design/zh-Hans/node.md)及[交接规则](../../../../tests/test_node_delivery.py)。本地测试不会生成最终的合并结果。[该处理流程](../../../../../scopes/eng/tests/test_node_execution.py)无需安装 Node 环境，仅当使用工作区时才需要这些工具。

<a name="ruby-gems"></a>

## Ruby 宝石

在采用某个 Gem 时，应使用 mise 来选择并锁定相应的 Ruby 版本。在组件的根目录下，使用一个[主要的 Gemspec 文件](../../../../../scopes/eng/docs/04-contracts/zh-Hans/project-inspection.md#ruby-gems)，其中指定 `Gemfile`、`Gemfile.lock` 以及 Bundler 4、RSpec 3 和 StandardRB 等配置选项。示例代码应放在 `*_spec.rb` 文件中的 `tests/` 部分；例如，可以在 `.rspec` 中使用 `--default-path tests` 和 `--require spec_helper`。请确保所有示例代码都能被正常执行，其执行结果应被保存在临时存储目录中，即使这些目录被标记为“忽略检出目录”也不行。切勿依赖全局配置或用户选项来决定这些设置；对于实际交付测试所需的任何外部工具，也必须确保它们能够被正确使用。

在可丢弃且受信任的检出目录中，从组件运行项目的冻结包及 `bundle exec standardrb` 和 `bundle exec rspec`；[完整作业](../../../05-design/zh-Hans/ruby.md) 还会检查实际的文件和示例覆盖情况，并配合原生的 [RSpec 钩子](../../../../tests/ci_rspec.rb)。每个索引见证在其文件中必须使用唯一的叶级描述。在适用时，需分别要求包构建、内容以及隔离的消费者观测结果；已加载的源模块无法确立 gem 已被交付。

## 全面执行尝试覆盖

[评估](../../../05-design/zh-Hans/assessment.md)应结合最初的选型结果与实际观测结果进行，而不仅仅是对比两组最终标签。需分别检查[计划协调性](../../../../tests/test_selection.py)、[判断依据](../../../../../scopes/eng/tests/test_assessment.py)以及[交付结果](../../../../tests/test_assessment_handoff.py)。独立的测试命令仅能为其自身的工作提供证据。

<a name="native-net-suites"></a>

## 原生 .NET 测试套件

在可信的检出目录（checkout）中运行 `mise exec -- uv run --locked -m repo.scripts test-dotnet` 命令。该命令与 CI 中的原生检查机制一致，会构建 `tests/` 目录下所有被跟踪或未被忽略的 `*.csproj` 文件，并在 Release 模式下以锁定恢复（locked restore）方式构建，包含辅助文件。可使用 [Project.csproj.in](../../../../tests/fixtures/Project.csproj.in) 等模板作为测试夹具（fixture）数据。

对于本地证据，需添加 `--report PATH` 参数并指定一个全新的外部路径。[驱动程序](../../../05-design/zh-Hans/dotnet.md) 会检查你的工作树，包括未提交的更改；它针对 [每个测试目标](../../../../../scopes/eng/docs/04-contracts/zh-Hans/dotnet.md) 使用一次匹配的 CLI 构建进行“执行尝试”。这并非针对所有内容的整次“执行尝试”验证。

运行器将 Git 中 `tests/` 目录下的 C# 源代码与测试构建及辅助构建在各框架下通过 MSBuild `Compile` 输入生成的代码并集进行对比。即使所有发现的用例均通过，若存在位于项目旁的松散测试用例，仍视为缺口。请将未编译的测试夹具模板保留为 `.cs.in` 文件。编译过程不能证明测试用例已被发现或断言了正确结果。

对于每个目标框架，MSBuild 会通过 `IsTestProject`、`IsTestingPlatformApplication` 或 `UsingMSTestSdk` 标识测试项目。未设置任何正向标志的辅助项目会被构建但不会运行。即使其他测试通过，[eng 测试套件](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md) 也是必需的；在移动或添加测试套件时，请审查项目列表和测试 ID；删除声明可能会改变选择结果。

为**所有**选中的框架安装运行时。每个目标都需要独立的可执行文件和 TRX 报告。默认使用 Microsoft.Testing.Platform 配合 JSON 发现模式。对于引用 `xunit.runner.visualstudio` 的 xUnit 项目，请使用 VSTest，并为每个用例指定唯一的完全限定显示名称（包含每条理论行的参数后缀），使其与 TRX 名称匹配。[方法可跨越多个批次](../../../05-design/zh-Hans/ci.md#work-within-one-attempt)，但这并非用例身份。重复的用例选择、不支持的运行器格式或缺失的报告会导致遗漏。

例如，向理论传递异常对象可延迟枚举至执行时；长值也可能坍缩为相同的显示名称。请使用简短、唯一且可序列化的键，并在测试内构建原始测试夹具。对比新旧场景时，不仅要看计数，更要审视内容差异。切勿依据报告的 TRX 行来定义预期行。该命令执行构建逻辑和测试；[eng 项目总表验证](../../../../../scopes/eng/docs/01-governance/zh-Hans/README.md) 则既不执行构建也不执行测试。

NuGet 生成锁文件时可能未包含末尾换行符。若检查发现此问题，请使用 `mise exec -- hk util end-of-file-fixer --fix path/to/packages.lock.json` 命令修复该文件，随后评审变更并重新执行锁定构建。切勿仅为了修复文本格式诊断信息而重新生成依赖关系图。
