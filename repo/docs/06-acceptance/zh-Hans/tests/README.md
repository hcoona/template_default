# 仓库测试

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · 简体中文机器译本，请以原文为准。

在仓库根目录中运行 `mise exec -- uv run --locked pytest repo/tests/` 命令。如果省略 `repo/tests/`，则会包含 [pyproject.toml](../../../../../pyproject.toml) 文件中列出的所有组件测试套件。

| 需要检查的内容 | 测试 |
| --- | --- |
| [从检出目录启动](../../../04-contracts/zh-Hans/bootstrap.md) | [判定器选择与实际任务](../../../../tests/test_bootstrap.py) |
| 仓库命令与 CI 报告功能 | [钩子命令](../../../../tests/test_scripts.py)与[CI 证据](../../../../tests/test_ci.py) |
| 智能体任务完成 | [宿主事件](../../../../tests/test_agent_feedback.py)、[冻结的绑定关系](../../../../tests/test_apm.py)和[相关性](../../../../../scopes/eng/tests/test_completion.py) |
| 原始输入保护 | [钩子决策](../../../../tests/test_protect_inputs.py)与[APM 安装](../../../../tests/test_apm.py) |
| 项目注册与测试隔离 | [目录清单模式](../../../../tests/test_catalog.py)与[组件布局](../../../../tests/test_component_layout.py) |
| 有限模型与预期的反例 | 适用于[仓库](../verification/README.md)和[eng](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md)配置的[TLC 运行器](../../../../tests/tlc.py)及[案例](../../../../tests/test_ownership.py) |

