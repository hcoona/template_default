# 工程责任

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../engineering-platform.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [工程 CLI 评审](../../02-architecture/zh-Hans/adr/0014-engineering-authority.md#human-inputs)。

## PLATFORM-001

开发人员或智能体必须能够明确哪些需求是由谁提出的，哪些事实是通过何种工具获得的，哪些操作用于对这些需求进行判断，以及哪些检查结果仍需进一步评审。调用方的变更不应改变需求的归属关系，也不应使原本较为具体的观测结果被解读为更为宽泛的结论。

在过渡期间，禁止在仓库脚本运行器中添加新的顶层命令和别名。保留现有的入口点，直至其消费者和失败用例完成迁移。对读取器本身的任何修改都必须对验证评审可见，即使未对项目总表进行编辑。即使声明文件未变更，也需暴露检查所使用的标准锁的变更。这些提示不会筛选测试用例或替代评审。已声明的测试用例必须位于责任主体的测试套件中，或位于真实的包含作用域的测试套件内，而不能仅仅位于名为 `tests` 的目录中。

当无法导入测试套件驱动程序时，仍需保留[输入保护](original-inputs.md#input-001)、检查功能、声明内容展示、评审提示以及[检出目录启动](#platform-002)等选项。这些功能各自都需要独立的输入数据。即使窄范围的操作成功，也不能作为驱动程序故障的借口：包检查过程仍必须加载相应的命令实现文件。

请参考[边界用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-001)和[切换标准](../../02-architecture/zh-Hans/engineering-platform.md#cutover)。候选人可以提供证据，但无权批准自己的变更请求。

## PLATFORM-002

该仓库提供了一种方式，使调用方能够在无需先安装相应 CLI 或解析其项目总表的情况下，在一个可信且稳定的工作树中启动已检出（checked-out）的 CLI。此机制适用于 [ADR-0014](../../02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision) 和 [ENG-004](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-004) 中的调用方。启动机制的选择属于设计决策。

在常规编辑及关联工作树中，应使用已知匹配的构建产物。每次请求时均需读取当前文件；若未知匹配项，则应在锁定依赖关系下以私有方式构建。严禁发布不完整或失败的构建产物。遇到损坏的证据或启动失败时立即停止。不得尝试搜索路径上的其他可执行文件。保留调用方的目录、参数、输出流及正常退出码。CI 必须为每个作业独立选择一种新的验证工具，且不受开发者状态影响。

请参阅 [启动契约](../../04-contracts/zh-Hans/bootstrap.md) 和 [验收用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-002)。

## PLATFORM-003

针对 [DEV-001 和 DEV-002](development.md)，评审人员必须能够区分声明链接、[合格追溯](../../../../scopes/eng/docs/03-requirements/zh-Hans/trace.md#eng-008) 以及实际执行的检查。快速文件检查无需 CLI 构建，但既不能授权完整追溯，也不能将提议的决策视为当前约束。

在全量执行尝试的测试之前，需比对同一作业工具的追溯记录与独立登记的需求及已采纳的决策。若存在缺失的手动义务或评审链接、被替换的责任主体、重复项、过时载荷、不完整答案或流程失败，必须导致该执行尝试不通过。当资格验证失败时，保留独立结果和原始声明。不得通过预检、重建或安装来填补缺口。请参阅 [切换用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-003)。

## PLATFORM-004

开发人员或 CI 评审员必须能够区分潜在的[影响](../../../../scopes/eng/docs/03-requirements/zh-Hans/planning.md#eng-009)、完整的[所需工作](ci.md#ci-001)、实际的原生选择以及报告的结果。本条细化了 [ADR-0014](../../02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision)；CLI 拼写与交接属于工程决策。

在使用结果之前，必须将完整计划与具体请求及所选作业工具精确匹配；任何缺失或被拒绝的计划均无法通过验收。应保留独立的检查及其失败情况；当原生发现机制提供更详细的信息时，须在执行前记录所选内容，并涵盖每一个被选中的项目。即使在其他地方使用了相同的文件或名称，若遗漏了某个运行时、框架、辅助构建或隔离测试套件，仍视为存在缺口。重试无法修复先前的执行尝试，请参阅 [验收用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-004)。

## PLATFORM-005

对于每次 [pytest 执行](../../../../scopes/eng/docs/03-requirements/zh-Hans/pytest.md#eng-010)，作业必须保留完整的预选逻辑工作并核算每一个物理进程。本条将 [CI-001 至 CI-003](ci.md) 应用于 [ADR-0014](../../02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision) 下的首次原生执行传输。若工作进程报告了所有阶段但在会话完成前退出、存在包含相同用例的完整先前报告、或用一个成功的分区替换了另一个，则均视为存在缺口。

缺少可执行文件无法抑制独立的诊断信息，也无法开启通往成功的其他路径。无关的故障依然属于待发现项。保留所有先前要求的用例、自动及手动义务以及模型配置链接。将耗时成本与覆盖率测量分开进行。

如果共享运行被中断，仅凭交叉执行的百分比无法识别工作进程。应在不暴露所选阶段中用例名称的前提下，提供关于这些阶段的[有限提示](../../05-design/zh-Hans/pytest.md#worker-hints)。此诊断信息属于工程决策，而非额外的结果来源。即便提供完整的提示，也无法判定通过验收或弥补缺陷。参见 [验收](../../06-acceptance/zh-Hans/engineering-platform.md#platform-005)。

## PLATFORM-006

运行已提交 Node 检查的开发人员以及评估合并请求的审核人员，必须能够针对每次请求的运行时，解释每个预选成员命令的执行情况。请将 [CI-001 至 CI-003](ci.md) 和 [单作业工具](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-004) 应用于 [Node 交接](../../../../scopes/eng/docs/03-requirements/zh-Hans/node.md#eng-011)。执行边界是 ADR-0014 下的工程决策。

缺少命令、收到外部报告或主管不可用均无法通过。任何失败的步骤不得抹去其自身的证据、先前的失败或剩余的独立工作。安装、发现和构建不能替代测试或交付检查。参见 [验收用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-006)。

## PLATFORM-007

清理临时文件后，[尝试记录](../../04-contracts/zh-Hans/ci.md#observations) 必须按运行时、成员和步骤区分失败的 Node 检查。保留可用且有限的失败 Vitest 断言或文件的诊断信息及其确切身份。区分不可用、被扣留和简化的详情。不得上传原始报告、无关环境数据或任意日志流。缺失的详情无法取消失败或弥补缺陷。参见 [诊断用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-007)。

## PLATFORM-008

运行 .NET 的开发人员与负责评估合并请求的审核人员，均需针对各自选定的目标获取其专属证据。此要求适用于 [CI-001 至 CI-003](ci.md) 及 [作业工具规则](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-004)，并应用于 [.NET 执行交接](../../../../scopes/eng/docs/03-requirements/zh-Hans/dotnet.md#eng-012)。该交接属于 ADR-0014 框架下的一项工程决策。

保留锁定的恢复状态，包括所有内层构建（含辅助工具）、实际编译输入、原生发现、测试退出及可归因结果。严禁将设置退出误作测试退出，严禁从 TRX 推断选择，严禁将其他目标的观测结果归因于当前用例，即使所有用例 ID 匹配。交接缺失即导致失败。保留现有失败记录，继续独立工作，不得重放已发送的请求。覆盖 [本地与 CI 调用方](../../06-acceptance/zh-Hans/engineering-platform.md#platform-008)，无需为工作树测试强制要求干净提交。

## PLATFORM-009

CI 调用方仅能依据所选作业工具对当前已关闭的执行尝试的 [评估](../../../../scopes/eng/docs/03-requirements/zh-Hans/assessment.md#eng-013) 报告自动化通过。此实现遵循 [ADR-0014](../../02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision) 下的 [CI-001 至 CI-003](ci.md)。保持原始请求与选择同预测结果分离。核实确切证据、决策、流程退出及使用时期的活跃请求，包括已确认的入站提交及其历史完整性。同步发布该观测结果与裁决。

即使所有原生进程均成功退出，缺失、过时、损坏或未送达的证据也无法被接受。对于配送情况不确定的作业，切勿尝试重试或重新构建，应选择回退到初始安装状态，或使用第二次完整的作业评估来处理。应妥善保存任何独立的负面检测结果，并在可能的情况下公开那些无法获取的评估数据。[交接用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-009)不得用于批准作业，也不得用于扩展单个检查的作用域。

## PLATFORM-010

工程师为降低 [完整验证](ci.md#ci-001) 的成本，可以改变选定测试运行的**时间**，而非**是否**运行。在现有的 [worker 协议](#platform-005) 下，允许经评审的独立 TLC 检查族与常规测试重叠，或在获得单独批准后与有序模型 [加入后](../../../../scopes/eng/docs/03-requirements/zh-Hans/pytest.md#eng-017) 重叠。保持两个 CLI 消费者有序，最多两个活跃的工作进程会话，并确保每个隔离的项目保持完整。这是一种工程选择；较短的本地运行并非满足托管截止日期的证据。

必须同时满足明确的家族成员身份认定要求以及原生测试夹具的适用条件。仅凭参数化的名称、TLC 标记，或缺乏明显的 CLI 参数，均不足以作为重叠处理的依据。其他模型应保持在其所属的工作进程中。调整测试计划并不会复制或取消已有的测试用例；所有原始的用例、配置信息、失败记录及覆盖率数据，都应保留在其对应的工作进程下，并保持原有的[逻辑覆盖范围](#platform-009)。具体要求详见[验收标准](../../06-acceptance/zh-Hans/engineering-platform.md#platform-010)。

## PLATFORM-011

**智能体总结，2026-12-20。** 维护者要求继续执行智能体停止钩子及工程反馈阶段的工作。[工作流讨论](../../01-governance/zh-Hans/traceability.md#a-mixed-conversation)中涉及关于约束放置位置的问题（用户留言 `04177807-d15f-4750-838d-92e44720bd23`）。捕捉过早停止、允许诚实的不完整回答以及使旧证据失效的建议来自助手（`9a09e9e8-9c75-5ff8-b220-8851a753db17`，第 7 节和第 12 节）。触发条件与格式属于工程决策。

应给予智能体有限的机会去纠正未被支持的主张，包括在其已提交更改之后。仅结束一轮交互本身不构成主张。恢复执行时应保留原有的对比状态。不得因起始编辑未变、同一待办工作或强制续写而反复中断。需区分作用域未知与无变更的情况。不得依据消息文本来推断工作内容或意图。

无论是否使用钩子，均使用 [相同的本地观测结果](../../../../scopes/eng/docs/03-requirements/zh-Hans/completion.md#eng-015)。提供可操作的反馈，但不得启动检查、扩大权限、强制提交或重试已丢失的执行指令。保持 [独立评审](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks) 和 [输入确认](original-inputs.md#input-004) 显式明确。智能体可在清晰说明工作未完成的情况下停止。沉默或提醒均不能确立完成状态。保持现有的快速 Git 路径与预写路径独立于 CLI。参见 [主机用例](../../06-acceptance/zh-Hans/engineering-platform.md#platform-011)。

## PLATFORM-012

对于 [模型覆盖率](ci.md#ci-001)，记录的配置必须是 TLC 实际使用的配置。在可信且稳定的检出环境中，若测试为 TLC 提供新的观测结果，则不得将查找重定向至生成模块旁的过期副本。缺失或歧义的输入不得建立链接。即使测试预期成功，也必须保留归属于当前用例的真实反例。决定该结果是否预期的依据是该用例本身，而非链接的存在与否。

本条款将 [CI-002](ci.md#ci-002) 应用于原生测试边界。[重放约定与工作进程限制](../../05-design/zh-Hans/pytest.md#tlc-inputs) 是基于 [三项工作区检查](https://github.com/hcoona/three/blob/a13e978b7edc5e41c6ba9cd688ef5a8462c0fd7e/src/private/app/lite-agensh/docs/verification.md#workspace-trace-replay) 制定的工程决策。它们不会改变 [pytest 分区](#platform-010)，也不会在缺乏 [自身证据](../../06-acceptance/zh-Hans/engineering-platform.md#platform-012) 的情况下认定产品合格。

## PLATFORM-013

为缩短 [全面验证](ci.md#ci-001) 的等待时间，可在混合工作区中并行执行相互独立的检查，但不得缩减选择范围或延长工作流截止日期。此调度属于 [工作进程](#platform-005) 与 [评估](#platform-009) 契约下的工程决策，而非新的覆盖规则。

在拥有根 pnpm 工作区文件的全量尝试中，按顺序运行 .NET、Node 和 [Ruby](#platform-014) 阶段，同时等待共享 pytest 批处理任务完成；该批处理任务可能率先完成。若无该文件或交换无法启动，则先完成 Python 检查。无论何种路径，均仅尝试一次原生阶段，包括在无工作区时检查 Node 测试，以及即使计划失败也尝试发现 gems。严禁重新发送可能已交付的执行指令。遵守 [pytest 限制](#platform-010)，并单独运行每个隔离项目。

记录各阶段出现的故障与缺失，包括失败的测试用例及丢失的回复。在为某项自动化决策关联证据前，须先完成所有阶段的收集工作。在将节省归因于进度安排之前，须先对比 [实际覆盖率与成本](../../06-acceptance/zh-Hans/engineering-platform.md#platform-013)。

## PLATFORM-014

对于采用 Ruby gems 的检出目录，审核人员需获取每个 gem 对应的[未过滤测试套件与工具链](../../../../scopes/eng/docs/03-requirements/zh-Hans/ruby.md#eng-016)。此要求同样适用于新原生档案的[完整 CI 证据](ci.md#ci-001)及[项目注册](groups.md#group-005)。构造函数约定、StandardRB 及 RSpec 交接属于工程决策，而非更广泛的支持或发布承诺。

要求交付包为冻结状态，样式检查及预选示例均处于初始状态。通过的原生列表无法证明执行。须将各项目的实际消费者义务与文件覆盖率区分开来。即使其余示例均通过，仍须拒绝丢失的见证。不得要求 Ruby 检查声明，亦不得在未进行 Ruby 工作的情况下验证检出目录。参见[控制措施](../../06-acceptance/zh-Hans/engineering-platform.md#platform-014)。
