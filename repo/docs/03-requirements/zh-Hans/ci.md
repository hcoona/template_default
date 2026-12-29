# CI 验证证据

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../ci.md) · 简体中文机器译本，请以原文为准。

依据 · [共享检查工具与本地开发工具](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)，第一轮。下文所述的证据收集流程仅代表一种工程实践方案。

某位贡献者发现这些文件已经通过了各项检查。那么第一条提交信息也通过审核了吗？针对这次合并请求进行的测试是针对整个代码库运行的，还是仅仅针对该分支的末端代码进行的呢？在采信这些测试结果之前，评审者有必要回答这两个问题。

## 意图与约束

[工具选择，第一轮](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1)要求本地和 CI 使用相同的 hk 检查，包括 Conventional Commits 和 APA 标题大小写规则。[初步构想，第一轮](../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)第 1 至 2 项将 `eng` 纳入开发和验收流程。[可追溯性](../../01-governance/zh-Hans/traceability.md#following-a-change)要求提供可说明所覆盖输入的证据。

在[工作流导出结果](../../01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)中，用户消息 `04177807-d15f-4750-838d-92e44720bd23` 询问应在何处执行这些约束。最终助手的回复 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 中提到，第 9 节和第 12 节建议检查覆盖范围并使过时的结果失效。这些建议为[行为检查规则](../../06-acceptance/zh-Hans/verification/README.md#ci-evidence)的制定提供了参考。

智能体摘要记录于 2026 年 12 月 16 日。维护者规定，对于高风险修改，必须先进行 Windows 验证。其中一个例子就是[路径遍历](../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#path-boundaries)相关功能。

**该仓库的拟议基线**

在 Linux 系统上为每个候选版本运行完整的自动化测试套件。这种方法比逐个选择需要测试的用例更耗时，但能够避免依赖那些未经验证的、用于确定哪些文件变更会影响到哪些测试用例的映射关系。所提出的[职责分工](../../02-architecture/zh-Hans/ci.md)和[契约条款](../../04-contracts/zh-Hans/ci.md)能够满足以下需求。相关的[GitHub 实现代码](../../05-design/zh-Hans/ci.md)包含了专门的[宿主验收用例](../../06-acceptance/zh-Hans/ci.md#github-integration)。

## CI-001

无论收到哪些报告，都应独立地进行[必要的检查](../../06-acceptance/zh-Hans/ci.md#ci-001)；应使用候选版本自身所包含的检查机制。一次运行过程可能会为多项检查提供证据。

| 主题 | 所需的覆盖范围 |
| --- | --- |
| 从候选版本中检出目录所包含的文件 | 所有[共享的 hk 文件检查](../../01-governance/zh-Hans/repository-checks.md#before-a-commit)。 |
| 每次提交都会引入这些变更。 | 对其完整的消息应用相同的[消息钩子](../../01-governance/zh-Hans/repository-checks.md#commit-messages)，并保留相同的例外情况。 |
| [决策与需求追溯](engineering-platform.md#platform-003) | 所选用的 CLI 必须能够用于验证整个声明清单的有效性。仅进行文件检查是不够的。 |
| [完整验证计划](engineering-platform.md#platform-004) | 匹配完整的请求内容与发现结果，然后独立检查每一项原生扩展功能的具体表现。 |
| 仓库测试 | 包括被冻结的 APM 部署在内的[非 TLC 测试套件](../../01-governance/zh-Hans/overview.md#local-checks)、[目录清单验证](../../06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository)以及[已安装的 CLI](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#execution-probe)。 |
| 行为模型 | [TLC 测试套件](../../06-acceptance/zh-Hans/verification/README.md#run-from-the-repository-root)中包含了那些在故意设计的缺陷版本中才会出现的预期违规行为。 |
| 独立的 Python 测试用例 | 每个[责任主体内部的 pytest 项目](../../06-acceptance/zh-Hans/tests/README.md#isolated-python-projects)都需要进行单独的测试运行。共享环境产生的测试结果无法弥补缺失的测试案例。 |
| 原生 Node.js 检查（如适用） | 验证[pnpm 工作区](../../06-acceptance/zh-Hans/tests/README.md#nodejs-workspaces)、其成员检查内容以及所有选定的 Vitest 测试用例。即使没有工作区存在，未选中的测试文件也会留下未检测的部分。 |
| 原生 Ruby 检测（如适用） | 每个 Gem 都应使用[Frozen bundle, StandardRB 和 RSpec](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems)进行测试。同时要求实际参与示例代码的编写与测试过程。 |
| 原生 .NET 测试 | [被锁定的构建版本及选定的原生测试套件](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites)，其中包括[CLI 测试套件](../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)。针对每一个选定的目标，都需要分别进行相应的处理。 |

对于一个拉取请求，需要检查那些可以从提议的提交头节点访问到、但却没有出现在目标历史记录中的提交信息。为了进行测试，可以创建一个临时合并请求来生成相应的候选版本修订版本；这类临时生成的提交信息并不会产生任何约束力。需要注意的是，空范围与历史记录不完整的情况是不同的。

在使用某个测试套件的结果之前，必须确保为该测试套件配置了完整且非空的选择项。如果运行器配置中遗漏了某个测试根目录，那么该目录下的新 pytest 模块也不应因此而被忽略。需要检查两种情况下的结果以及进程是否正常完成，同时还要核对实际被使用的工具与记录中的输入信息是否一致。如果某个测试套件未包含其编译范围内的任何测试源文件，那么该测试套件就是不完整的；同样，如果某个测试模型套件中包含了未被使用的配置选项，那么这个测试模型套件也是不全面的。请务必使用规定的[使用方路径](../../02-architecture/zh-Hans/repository-layout.md#developing-a-component)进行测试，并在发现系统行为发生变化时及时进行相应的检查。仅仅因为某个子测试集通过了测试，并不能说明整个测试套件都是可靠的。在检查各个部分时，必须考虑到每一种可能的情况。重复的内容无法弥补遗漏的部分。

请在[独立评审](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)中检查这些标准所发生的变更。即使通过了评审，某些断言的条件仍然可能不够严格。

## CI-002

对于每个结果，需要明确指出对应的检查项、具体的候选修订版本、有效输入数据、执行尝试信息以及产物引用地址。对于涉及消息检查的情况，还需提供相应的源提交信息。对于 `eng` 而言，应记录其对应的[实际可执行文件及检出目录](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#building-on-demand)值。在同一作业中，所有共享仓库和模型工作进程都必须使用同一份选定的验证执行文件。如果两个进程针对不同的构建版本分别完成检查，那么它们就不符合这一要求。

[需要根据当前需求重新评估每个结果](../../06-acceptance/zh-Hans/ci.md#ci-002)。即使可以使用相同的工具，不同的候选版本也需要新的 CI 测试结果。在同一个修订版本中，如果对某个检查的输入进行了修改，那么该检查的证据就会失效。在适用的情况下，应说明配置信息、工具链、依赖关系以及模型假设。对于那些无法确定是否匹配的情况，就无法判断其覆盖范围。

重新执行某次[必需的检查](#ci-001)将会替换掉原本用于计算整个检查结果的那次执行尝试。即使是两次独立运行中的第一次执行尝试，也必须能够被区分开来；事后提交的报告也无法改变这一决定。那些检查对象和输入参数均未发生变化的其他检查，其结果依然有效。在最终结果被使用之前，如果请求内容发生了变化，就需要重新进行评估。

## CI-003

只有当所需的整个作用域都被明确确定，且所有必要的检查都得到了明确的通过结果时，才能宣布[成功](../../06-acceptance/zh-Hans/ci.md#ci-003)。即使同时出现了失败或遗漏的情况，也必须将它们分别加以区分。任何缺失、被跳过、被取消、结果不确定或相互矛盾的情况都会导致作用域中出现漏洞——这一规则同样适用于测试套件中的各个子测试。如果某个子测试失败，那么它所属的整个测试阶段也会被视为失败。即使某个子测试通过了，也不意味着整体测试结果就是合格的。如果父级测试未能完成，或者有某个子测试被跳过了，那么仍然会存在覆盖范围上的缺失。当覆盖范围不完整时，应该将那些检测结果为失败的测试项保留下来。即使当前次的执行尝试得到了通过结果，但如果对应的测试报告无法被追踪或分析，那么依然会存在覆盖范围上的漏洞。只有当某个反例在测试过程中确实观察到了所规定的违规行为时，它才能被视为有效的反例。

该裁决仅针对自动化基线执行尝试进行了规定。针对特定风险的检查、[代码评审](../../01-governance/zh-Hans/repository-checks.md#where-a-rule-belongs)以及合并请求的审批流程仍需另行制定。宿主端的配置管理与调度安排目前尚未确定。[运行报告](../../05-design/zh-Hans/ci.md#case-evidence)仅针对单次执行尝试生成。
