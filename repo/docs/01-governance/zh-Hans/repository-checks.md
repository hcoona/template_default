# 仓库检查

> [中文目录](index.md) · [原文](../repository-checks.md) · [术语表](glossary.md) · 简体中文机器译本，请以原文为准。

<a name="ecosystem-defaults"></a>

## 生态系统默认设置

在添加项目时，请参考[生态系统默认设置](../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)。

对于在 [mise.toml](../../../../mise.toml) 中声明的工具，若为稳定的 SemVer 版本，应使用主版本号；若为 0.x 版本，则应同时指定主版本号和次版本号。请将解析后的版本号及可用的校验和记录在 [mise.lock](../../../../mise.lock) 文件中。可使用 `mise lock --bump` 命令在声明的版本范围内刷新锁定信息。

要升级 .NET SDK，请修改 [global.json](../../../../global.json) 中的 `sdk.version`，然后运行 `mise lock`。需对这两个文件进行联合评审。

<a name="where-a-rule-belongs"></a>

## 规则应归入何处

请将规则保留在其 [所属文档](document-governance.md#maintaining-decisions-and-current-rules) 中。首先检查类型、依赖边界或目录布局是否能防止此类错误。每项可重复的检查只需实现一次，并应用于本地钩子及 CI。某些规则也可能需要人工判断。

| 问题 | 应该去哪里处理它 | 示例 |
| --- | --- | --- |
| 在此作用域内，智能体应知晓哪些内容？ | 在 `AGENTS.md` 中添加简短指引，仅针对本地差异添加嵌套指令。 | 指明保护原始输入的规则所在位置。 |
| 应如何执行特定任务？ | 为完成该任务而加载的技能。 | [通过追踪有争议主张的提出者来评审文档](../../../../scopes/review-docs/src/review-docs/SKILL.md)。 |
| 工具能否根据输入确定结果？ | 模式、分析器、命令或测试。 | [ADR 索引表检查](../../../scripts/adr_index.py)会将索引表与记录进行比对。 |
| 在什么情况下，反馈能对智能体产生帮助？ | 在操作点设置的智能体钩子。 | 阻止任何试图编辑[原始输入](../../03-requirements/zh-Hans/original-inputs.md#input-001)的可检测尝试。 |
| 每位贡献者应在本地检查哪些内容？ | 用于快速获取反馈的 Git 钩子。 | [hk](#before-a-commit)会在提交前执行索引表检查。 |
| 主机在合并前应强制执行哪些检测结果？ | 必需的 CI 检查项及受保护的合并规则。 | 候选修订版必须通过构建。 |
| 谁能够执行这项操作？ | 资源或执行环境的相关权限设置。 | 限制哪些用户可以修改受保护的规则。 |
| 一次检查可能会遗漏什么？ | 独立的 AI 审核员或人工审核员会将变更与意图及证据进行比对。 | 移除不变量可能导致原本通过检查的模型其保证条件被弱化。 |
| 谁负责审批对意图或风险的修改？ | 这位人类维护者。 | 判断这种较弱的保证是否可以接受。 |

请使用完整差异独立评审每一份拉取请求。当差异涉及源代码材料时，必须包含 [原始输入评审](../../03-requirements/zh-Hans/original-inputs.md#input-003)。同一位独立的 AI 审核员可覆盖两项工作。通过检查并不能提供已评审的证据；配置主机以强制要求批准属于独立的执行策略。

[Git 钩子](#before-a-commit)在提交时运行。[写保护](#agent-write-checks)在支持的工具调用之前运行。[生命周期事件](../../04-contracts/zh-Hans/agent-feedback.md)在会话开始和结束时分别提供尽力而为的反馈。

<a name="feedback-during-development"></a>

## 开发过程中的反馈意见

对于每一处变更，均应遵循[相同的步骤](../../02-architecture/zh-Hans/repository-layout.md#developing-a-component)。在交接开始时及完成后，针对已注册的作用域和仓库资产，需使用 `eng context` 进行检查。查阅根目录及上级指令，并阅读责任主体的文档索引表；消费者无需自动加载嵌套指令。若责任主体或影响范围不明确，应予以澄清或扩大检查范围。利用[影响分析与计划](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)评估潜在消费者并完成全面排查。切勿擅自缩小测试套件的范围。

- **在编辑过程中：** 对原始输入的修改，应使用现有的写钩子立即保护；普通编辑可利用编译器和测试诊断信息。切勿将主机事件或模型的判断作为基本正确性的前提，也无需每次写入都运行包矩阵测试。
- **在提交之前：** 相同的快速文件检查将在本地和 CI 中执行。如需快速反馈，可运行 `mise exec -- uv run --locked -m repo.scripts check-acceptance`。
- **在宣布完成之前：** 需在最终输入上重新运行受影响的消费者和负面用例。对照约定基准检查[智能体状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)。提交修订版、检查结果、观测结果及未完成的工作（含人工评审）。局部子集不足以证明合并候选的有效性。切勿重复已提交的作业或仅为了消除提醒而修改用户文件。
- **在评审阶段：** 应对完整差异及当前执行尝试进行 [review-verification](../../../../scopes/review-verification/src/review-verification/SKILL.md) 操作，尤其是当作者同时修改了相关检查规则时；独立评审应依据先前的标准或其他可靠的需求来进行，而不仅仅使用所提出的评估准则；无论是钩子还是通过的工作流，均不授予合并权限。

<a name="agent-write-checks"></a>

## 智能体编写检查规则

请按照 [智能体设置指南](../../02-architecture/zh-Hans/apm-packages.md#agent-setup) 安装 [钩子](../../../../scopes/protect-inputs/src/protect-inputs/.apm/hooks/originals.json)。[Python 检查](../../../scripts/protect_inputs.py) 尽最大努力执行 [INPUT-001](../../03-requirements/zh-Hans/original-inputs.md#input-001)，检测直接文件编辑、创建及补丁操作中的命名与解析路径。若存在受保护目标，则整个补丁将被阻止。建议将措辞说明记录在衍生文档中。对于 [纯移动](../../03-requirements/zh-Hans/original-inputs.md#input-005) 操作，请使用 `git mv -- old-path new-path`，并确保目标位置未被占用。

对于 Shell 调用，钩子将命令作为数据传递给 [shfmt](https://github.com/mvdan/sh/blob/v3.15.0/README.md#shfmt) 并读取其 Bash 语法树。它会检查字面重定向目标及常见写入操作数（如 `tee`、`sed -i` 和 `rm` 中的操作数）。例如，`tee <<< '|' file` 会将 `file` 作为写入目标，而引号内的管道符作为输入。若解析失败，请使用具有显式路径的直接工具。若缺失解析器，请运行 `mise install --locked`。

钩子无法可靠预测变量展开、控制流、任意程序、PowerShell、硬链接或工具内部的临时写入。[只读规则](document-governance.md#original-input) 同样适用于动态路径及无钩子运行的场景。评审人员负责评估提交的变更，而无需调查是哪个工具生成了文件。

<a name="reviewing-changes-to-checks"></a>

## 审查对检查项所做的修改

[ADR-0012](../../02-architecture/zh-Hans/adr/0012-review-verification-changes-independently.md) 明确了这一边界：即使作者同时修改了检查标准与检查器，也必须如此。修改规则时，其实现与测试必须同步变更。应从候选修订版运行检查；即便检查结果未显示任何问题，也需评审检查本身的变更。

针对每个受影响的保证项，分析本次变更后哪些原本会失败的案例现在能通过。请使用具体示例验证该分析。

| 差异对比中的变化 | 需要检查的内容 |
| --- | --- |
| 需求或验收标准 | 追溯对源文本及维护者决策中措辞与例外情况的变更。 |
| 行为改变 | 检查请求中的[数据链](traceability.md#what-is-required)，而不仅限于作者记录的 ID。若存在缺失的交错或错误的操作，请求是否仍能通过？ |
| 模型、测试或检验工具 | 查找遗漏的路径、削弱的断言、受限的输入、移除的不变量以及跳过的用例。 |
| 钩子、CI 或评审说明 | 检查这些钩子能够检测哪些操作，哪些操作仍然会被执行，以及哪些变化可能会被审核人员忽略。 |

即使仅评估标准变更，也需执行此评审。报告任何覆盖度损失及其影响，并提供接受变更的证据。维护者决定是否接受覆盖度缩减。若差异内容缺失或争议未决，则保留评审状态。

<a name="repository-scripts"></a>

## 仓库脚本

在根目录运行 `mise exec -- uv run --locked -m repo.scripts --help`。从 `repo/` 目录运行 `mise exec -- uv run --locked -m scripts --help` 会调用相同的包，不存在第二个运行器或检出目录级的导入路径。保留现有的 [argparse 入口点](../../../scripts/__main__.py) 及其类型化模块以支持 [保留的操作](../../06-acceptance/zh-Hans/verification/engineering-boundaries.md#callers-to-inspect)；[eng 任务](../../04-contracts/zh-Hans/bootstrap.md) 使用相同的入口点，但前缀 `--` 用于透传不透明参数，而非作为 Python 子命令。`script-policy` 步骤检查顶层命令名称（包括别名）。切勿构建并行的工程 CLI，首先应用 [职责边界](../../02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)。对子进程使用参数列表，并在失败时返回非零状态码及有用的诊断信息。将测试场景和测试夹具置于 pytest 中。

保持统一的脚本执行环境。[mise](../../../../mise.toml) 选用 Python 3.15 和 uv。根目录的 [pyproject.toml](../../../../pyproject.toml) 与 [uv.lock](../../../../uv.lock) 定义了共享开发环境，该环境不用于生成可分发产品。依赖变更后，需运行 `mise exec -- uv lock`。命令模块应保留在 `repo/scripts/` 标准库中，以便 hk 使用 `--no-dev` 执行。格式化、类型检查及测试由 dev 组件组负责。

切勿引入其他脚本语言、入口点、CLI 框架或单脚本依赖项。使用 hk 和 mise 调用命令，避免将程序逻辑嵌入内联 Shell 片段。Pkl 负责配置、模式及生成。原生应用代码、测试项目及可执行规范保留其生态系统工具。

<a name="before-a-commit"></a>

## 在提交之前

[hk.pkl](../../../../hk.pkl) 在 `pre-commit` 和 `hk check --all` 之间执行相同的检查。这些检查会报告文本文件中存在的冲突标记、尾随的空格，以及缺失或多余的结尾换行符。开发者会根据这些检查结果进行相应的修改，包括对[原始输入](document-governance.md#original-input)的调整。

请确保 `patches/*.patch` 文件中的差异对比结果保持一致。针对这些文件，[Git 属性设置](../../../../.gitattributes)仅禁用了“空格换制表符”这一诊断信息检查项，因为文件开头的空格用于标识代码上下文，而制表符本身属于原始代码格式。此外，[回归检查](../../../tests/test_component_layout.py)也会确保文件末尾的空白字符以及普通代码内容仍会接受检查。

提交前钩子使用 Git 暂存功能。即使未进行修复，它也能 [临时替换未暂存的文件](../../06-acceptance/zh-Hans/verification/README.md#temporary-writes)，从而影响原始文件。因此，智能体必须使用 [所选内容的独立副本](../../02-architecture/zh-Hans/input-protection.md#submission)。

[脚本检查](../../../scripts/policy.py) 拒绝 `repo/scripts/` 目录下的 Shell 脚本、自动化目录中常见的其他脚本格式、额外的 Python 入口点以及第三方导入。共享的 `repo/build/` 设置并非第二个脚本区域。在共享的 pytest `testpaths` 下，该检查还会拒绝以 `#!` 开头的无扩展名普通文件。移除后缀并不会将测试启动器转变为测试夹具。请手动审查内联命令、原生交付输入以及新模块的用途。

以[APM 插件技能](../../02-architecture/zh-Hans/apm-packages.md#packaged-skill-commands)的形式发送给消费者的 Python 文件即为产品代码。该钩子仅能识别源代码的格式结构，因此必须通过冻结安装测试来确认文件能否正常交付。仓库校验及构建命令仍应放在共享入口脚本或 pytest 中执行，而非插件内部。

对 Python 文件、存根文件、Ruff 配置、Python 声明文件或根 uv 锁定的修改会触发 Ruff 的 lint 和 format 检查以及 Pyrefly。钩子触发器不决定这些工具分析哪些文件。有关涵盖的路径，请参阅 [pyproject.toml](../../../../pyproject.toml)。请运行 [command tests](../../../tests/test_scripts.py)，命令为 `mise exec -- uv run --locked pytest repo/tests/test_scripts.py`。

[索引检查](../../../scripts/adr_index.py) 会比较 [仓库索引](../../02-architecture/zh-Hans/adr/README.md#index) 与每个已注册责任主体的本地 ADR 索引（若存在），核对每条记录的数量、文件名、标题及状态。该检查会跳过模板。对于 [已采纳的决策](../../03-requirements/zh-Hans/development.md#dev-002)，需确认其当前规则及验收链接，并验证 `Test:` 主张是否指向自动化路径。但这并不能证明测试已充分或评审已完成。

`acceptance` 步骤使用相同类型的项目总表导出文件来检查[文档布局及交付链接](../../02-architecture/zh-Hans/documentation-layout.md#acceptance-index)。该步骤会检查责任主体本地 ID 的覆盖率，以及从需求基础出发，通过模型或谓词建立的链接是否指向了具体的实现方案及检查项。这些仅基于文件的检查不会运行测试，也不会验证所链接的检查项是否充分。若要确认链接的有效性，需使用[`eng verify trace`](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)来结合实际归属关系与决策状态进行校验。私有声明适配层仅获取 CLI 的快照，无法为钩子或 CI 所需的项目枚举列表提供输入数据。

`catalog-schema` 步骤渲染 [类型化导出](../../../verification/catalog/Export.pkl)。它将 [repoCatalog.pkl](../../../repoCatalog.pkl) 导入为 [Catalog](../../../verification/catalog/Catalog.pkl)，以防止自定义输出隐藏声明。保持总表输入位于检出目录本地的 Pkl 模块中。[评估设置](../../06-acceptance/zh-Hans/verification/catalog/README.md#typed-export) 排除外部资源及 Pkl 项目配置。

模式检查相对路径和契约值，会拒绝责任主体内部存在重复的路径，同时确保主项目不会被放置在 `tests/` 目录下，而属于组件组的项目则必须被限制在该组对应的 `tests/` 目录内。

组件的 `additionalProjects` 可包含位于 `tests/` 内外部的文件。模式无法根据目的区分哪些文件运行测试，或标记位置错误的测试套件。请对照测试套件及其责任主体，评审[测试放置](component-classification.md#tests)。

<a name="catalog-verification"></a>

## 项目总表验证

预提交钩子会在不构建或安装 `eng` 的情况下，将暂存区的项目总表与模式进行验证。运行 [`eng verify catalog`](../../02-architecture/zh-Hans/repository-layout.md#checking-the-catalog) 可检查归属关系并发现工作树中未注册的项目。运行 [`eng verify layout`](../../../../scopes/eng/docs/04-contracts/zh-Hans/layout.md) 可包含所有子槽位和 Git 路径。CI 通过 [检出测试](../../../tests/test_layout.py) 执行后者。[仓库测试](../../06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository) 则使用检出目录中的构建产物运行此命令。

在进行合并检查时，应使用[候选修订版](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#building-on-demand)的新鲜检出目录。即使 Git 显示目录状态正常，且提交中缺少某个文件，被忽略的本地文件仍可能满足注册要求。

<a name="commit-messages"></a>

## 提交信息

请编写 [常规提交规范](https://www.conventionalcommits.org/en/v1.0.0/) 格式的提交信息。在英文描述的前缀之后，需应用 [APA 标题大小写规则](https://apastyle.apa.org/style-grammar-guidelines/capitalization/title-case)。例如，`docs(adr): Link Decisions From the Index` 中 `From` 应大写，而 `the` 保持小写。请保留标识符和工具名称的拼写。

`commit-msg` 遵循 hk 默认的提交类型，并对 Git 生成的主题及自动合并操作适用例外规则。[标题检查](../../../scripts/commit_title.py) 会检测首个单词、常见的简短功能词以及四个或更多字母的单词。请将纯代码和未识别的工具名称放入反引号中。评审人员需判定词性、专有名词及复合词。针对每条正在评审的提交信息，请单独运行此钩子。完整文件检查无需检查提交信息。

<a name="sources"></a>

## 资料来源

- **智能体对 2026-12-17 评审会议的总结。** 维护者提出了旨在防止开发过程中重复出现相同错误的机制。上述反馈环节遵循了之前制定的职责划分方案；这些流程并不要求客户端必须参与每一个生命周期阶段的执行工作。

- **智能体对 2026-12-16 评审情况的总结。** 维护者同意针对这些变更进行检查，并通过独立评审整个差异文件来评估这些变更对验证效果的影响。维护者要求对每一份提交请求都进行评审。
- **智能体对 2026-12-15 评审会议的总结。** 维护者要求明确区分钩子、技能与评审在各环节中的角色。在[工作流导出结果](sources/2026-12-14_01_tla-to-csharp-workflow.md)中，用户留言 `04177807-d15f-4750-838d-92e44720bd23` 提出了关于如何分配约束条件的疑问。最终助理在回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 中，通过第 1–2、7–10 及 13 节的内容，提出了此处采用的划分方案。
- **依据** [工具选择，第一轮](sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) 针对共享钩子和提交信息，[第二轮](sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) 针对 Pkl 及文件属性。
- **依据** [依赖版本管理](sources/2026-12-14_03_dependency-version-management.md) 涉及声明稳定的版本范围并锁定确切版本号。
- **智能体对 2026-12-15 脚本评审的总结。** 维护者要求使用 Python 3.15、uv、统一的脚本规范以及防范替代方案。标准库 CLI 与本处的检查项通过 [Python 工具链](../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision) 落实了这一方向。
- **参考** 在选择初始检查项时，需参考 [编辑器设置](../../../../.editorconfig) 及 [ADR 维护规则](../../02-architecture/zh-Hans/adr/README.md#revisiting-a-choice)。
