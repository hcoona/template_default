# 仓库检查

> [中文目录](index.md) · [原文](../repository-checks.md) · 简体中文机器译本，请以原文为准。

<a name="ecosystem-defaults"></a>

## 生态系统默认设置

在添加项目时，请参阅[生态系统默认设置](../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)。

对于在 [mise.toml](../../../../mise.toml) 中列出的工具，如果需要使用稳定的 SemVer 版本，则应使用主版本号；如果需要使用 0.x 系列版本，则应同时使用主版本号和次版本号。请将已确定的版本信息及可用的校验和数据保存在 [mise.lock](../../../../mise.lock) 文件中。可以使用 `mise lock --bump` 命令来更新这些版本信息，确保它们始终处于规定的范围内。

要升级 .NET SDK，请修改[global.json](../../../../global.json)文件中的 `sdk.version` 值，然后运行 `mise lock` 命令。同时需要对这两个文件进行评审。

<a name="where-a-rule-belongs"></a>

## 规则应归入何处

请将该规则保留在其[原始文档](document-governance.md#maintaining-decisions-and-current-rules)中。首先检查某种类型、依赖关系边界或目录结构是否能够有效防止此类错误的发生。对于每一项可重复执行的检查措施，都需要至少实施一次，并确保在本地钩子脚本以及 CI 流程中都能使用这些检查机制。当然，某些规则也可能需要人为判断来执行。

| 问题 | 应该在哪里处理它 | 示例 |
| --- | --- | --- |
| 在这个作用域内，智能体应该掌握哪些知识呢？ | 在 `AGENTS.md` 文件中添加一个简短的说明。仅针对本地存在的差异才添加嵌套指令。 | 请参阅有关如何保护原始输入的规则。 |
| 应该如何完成某项具体的任务呢？ | 为完成该项任务而专门培养的技能。 | 通过追溯某项有争议的主张背后的发言者，从而确定[评审文档](../../../../scopes/review-docs/src/review-docs/SKILL.md)的身份。 |
| 一个工具能否根据输入的数据来决定最终的结果呢？ | 模式、分析器、命令或测试。 | [ADR 索引检查](../../../scripts/adr_index.py)会将该索引与相关记录进行比对。 |
| 在什么情况下，反馈才能对智能体产生帮助呢？ | 在动作发生点设置的智能体钩子。 | 阻止任何执行尝试来编辑[原始输入](../../03-requirements/zh-Hans/original-inputs.md#input-001)的行为。 |
| 每位贡献者都应该在本地检查哪些内容呢？ | 一个用于快速获取反馈的 Git 钩子。 | [hk](#before-a-commit)会在提交之前执行索引检查。 |
| 在合并之前，宿主应该强制执行哪些结果呢？ | 必需的 CI 检查规则及受保护的合并规则。 | 候选版本必须通过构建过程才能被认可。 |
| 谁可以执行这项操作？ | 对资源或执行环境的访问权限。 | 限制能够修改受保护规则的用户范围。 |
| 一次随意的检查可能会忽略哪些问题呢？ | 独立的 AI 评审者或人工评审者会根据相关意图和证据来评估这些变更。 | 删除某个不变量可能会导致经过验证的模型所具有的保证作用减弱。 |
| 谁来负责审批对意图或风险的修改呢？ | 人类维护者。 | 判断这种较弱的保证是否可以接受。 |

使用完整差异对比结果，独立评审每一份拉取请求。当差异对比结果涉及到源代码内容时，必须完成[原始输入的评审工作](../../03-requirements/zh-Hans/original-inputs.md#input-003)。同一位独立的 AI 评审员可以同时负责这两项工作。如果评审通过，就不会产生任何关于评审已经完成的记录。是否要求宿主对评审结果进行批准，属于另一项需要另行配置的管理选项。

[Git 钩子](#before-a-commit)会在提交时被执行。[写保护检查](#agent-write-checks)会在相关工具被调用之前运行。[生命周期事件](../../04-contracts/zh-Hans/agent-feedback.md)会在会话开始和结束时分别提供反馈信息。

<a name="feedback-during-development"></a>

## 开发过程中的反馈

对于任何更改，都请遵循[相同的步骤](../../02-architecture/zh-Hans/repository-layout.md#developing-a-component)。在交接之前和交接之后，对于已注册的作用域以及仓库中的资源，请使用 `eng context`。请查阅根目录下的说明文件以及上级目录的说明文件，并阅读责任主体的文档索引；客户端无需自动加载嵌套的说明文件。如果责任主体或影响范围不明确，应予以澄清或进一步核实。请参考[影响范围与应对方案](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)来识别潜在的使用方，并进行全面发现工作。切勿擅自缩小测试套件的覆盖范围。

- **在编辑过程中：** 对于原始输入，应使用现有的写入钩子机制来提供即时保护；对于普通的编辑操作，则可以利用编译器和测试诊断信息来进行检查。切勿将宿主事件或模型的判断作为判断代码是否正确的必要条件，也无需在每次写入操作时都执行包矩阵测试。
- **提交前**，本地和 CI 均通过 hk 执行相同的快速文件检查。要快速获得反馈，可运行 `mise exec -- uv run --locked -m repo.scripts check-acceptance`。
- **在宣布完成之前：** 需使用最终输入数据重新运行受影响的使用方及负面案例测试。根据事先约定的基准标准检查[智能体状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)。需提交修订版本、检测结果、观测结果以及未完成的工作内容，包括人工评审的结果。局部测试数据不足以作为合并候选版本的依据。切勿为了关闭提醒而重复提交已提交的作业或更改用户的文件。
- **在评审阶段：** 应对完整差异以及当前的执行尝试进行[review-verification](../../../../scopes/review-verification/src/review-verification/SKILL.md)验证，尤其是当作者同时修改了相关检查规则时。独立评审必须依据先前的标准或其他可靠的需求来进行，而不能仅使用所提出的评估准则。无论是使用了钩子机制，还是满足了工作流程要求，都不意味着可以批准合并代码。

<a name="agent-write-checks"></a>

## 智能体写入检查

按照[智能体设置](../../02-architecture/zh-Hans/apm-packages.md#agent-setup)的指示来安装[钩子](../../../../scopes/protect-inputs/src/protect-inputs/.apm/hooks/originals.json)。[Python 检查工具](../../../scripts/protect_inputs.py)会尽最大努力实现[INPUT-001](../../03-requirements/zh-Hans/original-inputs.md#input-001)的功能，它会检查直接进行文件编辑、创建或应用补丁操作时所指定的路径以及实际被使用的路径。如果某个受保护的目标被选中，那么整个补丁操作都会被阻止。建议将相关的描述内容写入到派生文档中。对于[纯粹的移动操作](../../03-requirements/zh-Hans/original-inputs.md#input-005)来说，应该使用 `git mv -- old-path new-path`，并确保所选择的受保护目标位置是空闲的。

对于 shell 调用，该钩子会将命令作为数据传递给[shfmt](https://github.com/mvdan/sh/blob/v3.15.0/README.md#shfmt)，并读取其 Bash 语法树。它会检查字面形式的重定向目标以及常见的写入操作符，例如 `tee`、`sed -i` 和 `rm` 中的那些操作符。例如，`tee <<< '|' file` 这条命令会将“|”这个管道符号作为输入内容写入到 `file` 文件中。如果解析器出现故障，可以直接使用带有明确路径的工具来执行相应操作。如果解析器缺失，可以运行 `mise install --locked` 命令进行安装。

该钩子无法可靠地预测其他工具中的文件扩展操作、控制流、任意程序代码、PowerShell 命令、硬链接生成过程，也无法检测到临时文件写入操作。[只读规则](document-governance.md#original-input)同样适用于动态路径的情况，以及在没有任何钩子运行的情况下。评审者会评估提交的变更内容，但他们不会去调查是哪个工具创建了这些文件。

<a name="reviewing-changes-to-checks"></a>

## 评审对检查机制的变更

[ADR-0012](../../02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md) 规定了这一界限：即使作者同时修改了相关标准与检查工具，也必须如此操作。任何规则的变更都应同步调整其实现方式及对应的测试用例。必须从候选版本开始执行这些检查流程；即便检查结果未显示任何问题，也应对这些检查工具本身的变更进行评审。

对于每一个受到影响的保证条款，需要思考：在这一变更之后，哪些原本会失败的情况现在反而能够通过了？请用具体的例子来验证这个答案。

| 差异对比中的变化 | 需要检查的内容 |
| --- | --- |
| 需求或验收标准 | 记录对源代码中的文字描述以及相关异常情况的修改情况，同时记录维护者所做出的决策。 |
| 行为改变 | 请检查请求中的[数据链](traceability.md#what-is-required)，而不仅仅关注作者记录的那些 ID。如果数据交错顺序错误或操作方式不正确，这样的请求仍然会通过审核吗？ |
| 检查器、模型或测试工具 | 检查是否存在被遗漏的路径、较弱的断言条件、范围过窄的输入参数、被移除的不变量，以及被忽略的测试用例。 |
| 钩子、CI 或评审说明 | 检查这些钩子能够检测到哪些操作，哪些操作仍然会被执行，以及哪些变化可能会被评审者忽略。 |

即使只有评估标准发生了变化，也应当进行此次评审。对于任何因此而导致的覆盖范围减少、及其可能产生的影响，都必须提供相应的证据来支持这一变更。是否接受这种覆盖范围的减少，由维护者来决定。如果缺少差异对比内容，或者存在尚未解决的分歧，那么此次评审就应保持开放状态。

<a name="repository-scripts"></a>

## 仓库脚本

在根目录下运行 `mise exec -- uv run --locked -m repo.scripts --help`；在 `repo/` 和 `mise exec -- uv run --locked -m scripts --help` 中，也会运行相同的软件包。系统中不存在第二个运行器，也没有覆盖整个检出目录的导入路径。请保留 [现有的 argparse 入口点](../../../scripts/__main__.py) 及其类型化模块，以便后续在 [保留的操作](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md#callers-to-inspect) 中使用。[该 eng 任务](../../04-contracts/zh-Hans/bootstrap.md)使用了以 `--` 开头的相同参数格式来传递参数，其实这并非 Python 的子命令。`script-policy` 步骤会检查所有顶层命令名称，包括别名。因此，不要为并行工程开发专门的 CLI 工具；应首先遵循[职责划分原则](../../02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)来进行开发。对于子进程，应使用参数列表进行调用；如果发生失败，应返回非零状态值，并附带有用的诊断信息。测试场景和测试夹具应放在 pytest 中定义。

保持统一的脚本环境。[mise](../../../../mise.toml)选择了 Python 3.15 和 uv 作为开发环境。根目录下的[pyproject.toml](../../../../pyproject.toml)文件与[uv.lock](../../../../uv.lock)文件共同定义了这个共享的开发环境，该环境并不用于生成可分发产品。在依赖关系发生变化后，请运行 `mise exec -- uv lock` 命令来重新配置环境设置。所有命令模块都应保存在 `repo/scripts/` 目录中，这样 hk 就可以使用 `--no-dev` 选项来执行这些命令模块了。格式化、类型检查以及测试功能则使用开发组件组来完成。

请不要引入其他脚本语言、入口点、CLI 框架或针对特定脚本的依赖项。应使用 hk 和 mise 来执行命令，同时将程序逻辑与内嵌的 shell 代码片段分开。配置文件、模式以及代码生成相关功能应由 Pkl 负责处理；而原生应用程序代码、测试项目及可执行文件的相关工具则应保持原有的生态系统结构。

<a name="before-a-commit"></a>

## 在提交之前

[hk.pkl](../../../../hk.pkl) 在 `pre-commit` 和 `hk check --all` 之间执行检查操作。这些步骤会报告文本文件中存在的冲突标记、尾随的空格，以及缺失或多余的结尾换行符。作者会根据这些报告进行相应的修改，包括对 [原始输入](document-governance.md#original-input) 进行调整。

原样保留 `patches/*.patch` 中的统一差异文件。[Git 属性](../../../../.gitattributes)仅对这些文件禁用空格后紧跟制表符的诊断，因为开头的空格表示上下文，制表符属于原始源代码。[回归检查](../../../tests/test_component_layout.py)还会验证行尾空白和常规代码仍在检查范围内。

提交前钩子会使用 Git 的暂存功能。即使没有进行任何修改，它也能[暂时替换未添加到暂存区的文件](../../06-acceptance/zh-Hans/verification/README.md#temporary-writes)，从而影响最终的提交结果。因此，如果这种情况可能对原始文件造成影响，智能体就必须使用[这些文件的单独副本](../../02-architecture/zh-Hans/input-protection.md#submission)来进行操作。

[脚本检查](../../../scripts/policy.py)会拒绝 shell 脚本、自动化目录中常见的其他脚本格式、`repo/scripts/` 目录中的额外 Python 入口文件以及第三方导入模块。共享的 `repo/build/` 配置文件并不属于第二个脚本存储区域。在共享的 pytest `testpaths` 目录下，该检查还会拒绝那些以 `#!` 开头但没有任何扩展名的普通文件。删除文件后缀并不会使某个测试启动器变成测试夹具。需要手动逐一评审内嵌命令、原生交付输入文件以及新模块的用途。

以[APM 插件技能](../../02-architecture/zh-Hans/apm-packages.md#packaged-skill-commands)的形式交付给使用方的 Python 文件即为产品代码。该钩子仅能识别源代码的格式结构，因此必须通过冻结安装测试来确认文件能否正常交付。仓库验证及构建命令仍应放在共享入口点或 pytest 中执行，而不应包含在插件中。

对 Python 文件、存根文件、Ruff 配置文件、Python 清单文件或根目录下的 uv 锁触发器的修改会触发 Ruff 的代码检查、格式化验证以及 Pyrefly 工具。不过，这个钩子触发器并不会决定这些工具具体会分析哪些文件。具体覆盖的文件路径，请参阅[pyproject.toml](../../../../pyproject.toml)文件。要运行相应的[命令测试](../../../tests/test_scripts.py)，请使用 `mise exec -- uv run --locked pytest repo/tests/test_scripts.py` 命令。

[索引检查](../../../scripts/adr_index.py)会将[仓库索引](../../02-architecture/zh-Hans/adr/README.md#index)与每个已注册责任主体的本地 ADR 索引（如果存在的话）进行对比，检查其中每条记录的编号、文件名、标题和状态。系统会跳过模板文件。对于[已通过的决策](../../03-requirements/zh-Hans/development.md#dev-002)，系统会要求进行确认，并检查当前的规则以及相关的验收链接。`Test:` 类型的声明必须指向某个自动化测试路径。但这并不能证明此测试是充分的，也不能说明已经进行了评审。

`acceptance` 步骤使用相同的目录清单导出方式来检查[文档布局与交付链接](../../02-architecture/zh-Hans/documentation-layout.md#acceptance-index)。该步骤会验证责任主体本地 ID 的覆盖范围，以及从需求基础出发、通过模型或谓词连接到具体实现方案的链接关系，并对其进行检查。不过，该步骤并不会执行任何测试，也不会确认这些链接关系是否足够有效。这些仅针对文件的检查过程并不会执行任何构建操作，也不会调用 CLI。请使用[`eng verify trace`](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)来验证这些链接的归属关系及相应的决策状态。私有声明适配器仅会获取 CLI 的快照，因此它无法为钩子机制或 CI 所需的清单检查提供所需的数据。

`catalog-schema` 步骤会生成[类型化导出](../../../verification/catalog/Export.pkl)结果。它会将[repoCatalog.pkl](../../../repoCatalog.pkl)作为[目录清单](../../../verification/catalog/Catalog.pkl)导入，因此自定义输出内容无法覆盖原有的声明。请将目录清单相关输入数据保存在检出目录下的 Pkl 模块中。[评估设置](../../06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)步骤会排除外部资源以及 Pkl 项目设置文件。

该模式会检查相对路径及契约值，拒绝在同一责任主体内部出现重复的路径，要求主项目必须位于 `tests/` 目录之外，同时规定组件组所属的项目只能存放在该组对应的 `tests/` 目录中。

某个组件的 `additionalProjects` 目录中可以包含位于 `tests/` 目录内或外的文件。当前的模式无法判断这些文件中哪些用于执行测试，也无法根据文件的功能来识别那些位置错误的测试套件。因此，在进行评审时，需要仔细检查测试套件及其对应的责任主体，确保文件的位置是正确的。[请参考此链接](component-classification.md#tests)了解有关测试文件放置规则的具体要求。

<a name="catalog-verification"></a>

## 目录清单验证

预提交钩子会在不构建或安装 `eng` 的情况下，将暂存目录清单与模式进行对比检查。运行[`eng verify catalog`](../../02-architecture/zh-Hans/repository-layout.md#checking-the-catalog)可以检测归属关系，从而发现工作树中未注册的项目；运行[`eng verify layout`](../../../../scopes/eng/docs/04-contracts/zh-Hans/layout.md)则可以确保所有子项目及其 Git 路径都被正确包含在内。CI 会通过[检出目录测试](../../../tests/test_layout.py)来执行这一检查过程；而[仓库测试](../../06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository)则会结合检出目录后的构建结果来运行该命令。

请使用[候选修订版本](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#building-on-demand)的新鲜检出目录来进行合并检查。即使 Git 显示目录状态正常，且提交中缺少某个本地文件，该被忽略的本地文件仍然可以满足注册要求。

<a name="commit-messages"></a>

## 提交信息

将 [常规提交方式](https://www.conventionalcommits.org/en/v1.0.0/) 添加到文本前；对于以特定前缀开头的英文描述，需对其中的内容应用 [APA 格式的标题大小写规则](https://apastyle.apa.org/style-grammar-guidelines/capitalization/title-case) 处理规则。例如，使用 `docs(adr): Link Decisions From the Index` 可将 `From` 的首字母大写，而保持 `the` 为小写形式。同时，请确保保留标识符及工具名称的原有拼写格式。

`commit-msg` 会使用 hk 为 Git 生成的提交信息标题及自动合并规则所设定的默认类型和例外情况。[标题检查功能](../../../scripts/commit_title.py)会检测标题的第一个单词、常见的简短功能词以及由四个或更多字母组成的单词。如果标题中包含字面代码或未被识别的工具名称，这些内容需要用反引号括起来。评审者则需要负责判断这些词汇的具体词性、是否为专有名词以及它们是否属于复合词。对于每一条正在接受评审的消息，都需要单独执行这个钩子脚本。因为完整的文件检查并不需要检查提交信息。

<a name="sources"></a>

## 来源

- **2026-12-17 评审会议的智能体总结。** 维护者提出了旨在防止开发过程中重复出现相同错误的机制。上述反馈环节遵循了之前制定的职责划分方案；这些流程并不要求客户端必须参与每一个生命周期阶段的执行工作。

- **2026-12-16 评审的智能体总结。** 维护者同意在评估这些变更时进行相应的检查，并通过独立评审整个差异文件来评估这些变更对验证效果的影响。维护者要求对每一份提交请求都进行评审。
- **2026-12-15 评审会议的智能体总结。** 维护者要求明确区分钩子、技能和评审在其中的角色。在[工作流程导出文件](sources/2026-12-14_01_tla-to-csharp-workflow.md)中，用户消息 `04177807-d15f-4750-838d-92e44720bd23` 提到了如何分配各种约束条件。最终助手在回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 的第 1–2、7–10 和 13 节中提出了此处采用的划分方案。
- **依据** [工具选择：第一轮](sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)主要涉及共享钩子与提交信息的相关内容，[第二轮](sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2)则聚焦于 Pkl 文件及文件属性的处理方式。
- **依据** [依赖版本管理](sources/2026-12-14_03_dependency-version-management.md)涉及如何指定稳定的版本范围以及如何锁定具体的版本号。
- **2026-12-15 脚本评审的智能体总结。** 维护者提出了使用 Python 3.15、uv、某种脚本编写规范，以及防止使用其他替代方案的要求。标准库的 CLI 以及此处所实施的检查机制，正是通过[Python 工具链](../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)来满足这些要求的。
- **参考** 在选择第一项检查时，请注意[编辑器设置](../../../../.editorconfig)以及[ADR 维护规则](../../02-architecture/zh-Hans/adr/README.md#revisiting-a-choice)。
