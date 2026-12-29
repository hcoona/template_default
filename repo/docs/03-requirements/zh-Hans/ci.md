# CI 验证证据

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../ci.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [共享检查与本地工具](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)，第一阶段。以下证据协议属于工程层面的解读。

贡献者发现文件通过了检查。首次提交信息是否也通过了检查？测试是针对拟合并操作执行的，还是仅针对分支尖端执行的？审核人员在采信结果前需回答这两个问题。

## 目标与约束

[工具选择，第一轮](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)要求本地与 CI 环境执行相同的检查，包括常规提交和 APA 标题大小写。[初始构想，第一轮](../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)第 1–2 项包含在开发与验收过程中使用 `eng`。[可追溯性](../../01-governance/zh-Hans/traceability.md#following-a-change)要求为所覆盖的输入提供证据。

在 [工作流导出](../../01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md) 中，用户消息 `04177807-d15f-4750-838d-92e44720bd23` 询问何处执行约束。最终助手回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 的第 9 和 12 节提议检查覆盖情况并使过时结果失效。这些想法指导了 [行为检查](../../06-acceptance/zh-Hans/verification/README.md#ci-evidence)。

智能体摘要记录于 2026-12-16。维护者保留 Windows 验证用于高风险变更，例如 [路径遍历](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#path-boundaries)。

**该仓库的拟议基线**

针对每个候选方案在 Linux 上运行完整自动化测试套件，此举成本高于按变更选择测试，且避免了依赖未经证实的从变更文件到受影响测试的映射；拟议的 [职责](../../02-architecture/zh-Hans/ci.md) 与 [契约](../../04-contracts/zh-Hans/ci.md) 支持以下需求，而 [GitHub 实现](../../05-design/zh-Hans/ci.md) 包含独立的 [主机验收用例](../../06-acceptance/zh-Hans/ci.md#github-integration)。

## CI-001

无论收到哪些报告，都应独立地进行[必要的检查](../../06-acceptance/zh-Hans/ci.md#ci-001)；应使用候选人自己进行的那些检查。一次检查过程可能会产生用于证明多项检查结果的证据。

| 主题 | 必须覆盖的范围 |
| --- | --- |
| 候选软件在新检出目录中的文件 | 所有[共享的 hk 文件检查](../../01-governance/zh-Hans/repository-checks.md#before-a-commit)均已完成。 |
| 此次变更所涉及的每一次提交 | 对其完整消息运行相同的[消息钩子](../../01-governance/zh-Hans/repository-checks.md#commit-messages)，并适用相同的豁免规则。 |
| [决策与需求追溯](engineering-platform.md#platform-003) | 所选定的 CLI 必须能够覆盖完整的项目枚举列表声明，仅进行文件级检查是不够的。 |
| [完整验证方案](engineering-platform.md#platform-004) | 匹配完整的请求与发现输入，然后独立检查每个原生扩展项，而不依赖结果。 |
| 仓库测试 | [非 TLC 测试套件](../../01-governance/zh-Hans/overview.md#local-checks)，包括冻结的 APM 部署、[项目总表验证](../../06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository)以及[已安装 CLI](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#execution-probe)。 |
| 行为模型 | [TLC 测试套件](../../06-acceptance/zh-Hans/verification/README.md#run-from-the-repository-root)，包括故意设计的缺陷变体中预期出现的违规情况。 |
| 隔离的 Python 测试 | 每个[责任主体本地的 pytest 项目](../../06-acceptance/zh-Hans/tests/README.md#isolated-python-projects)都需要独立的锁定运行。共享环境产生的结果无法填补缺失的用例。 |
| 原生 Node.js 检查（如适用） | 验证[pnpm 工作区](../../06-acceptance/zh-Hans/tests/README.md#nodejs-workspaces)及其成员检查，以及所有选定的 Vitest 用例。即使工作区不存在，未选中的测试文件也会留下缺口。 |
| 原生 Ruby 检查（如适用） | 每个 gem 对应的[冻结交付包、StandardRB 及 RSpec](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems)，要求实际运行示例测试。 |
| 原生 .NET 测试 | [锁定的构建及选定的原生测试套件](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites)，包括[CLI 测试套件](../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)。需针对每一选定的测试目标分别处理。 |

对于 PR，检查从提议的 HEAD 可达但不在目标历史记录中的提交消息；为测试创建的临时合并提供了候选修订版，其生成的消息不产生任何义务；需区分空范围与不完整的历史记录。

在使用任何测试套件的结果之前，必须确保为所有必需的测试套件都完成了完整的、非空的选择过程。如果运行器配置中遗漏了测试根目录，那么该目录下的新 pytest 模块也不应因此被忽略。需要检查每个用例的结果以及整个流程是否顺利完成。同时，还要核对实际被使用的工具与记录中的输入数据是否一致。一个通过编译的测试套件并不代表其编译范围之外的代码也能正常运行；一个显示为绿色的模型测试套件也不意味着其中所有配置选项都会被实际使用到。对于那些被支持的[消费者路径](../../02-architecture/zh-Hans/repository-layout.md#developing-a-component)，在它们的行为发生变化时，必须进行专门的检查。部分测试结果的合格并不能代表整个测试套件的可靠性。在分阶段进行检查时，必须确保每个预期的用例都得到了验证；重复的测试结果无法弥补遗漏的部分。

在[独立评审](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)中检查标准变更情况。即使通过了评审，某些断言仍可能存在不足之处。

## CI-002

对于每项结果，需明确对应的检查项、确切候选修订版、生效输入、执行尝试与运行记录或工件引用；针对消息检查，须包含源提交记录；对于 `eng`，须记录 [实际可执行文件与检出目录](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#building-on-demand)；在同一作业内，共享仓库与模型工作进程必须使用同一选定的验证可执行文件；若两个进程针对不同构建完成检查，则未满足此项义务。

[根据当前需求重新评估每个结果](../../06-acceptance/zh-Hans/ci.md#ci-002)。即使可以使用相同的工具，不同的候选方案也需要新的 CI 证据。在同一修订版中，对某项检查输入的修改会使得该检查的证据失效。在适用的情况下，需说明配置信息、工具链、依赖关系以及模型假设。对于未知的匹配情况，无法确定其覆盖率。

重新执行某项 [必备检查](#ci-001) 将取代计入该检查的“执行尝试”。即便是两次独立运行的“首次执行尝试”，也必须能够区分。事后报告无法逆转该选择。对于检查主体和输入未发生变化的其他检查，其结果予以保留。若请求在判定使用前发生变更，则需重新评估。

## CI-003

仅在已知所需作用域且所有必备检查均得出明确的当前通过结论时，方可报告 [成功](../../06-acceptance/zh-Hans/ci.md#ci-003)；即使同时存在失败与遗漏，也须分别识别。缺失、跳过、取消、结论不确定或相互冲突的结果均构成遗漏，此规则同样适用于测试套件内部：子测试失败则其包含的测试阶段判定为失败，另一子测试通过并不与此失败相矛盾；父测试未完成或子测试被跳过仍构成遗漏。在覆盖率不完整时，应保留已验证的失败结果。当前执行尝试的不可追溯报告即便伴随通过结果，亦构成遗漏。预期的反例仅在测试观察到规定的违规现象时方可计为通过。

本裁决涵盖自动化基线。针对特定风险的检查、[PR 评审](../../01-governance/zh-Hans/repository-checks.md#where-a-rule-belongs) 及合并权限须单独保留；主机执行与调度机制仍待明确；[运行报告](../../05-design/zh-Hans/ci.md#case-evidence) 的范围限定于一次执行尝试。