pytest 会为不同测试套件中的 Git 测试夹具和 APM 测试夹具加载[worktrees.py](../../../../tests/worktrees.py)；[CI 命令](../../../../scripts/ci.py)也会加载[ci_pytest.py](../../../../tests/ci_pytest.py)以记录测试的发现过程和执行结果。在那些共享测试套件中，所有的 CLI 使用方都会验证并使用[相同的直接构建方式](../../../05-design/zh-Hans/ci.md#case-evidence)；而[额外的工作进程](../../../05-design/zh-Hans/pytest.md)则没有这样的测试夹具。应将[工作进程的交接](../../../../tests/test_worker_handoff.py)与[原生执行方式](../../../../../scopes/eng/tests/test_execution.py)分开进行测试。同时还需要通过完整的调用方来检验[重叠处理机制与回退策略](../../../../tests/test_native_window.py)；单独进行的测试无法验证这种调度机制是否正常工作。普通的 pytest 会话会在需要时自行构建相应的工具，这两种模式都不会回退到搜索路径中已有的安装版本。

## 核实保证事项

[工作区路径检测](../../../../tests/test_acceptance.py)会将声明的责任主体路径及验证依据与同一检出目录中的[已验证作用域证据](../../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md)进行比对。该钩子会在不启动 CLI 的情况下检查这些声明的路径。预检通过并不意味着整个检出目录的归属关系已经得到确认。

运行 `mise exec -- uv run --locked -m repo.scripts check-acceptance --json` 命令即可完成声明处理。在可信的检出目录中执行 `mise run --quiet --raw eng -- verify trace` 命令，即可对符合条件的图结构进行验证。[交接测试](../../../../tests/test_trace_evidence.py)会模拟使用方出现的故障，并将返回的责任主体信息与实际的本地查询结果进行对比。[测试计划制定](../../../../tests/test_selection.py) 需涵盖 [执行尝试交接](../../../05-design/zh-Hans/planning.md) 中的所有内容，包括那些被遗漏的目标和情况。不过，这些问题并不会使某个文件查询自动成为仅针对受影响对象的测试选择器。[路由测试](../../../../tests/test_acceptance.py) 主要涉及映射关系不完整、责任主体不明确、命名规范不规范以及模型选择不当等问题。在进行合并操作时，需要检查 [执行尝试报告](../../../05-design/zh-Hans/ci.md#case-evidence) 中与 `requirements` 相关的内容。检查 `selected`、`outcomes` 和 `exits` 中的每一项 `checks` 和 `modelChecks` 内容。对于 C# 语言，除了查看目标代码的编译输入文件外，还需核对 [原生代码位置](../../../../tests/test_native_locations.py) 是否与声明文件一致。交付脚本会通过进程退出来标记执行结果，而非使用案例编号；而对于人工执行的操作，虽然有相应的理由作为依据，但仍需进行单独的评审。

<a name="adding-a-pytest-suite"></a>

## 添加 pytest 测试套件

对于那些共享相同根环境的测试套件，需要将相应责任主体的测试根路径添加到[pyproject.toml](../../../../../pyproject.toml)文件中的 `tool.pytest.testpaths` 列表中。同时，还需要将这些测试源代码包含在该环境中，并更新相应的代码检查工具配置。仅仅完成注册操作是无法运行测试的。可以通过在根目录下执行 `mise exec -- uv run --locked pytest --collect-only -q` 命令来验证 ID 是否正确。

在任何 `tests/` 目录下，应将 `test_*.py` 和 `*_test.py` 这些文件名称保留给那些至少包含一个测试用例的模块。CI 系统会报告所有缺失的模块，包括那些被跟踪的文件以及那些未被忽略的新添加文件。辅助代码应保存在名称不同的文件中，而测试夹具模板则应作为数据文件进行存储。对于人工编写的测试套件和辅助工具来说，不需要使用占位测试用例。

<a name="isolated-python-projects"></a>

## 独立的 Python 项目

如果某个产品需要使用不同的 Python 版本或依赖项集合，那么应该将其原生测试代码保存在 `<owner>/tests/pyproject.toml` 这个独立锁定的项目中。在该文件中，需要声明 `[project]` 部分，包括所使用的解释器以及测试依赖项；同时还需要声明 `[tool.pytest]` 部分，指定测试脚本的路径。完成这些配置后，需将这个清单在相应的责任主体下进行注册，最后提交相应的 `uv.lock` 文件。请将其放在非共享的 uv 工作区中，也不要将其包含在 pytest 的默认选择范围内。使用 Python 3.11 或更高版本来运行 `tomllib`，并确保使用与 pytest 9 兼容的插件及其依赖项：该插件会监控 `pytest.SubtestReport` 以及所有的钩子调用功能。在升级软件时，请重新检查这些接口是否仍然兼容。该项目用于原生测试，并非用于仓库自动化管理的第二种环境。

在所有环境的仓库根目录中运行 `mise exec -- uv run --locked -m repo.scripts test-python` 命令；如需针对特定环境执行该命令，可使用 `mise exec -- uv run --locked --project <owner>/tests -m pytest <owner>/tests`。请务必检查此组件文档中规定的先决条件。CI 在**执行前**为每个隔离项目创建全新环境并发现用例，同时独立于 pytest 配置，将模块与 Git 中的记录核对。锁文件缺失、测试套件为空或在错误环境中收集用例，都会造成验证缺口。根套件仍须同时包含常规用例和 TLC 用例。

为特定的操作系统选择相应的测试用例，确保这些用例能够真实反映此平台的环境。在记录测试用例的同时，也要详细说明所测试的平台环境及其限制条件。如果某个受支持的宿主上缺少必要的先决条件，这并不能被视为操作系统层面的限制；因此，千万不要将那些被跳过的测试用例视为已经完成测试。

## 组件模型

若要将经过审查的参数化 TLC 系列与常规测试或有序测试结合使用，请遵循[模型注册](../../../05-design/zh-Hans/pytest.md#model-enrollment)流程。需要检查原始输入数据及断言结果，并保留所有配置设置。切勿注册那些会构建或使用共享工具、写入共享文件，或依赖于其他测试结果的测试用例。在比较测试结果时，应关注逻辑输出与实际执行结果是否一致，而不仅仅是工作进程的执行时间长短。

应将某个组件的测试用例放在其专属的 pytest 测试套件中，并使用 `@pytest.mark.tlc` 标记相关的模型运行测试。调用[run_tlc](../../../../tests/tlc.py)函数时，需要传入责任主体的根目录路径、一个新的 `tmp_path` 文件夹路径、模块名称以及不带扩展名的配置文件名称。将测试规范文件保存在 `specs/` 目录下，将配置文件保存在 `verification/` 目录下。[Python 运行器](../../../../scripts/ci.py)会将 Git 中的 `verification/*.cfg` 清单文件与通过该辅助工具实际传递给 TLC 的路径进行对比。同时，也建议进行本地清单测试，因为它们能更快地提供反馈结果。临时判定器无法覆盖已经提交过的配置信息，因此对于完整的测试流程，应使用 `expect_states` 工具。对于负面案例，应同时断言退出状态以及具体的违规行为，而不仅仅是非零退出状态。使用 `expect_invariant` 可以区分初始状态下的违规行为与后续发生的违规行为。生成的判定器可以使用临时责任主体，并明确指定 `timeout` 和 `fingerprint` 参数。对于 `PrintT` 的输出结果，需要传入 `trace=tmp_path / "expected.txt"`，并对比实际观察到的数据行以及模型的判断结果。切勿重复使用之前运行时生成的文件。

对于[共享协议](../groups.md#group-002)而言，应将相关配置保留在其责任主体处，仅在调用 `run_tlc(..., participants=(orders, billing))` 时传递参与其中的组件组。这样，TLC 在搜索过程中只会包含每个参与者的 `specs/` 文件，而不会包含其验证封装文件或该组件组的所有成员信息。使用此选项时，各目录清单中的模块文件名必须保持唯一性，包括责任主体所在的 `specs/` 目录和 `verification/` 目录。导入模型后，系统不会自动进行任何目录清单或测试用例的选择。

<a name="nodejs-workspaces"></a>

## Node.js 工作区

在采用 Node 时，需将 Node 及 pnpm 添加到仓库的 mise 配置中并进行锁定。在根目录下的 `pnpm-workspace.yaml` 文件中选择所需的包，然后提交 `pnpm-lock.yaml` 文件。请确保生成的锁定文件不会被纳入 Git 版本控制。用于共享开发工具的私有工作区清单并不属于组件范畴。实际使用的包（包括示例使用方）应被注册到责任主体的目录清单中。

在**干净且可信的检出目录**中运行 `mise exec -- uv run --locked -m repo.scripts test-node`。此命令检查已提交的 HEAD，不包括尚未提交的改动。对 `mise ls --project --json node` 列出的每个项目选定的 Node 版本，都使用新的克隆，核对 `node --version`，并分别保留结果。用 mise 数组声明多个 Node 版本系列，运行检查前锁定并安装每个版本。在每份检出目录中执行冻结安装，再依次运行每个 pnpm 成员声明的 `lint`、`typecheck`、`test`、`build` 和 `test:delivery` 脚本。交付检查只在本地进行，可以使用打包后的归档，禁止发布。

若要将 `test:delivery` 作为文件验证依据，请使用如下直接脚本格式，例如 `node tests/verify.mjs`（路径前加 `./` 也是可行的）。该文件应位于所选成员的 `tests/` 目录下，其路径由 ASCII 字母、数字、点号、连字符及下划线组成，且不允许使用递归路径结构。包含选项、重定向操作、shell 操作符、注释或其他参数的命令仍然会作为单独的步骤来执行，但仅仅提及文件名称并不会对该文件进行验证。

包含测试的成员必须对测试进行类型检查。`typecheck` 脚本最后应调用 TypeScript 编译器，转发 `--listFiles --pretty false`。这次编译必须包含常规测试文件。对于 JS 测试，使用 `allowJs`，并在文件开头写上 `// @ts-check`，让类型检查设置随文件一起移动。运行器会检查编译器的输入参数以及运行时发现机制。请分别审查编译器设置及被抑制的诊断信息。安装和构建过程可能会执行原生包中的钩子函数。在提交更改之前，请使用该包自带的命令进行相应的修改操作。将生命周期相关的代码放在包的 `build/` 目录中，并将其保存在 `tests/` 目录中；而那些用于构建的命令则仍应保存在 [共享入口点](../../../../scripts/__main__.py) 上。

使用 `"test": "vitest run"` 命令，并结合 Vitest 5 来运行位于成员目录 `tests/` 下的测试用例。CI 会自动收集这些动态测试用例，将其对应的文件路径及嵌套层次结构与 JSON 报告中的信息进行匹配。在测试文件路径后，请使用 `::` 作为分隔符。CI 要求所有格式为 `*.test.*` 或 `*.spec.*` 的 JavaScript 或 TypeScript 测试文件都必须被纳入测试流程中。如果缺少测试夹具、有被排除在外的文件、重复的用例标识符，或者有被跳过的用例，那么测试就无法通过。对于测试夹具数据，应使用非测试后缀进行命名。如果某个测试夹具成员不包含任何测试用例，那么无需声明虚拟的测试命令。对于位于根测试夹具之外的示例文件，需要单独进行验证。

两个调用方都会使用选定的[eng 工作进程](../../../../../scopes/eng/docs/04-contracts/zh-Hans/node.md)。对于本地记录的添加操作，需要在 `test-node` 参数中加入 `--report /fresh/external/path.json` 选项。详情可参考[需要检查的内容](../../../05-design/zh-Hans/node.md)以及[交接控制规则](../../../../tests/test_node_delivery.py)。本地运行并不会生成最终的合并结果。[该处理流程](../../../../../scopes/eng/tests/test_node_execution.py)无需安装 Node 环境，只有在使用工作区时才需要这些工具。

<a name="ruby-gems"></a>

## Ruby gem 包

在采用某个 Gem 时，应通过 mise 工具选择并锁定相应的 Ruby 版本。在组件根目录下，使用[主要 Gemspec 文件](../../../../../scopes/eng/docs/04-contracts/zh-Hans/project-inspection.md#ruby-gems)版本搭配 `Gemfile`、`Gemfile.lock` 以及 Bundler 4、RSpec 3 和 StandardRB。示例代码应放在 `*_spec.rb` 文件中的 `tests/` 部分；例如，在 `.rspec` 中可以使用 `--default-path tests` 和 `--require spec_helper` 版本。确保所有示例都处于启用状态，并将输出结果保存在临时存储目录中，甚至包括那些被忽略的检出目录路径。不要依赖全局配置文件或用户选项来决定这些设置。对于实际交付测试所需要使用的任何外部工具，也必须确保它们能够正常使用。

在一次性、可信任的检出目录中，可以使用该项目冻结后的包文件，然后通过该组件中的 `bundle exec standardrb` 和 `bundle exec rspec` 命令来执行相应的测试。[完整的作业流程](../../../05-design/zh-Hans/ruby.md)还会使用原生的 [RSpec 钩子](../../../../tests/ci_rspec.rb)来检查实际代码文件及示例代码的覆盖范围。对于文件中每一个被索引的验证依据，都应使用唯一的描述性名称来进行标识。在适用的情况下，应分别记录软件包的构建过程、内容以及使用方获得的观测结果；一个已加载的源模块无法证明某个软件包确实已经交付给使用方。

## 单次执行的完整覆盖范围

[评估](../../../05-design/zh-Hans/assessment.md)应当结合最初的选型结果与实际的观测结果来进行，而不仅仅是对比两组最终的标签。需要分别检查[计划协调情况](../../../../tests/test_selection.py)、[判断结果](../../../../../scopes/eng/tests/test_assessment.py)以及[交付情况](../../../../tests/test_assessment_handoff.py)。一个独立的测试命令仅能为其自身的工作提供证据。

<a name="native-net-suites"></a>

## 原生 .NET 测试套件

在可靠的检出目录中运行 `mise exec -- uv run --locked -m repo.scripts test-dotnet` 命令。这与 CI 中的原生检测过程相同：该命令会构建 `tests/` 目录下所有被跟踪或未被忽略的 `*.csproj` 文件（包括辅助文件），并且会使用锁定的方式来执行恢复操作。对于测试夹具数据，可以使用诸如 [Project.csproj.in](../../../../tests/fixtures/Project.csproj.in) 这样的模板。

对于本地证据，需添加 `--report PATH` 参数，并指定一个有效的外部路径。[驱动程序](../../../05-design/zh-Hans/dotnet.md)会检查你的工作目录，包括所有未提交的更改。对于[每个测试目标](../../../../../scopes/eng/docs/04-contracts/zh-Hans/dotnet.md)，它都会使用对应版本的 CLI 构建结果来进行验证。这种验证方式并非执行尝试式的全面验证。

运行器会将 Git 中 `tests/` 目录下的 C# 源代码与所有测试构建及辅助构建在各个框架下通过 MSBuild `Compile` 命令生成的代码进行比较。即使所有检测到的用例都通过了测试，但如果某个测试与其所属项目分离存在，那么仍然属于缺陷。那些不需要编译的测试夹具模板应保存为 `.cs.in` 文件。需要注意的是，编译过程并不能证明某个测试已经被成功执行，也不能验证其是否产生了正确的结果。

对于每个目标框架，MSBuild 会通过 `IsTestProject`、`IsTestingPlatformApplication` 或 `UsingMSTestSdk` 来识别测试项目。那些没有这些标志的辅助程序虽然会被构建出来，但不会被执行。即使其他测试都通过了，[eng 测试套件](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)也是必需的。在移动或添加测试套件时，请仔细审核项目列表和测试 ID；删除某个项目的声明可能会导致选择结果发生变化。

为所选的**所有**框架安装运行时环境。每个目标都需要对应的可执行文件以及 TRX 报告。默认使用的是 Microsoft.Testing Platform，且发现机制采用 JSON 格式。对于那些引用了 `xunit.runner.visualstudio` 的 xUnit 项目，应使用 VSTest，并且每个测试用例都需要指定一个唯一的、完整的显示名称，该名称中必须包含每条测试规则对应的参数后缀，同时这个显示名称也需要与相应的 TRX 名称保持一致。需要注意的是，[某个方法可以跨越多个测试批次执行](../../../05-design/zh-Hans/ci.md#work-within-one-attempt)，但这种方法名称并不能作为识别单个测试用例的唯一依据。重复的案例选择、不支持的运行器格式以及缺失的报告都导致了这些漏洞的存在。

例如，将异常对象传递给测试夹具，可以延迟直到执行时才进行枚举操作。长度较长的值也可以被简化为相同的显示名称。应使用简短、独特且可序列化的键，并在测试内部构建原始的测试夹具。比较旧方案和新方案时，不仅要关注它们的计数结果，还要进行其他方面的对比分析。不要使用报告中的 TRX 记录来判定哪些记录是预期的结果。该命令会执行构建逻辑并进行测试，而[eng 目录清单验证](../../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)并不会执行这些操作。

NuGet 在生成 lockfile 时可能会忽略最后的换行符。如果检查发现文件中存在这样的问题，可以使用 `mise exec -- hk util end-of-file-fixer --fix path/to/packages.lock.json` 命令来修复该文件。完成修复后，请进行评审并重新运行构建过程。需要注意的是，仅仅为了修复格式问题而重新生成依赖关系图是不必要的。
