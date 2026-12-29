# 仓库验证

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../verification/README.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

该目录将需求映射至模型配置、反例及可复现的检查项。有关 pytest 测试套件与共享测试夹具的信息，请参阅 [仓库测试](../tests/README.md)。

<a name="run-from-the-repository-root"></a>

## 从仓库根目录运行

```sh
mise install --locked python uv java github:tlaplus/tlaplus
mise exec -- uv run --locked pytest -m tlc
```

[共享 TLC 测试](../../../../tests/test_ownership.py)与[责任主体本地判定器](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#guidance-oracle)记录了各配置下的预期状态数或违规情况。常规运行必须遍历整个状态空间；存在缺陷的变体必须违反指定的不变量、动作性质或时序性质。[命令协议](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#command-protocol)同时验证结果与最终完成状态。

非 TLC 测试套件中的 `test_model_inventory` 检查两个验证目录：每个 `.cfg` 文件对应一条项目枚举列表条目，每个 `Check*.tla` 文件对应一个正常配置；[完整命令](../../../05-design/zh-Hans/ci.md#case-evidence) 还会校验运行测试时实际使用的配置。若同时删除某配置及其测试，仍可能导致覆盖率下降。请查阅 [完整变更记录](../../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)。

pytest 运行器为每个 JVM 分配独立的临时目录。在 [TLA+ Tools 1.7.4](https://github.com/tlaplus/tlaplus/blob/v1.7.4/tlatools/org.lamport.tlatools/src/util/SimpleFilenameToStream.java#L223-L224)中，即使配置了独立的状态目录，标准模块（如 `Sequences.tla`）仍可能被其他进程 [删除](https://github.com/tlaplus/tlaplus/issues/378)。进行并行手动运行时，需为每个 JVM 将 `-Djava.io.tmpdir` 设置为不同的现有目录。

<a name="ci-evidence"></a>

## CI 证据

运行 `mise exec -- uv run --locked pytest -m tlc -k CheckCIEvidence`。[CIEvidence](../../../../specs/CIEvidence.tla) 将一组观测结果与一次请求进行对比，交付次数或到达顺序对该组结果无影响；重试会改变某次检查中请求所识别的执行尝试，若旧版通过结果仍可见，则可能导致出现间隙。

| 需求 | 性质 | 故意设置的错误 |
| --- | --- | --- |
| [CI-001](../../../03-requirements/zh-Hans/ci.md#ci-001) | `FullScope` 要求执行四项测试套件或文件检查，并对每条传入消息分别进行检查。`CurrentEvidence` 用于区分部分检查结果。 | [OmitMessages](../../../../verification/OmitMessages.cfg) 仅执行固定检查项。[TrustSubset](../../../../verification/TrustSubset.cfg) 将部分测试套件视为完整。 |
| [CI-002](../../../03-requirements/zh-Hans/ci.md#ci-002) | `CurrentEvidence` 会将某次检查的实际结果与该情况下预期的观测结果进行对比。 | [UseHead](../../../../verification/UseHead.cfg) 接受不同的修订版。[IgnoreCheck](../../../../verification/IgnoreCheck.cfg) 替换为另一种检查。[IgnoreInputs](../../../../verification/IgnoreInputs.cfg) 和 [ReuseAttempt](../../../../verification/ReuseAttempt.cfg) 计入过期报告。[UseUnknown](../../../../verification/UseUnknown.cfg) 匹配两个未知输入。[TrustSummary](../../../../verification/TrustSummary.cfg) 接受无参考依据的结果。 |
| [CI-003](../../../03-requirements/zh-Hans/ci.md#ci-003) | `Verdict` 检查包括是否成功、作用域的完整性，以及存在的具体失败案例与缺失项。 | [AcceptPartial](../../../../verification/AcceptPartial.cfg) 信任不完整的历史记录。[SkipIsPass](../../../../verification/SkipIsPass.cfg) 清除被跳过的检查。[HideConflict](../../../../verification/HideConflict.cfg) 在执行尝试同时报告通过和失败时隐藏间隙。 |

[CheckCIEvidence](../../../../verification/CheckCIEvidence.tla) 将报告用例与第二次检查的结果结合起来，适用于完整、部分、为空或无法获取的历史数据记录。对于已知为空的范围，无需进行任何检查操作；即使报告了相同的检查结果，无法获取的历史数据仍然会存在信息缺失的情况。

该模型将历史数据、测试套件的完整性、输入身份以及当前的执行尝试作为已知条件。[相关协议](#ci-protocol) 规定了如何从各项观测结果中推导出测试套件的完整性。

<a name="ci-protocol"></a>

## CI 协议

运行 `mise exec -- uv run --locked pytest -m tlc -k CheckCIProtocol`。[CIProtocol](../../../../specs/CIProtocol.tla) 收集每次执行尝试结束时的观测结果。[CheckCIProtocol](../../../../verification/CheckCIProtocol.tla) 包含一个由两个用例和一个或两个进程退出结果构成的模型测试套件；其他检查项各自拥有一份记录，涵盖其工作过程及退出情况。预期的失败与缺口由场景规定，且独立于收集过程及 [覆盖范围对比分析](../../../04-contracts/zh-Hans/ci.md#coverage)。

| 性质 | 观测结果 | 故意设置的错误 |
| --- | --- | --- |
| `WaitForReports` | 评估需等待所有在关闭前到达的观测结果。 | 在接收这些内容之前，[CIIgnorePending](../../../../verification/CIIgnorePending.cfg) 可以先对其进行评估。 |
| `ExactResult` | 该判定与[`Assess`](../../../../specs/CIEvidence.tla)中针对当前请求的预期事实一致。 | [CICountResults](../../../../verification/CICountResults.cfg) 允许用例重复来填补缺失的用例。[CIIgnoreExit](../../../../verification/CIIgnoreExit.cfg) 可接受未完成的执行尝试。[CIAcceptAnyExit](../../../../verification/CIAcceptAnyExit.cfg) 会将两种退出结果中的任意一种计入统计。[CIIgnoreUnexpected](../../../../verification/CIIgnoreUnexpected.cfg) 会忽略因额外用例而产生的差异。[CIAllowEmpty](../../../../verification/CIAllowEmpty.cfg) 可接受单独的退出结果。[CISameNumber](../../../../verification/CISameNumber.cfg) 会合并两次运行中的首次执行尝试结果。 |
| `Refines` | 调用方在 [使用](../../../02-architecture/zh-Hans/ci.md#from-observations-to-a-verdict) 中观察到请求变更及一次评估。收集与准备属于内部流程。 | [CIUseStale](../../../../verification/CIUseStale.cfg) 在请求变更后使用已准备的裁决结果。 |
| `Completion` | 在弱公平性下，调用方最终可获得裁决结果，即便证据不完整。 | [CIStall](../../../../verification/CIStall.cfg) 在准备后停止。 |

在 [普通配置](../../../../verification/CheckCIProtocol.cfg) 中，报告到达顺序任意。请求可变更一次，即便在准备之后。模型假设交付有限、收集有终点且使用（use）时存在当前请求。无法为主机确立这些条件，无法识别缺失的 Git 历史或证明测试已运行。集成 CI 时请演练 [验收用例](../ci.md)。

<a name="verification-planning"></a>

## 验证计划

[PlanHandoff](../../../../specs/PlanHandoff.tla) 在分派前锁定预期，独立于报告。[PlanOracle](../../../../verification/PlanOracle.tla) 在七类缺失单元中变异，涵盖有无缺失目标及主题字段失效等情况。[Replay](../../../../tests/test_selection.py) 来自 1,436 个可达状态的 14 条最终观测结果。对比 `ExactCoverage`、`NoEarlyWork` 及弱公平性下的完成度。[提前启动](../../../../verification/StartBeforeSeal.cfg)、[仅统计已分派工作](../../../../verification/CountDispatch.cfg)、[忽略额外退出](../../../../verification/IgnoreExtraExit.cfg) 及 [接受陈旧选择](../../../../verification/UseStalePlan.cfg) 必须失败。输入为小抽象集。模型假设发现可靠；需单独检查 [原生选择](../../../05-design/zh-Hans/planning.md)。[影响模型](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#impact-and-planning) 检查无解释能缩小该工作范围。

## Trace evidence

[TraceEvidence](../../../../specs/TraceEvidence.tla) 模型在 [作业选择](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#one-job-build) 之后对完整尝试的准入进行建模。[oracle](../../../../verification/TraceEvidenceOracle.tla) 变化十四组声明、责任主体和套件观测结果以及六组退出/状态对。对报告消费者重放 [Replay](../../../../tests/test_trace_evidence.py) 全部 84 个决策。仅完整成功追溯的两个排列符合条件。省略 [review](../../../../verification/OnlyTests.cfg)、计数前进行 [deduplicating](../../../../verification/SameSet.cfg)、[忽略退出](../../../../verification/TrustDocument.cfg)、[信任替代责任主体](../../../../verification/AnyKnownOwner.cfg) 或 [忽略测试套件](../../../../verification/TrustWitnessOwner.cfg) 将违反 `ExactEvidence`。对于自动化声明，`Witness` 比较提供的直接套件、合格集合和文件前缀。它不发现目录。该模型假设期望集合已知。它不从候选人的输出推断义务，也不确立任何测试已运行。在实际检出目录上练习 [PLATFORM-003](../engineering-platform.md#platform-003)。

## Checkout bootstrap

运行 `mise exec -- uv run --locked pytest repo/tests/test_bootstrap.py`。[PLATFORM-002](../../../03-requirements/zh-Hans/engineering-platform.md#platform-002) 使用来自读取者作用域的 [CheckoutExecution](../../../../../scopes/eng/specs/CheckoutExecution.tla)。[BootstrapOracle](../../../../verification/BootstrapOracle.tla) 检查初始空集合及四组已保存构建的 32 种转换。`ExactLaunch` 区分 [不必要的构建](../../../../verification/AlwaysCompile.cfg)、[受损的命中项](../../../../verification/TrustCacheEntry.cfg)、[过早发布](../../../../verification/PublishFailedBuild.cfg) 和 [搜索路径回退](../../../../verification/TryPath.cfg)。

[测试](../../../../tests/test_bootstrap.py)通过选择器重放新的 TLC 数据记录，并控制 SDK 的退出方式和文件操作流程。另外，通过真实的 mise 任务、关联的检出目录以及安装好的 CLI 来验证构建输入参数及进程边界处理情况。观察子进程的启动情况，将输出结果与作业直接通过 CLI 执行得到的结果进行对比；在仅修改了读取规则的情况下，应得到不同的测试结果。无论是这种有限次的重放测试，还是原生示例，都无法实现[任意输入数据的检测功能](../../../05-design/zh-Hans/bootstrap.md#reuse-profile)。

## 物理作用域布局

[LAYOUT-001](../layout.md#layout-001)将[100 个输入项](../../../../verification/LayoutOracle.tla)与实际的 CLI 进行对比。该模型将主机条目和仓库文件视为明确的观测结果。在以下情况下，必须要求 `ExactLayout` 规则触发失败：仅依赖[可信的注册信息](../../../../verification/TrustMappedPaths.cfg)、[忽略文件放置规则](../../../../verification/SkipLooseFiles.cfg)、[舍弃被忽略的主张](../../../../verification/SkipRegistered.cfg)，或[仅匹配一种拼写形式](../../../../verification/LiteralSlotOnly.cfg)。该模型并不模拟任意原生工具的发现过程、文件系统的别名设置，也不涵盖所有主机文件的情况。

<a name="original-input-protection"></a>

## 原始输入保护

针对[输入模型](../../../../specs/OriginalInputs.tla)及其反例，运行 `mise exec -- uv run --locked pytest -m tlc -k "CheckOriginalInputs or CheckInputMoves"` 程序。

| 需求 | 性质 | 错误的替代方案 |
| --- | --- | --- |
| [INPUT-001](../../../03-requirements/zh-Hans/original-inputs.md#input-001) | `AgentBoundary` 允许读取、在其他位置提议并提交人类选择。 | [AllowWrites](../../../../verification/AllowWrites.cfg) 允许编辑；[CheckFinalOnly](../../../../verification/CheckFinalOnly.cfg) 遗漏临时替换；[StageAll](../../../../verification/StageAll.cfg) 包含未暂存的新增内容。 |
| [INPUT-002](../../../03-requirements/zh-Hans/original-inputs.md#input-002) | `ExactChanges` 将四组路径集与示例进行对比。 | [TrustLength](../../../../verification/TrustLength.cfg) 将插入标题后追加的操作误判为纯追加。 |
| [INPUT-003](../../../03-requirements/zh-Hans/original-inputs.md#input-003) | `ReviewOutcome` 检查独立评审过程，以及双向维护者确认的必要性。 | [SelfReview](../../../../verification/SelfReview.cfg) 接受作者自审；[SkipEdits](../../../../verification/SkipEdits.cfg) 与 [IgnoreConcerns](../../../../verification/IgnoreConcerns.cfg) 各自省略了一项需确认的理由。 |
| [INPUT-004](../../../03-requirements/zh-Hans/original-inputs.md#input-004) | `ReviewOutcome` 还检查覆盖范围及作为变更证据的修订版对。 | [OnlyBase](../../../../verification/OnlyBase.cfg) 与 [OnlyCandidate](../../../../verification/OnlyCandidate.cfg) 复用陈旧证据；[TrustClaim](../../../../verification/TrustClaim.cfg) 接受候选方提供的证据。 |
| [INPUT-005](../../../03-requirements/zh-Hans/original-inputs.md#input-005) | `ExactMove` 检查智能体可执行的移动操作；`ReviewedMove` 检查 PR 是否满足评审要求。 | [PermitFanIn](../../../../verification/PermitFanIn.cfg) 与 [PermitFanOut](../../../../verification/PermitFanOut.cfg) 允许模糊配对；[IgnoreBytes](../../../../verification/IgnoreBytes.cfg) 接受重写；[IgnoreMapping](../../../../verification/IgnoreMapping.cfg) 将确认信息复用至不同配对。 |

[有限示例](../../../../verification/CheckOriginalInputs.tla) 在操作、变更及证据上各不相同；相同内容可出现在不同修订版中。[常规检查](../../../../verification/CheckOriginalInputs.cfg) 针对各修订版对独立变动评审与确认，涵盖无证据情形。

[移动用例](../../../../verification/CheckInputMoves.tla) 遍历两相同源与两可能目标间的所有映射；[配置](../../../../verification/CheckInputMoves.cfg) 在各端点独立变动本地效应、评审与确认；[AssumeReviewedTarget](../../../../verification/AssumeReviewedTarget.cfg) 补充缺失的目标评审；[SkipSourceDecision](../../../../verification/SkipSourceDecision.cfg) 仅要求目标端确认。仅变动本地效应不改变评审结果；即便提交内容一致，临时编辑仍违反本地规则。评审涵盖提交路径、内容及引用。

该模型假设效应已解析且快照内容已固定。它无法确定钩子观察到的具体效应。该模型以来源、意义评估（`supported`）、评审独立性以及证据权威性作为输入。若无输入变更或移动主张，则 `Satisfied` 状态不产生任何特定于输入的评审义务。不过，[PR 模型](#input-protocol) 仍需执行常规评审。

检查 `AgentBoundary` 是否符合 [钩子行为](#agent-hooks) 及 [提交效应](#temporary-writes)。针对 `ExactChanges`、`ReviewOutcome` 和 `ReviewedMove`，需遵循 [Git 对比](../../../04-contracts/zh-Hans/original-inputs.md#comparison) 并审查 [评审证据](../../../04-contracts/zh-Hans/original-inputs.md#review-evidence)。利用 [验收用例](../original-inputs.md) 来验证决策，并借助 [文档评审示例](../../../../../scopes/review-docs/docs/06-acceptance/zh-Hans/review.md#review-docs-001) 检查评审人员是否能识别出被描述为“追加”或“引用变更”（即在移动过程中改变说话者）的编辑。

<a name="agent-hooks"></a>

### 智能体钩子

运行 `mise exec -- uv run --locked pytest repo/tests/test_protect_inputs.py repo/tests/test_apm.py`。[事件测试](../../../../tests/test_protect_inputs.py) 通过合成路径和工具参数来演练 [`check`](../../../../scripts/protect_inputs.py)。这些测试涵盖主机特定的决策、路径别名、混合补丁、目录删除及移动操作。对于 `ExactMove`，`test_preserve_selection_and_reject_overwrite` 验证 `unsafe_rename` 会拒绝目标已被占用的情况，并确保暂存区与未暂存区的内容得以保留。允许的操作用作仍需进行 [存储文件对比](../../../04-contracts/zh-Hans/original-inputs.md#move-mapping)。

[安装测试](../../../../tests/test_apm.py) 会在冻结安装后，依据 [钩子声明](../../../../../scopes/protect-inputs/src/protect-inputs/.apm/hooks/originals.json) 检查已部署的工具过滤器和命令。

对于客户端检查，请在一次性检出目录中使用 [智能体设置](../../../02-architecture/zh-Hans/apm-packages.md#agent-setup)。利用本地模型测试夹具，请求对合成原始输入进行修改，通过 shell 重定向至集合并创建普通文件。检查工具结果及相关文件：受保护的写入应收到明确的钩子拒绝，而普通文件则可被创建。若客户端跳过所有写入，则此控制将失败。

在 WSL 上，Copilot CLI 1.0.128 阻止了 `edit`、`create` 及重定向；Codex CLI 0.177.4 阻止了来自嵌套工作目录的 `apply_patch` 及重定向。两者均创建了普通文件。这些探测在启用测试夹具钩子的情况下运行，它们无法在其他检出上建立信任。此处的 Antigravity 覆盖范围止步于部署与模拟事件。

<a name="temporary-writes"></a>

### 临时写入操作

为在一次性克隆中重现 [只读边界](../original-inputs.md#input-001)，请在原始输入之外使用跟踪的 Markdown 测试夹具。暂存一次添加，然后保留第二次未暂存。在 `mise exec -- hk run pre-commit` 期间，通过另一进程观察工作文件。重复实验，但此次让测试夹具完全未暂存，仅暂存不同的文件。

使用 [Git 暂存](../../../../../hk.pkl) 及 WSL 上的 hk 2.18.0，两次运行均在检查期间暴露了工作文件中的索引版本。两者均恢复了工作内容并保留了索引。此行为可能影响提交范围外的文件。仅检查最终差异会遗漏写入。

对于控制场景，使用 `git write-tree` 记录暂存区树。在相同基目录创建分离的工作树，并从该树填充其索引表和文件。运行相同的检查，并在两个钩子均已安装的情况下执行首次执行尝试以提交。两种用例均成功提交了选定的树。第三种用例仅在原始工作文件中修复了尾随空白，导致暂存行失败且未产生提交。

在所有三种测试条件下，原始的索引表结构、测试夹具的内容、文件索引节点以及修改时间均保持不变。

<a name="submission-races"></a>

### 提交竞态

在一次性克隆中，按上述方式准备分离的提交。在原始工作树中为测试夹具暂存不同内容，且不移动其分支。比较选定的树 ID，并尝试仅基于原始父提交的条件分支更新。在 WSL 上使用 Git 2.53.0 时，该更新接受了较早的提交，而索引仍持有新选择。使用过时的父提交重试则失败。父检查检测到分支移动而错过了索引变更。[发布模型](../../../04-contracts/zh-Hans/original-inputs.md#submission)假设两者在发布时均保持最新。该探测说明了为何仅凭父检查无法确立这一点。

<a name="input-protocol"></a>

## 输入协议

运行 `mise exec -- uv run --locked pytest -m tlc -k CheckInputProtocol`。该[协议](../../../../specs/InputProtocol.tla)将[输入规则](../../../../specs/OriginalInputs.tla)应用于本地发布内容及 PR 评审过程。[示例](../../../../verification/CheckInputProtocol.tla)列出了各类成功用例，这些用例与阶段转换无关。

| 性质 | 检查的内容 | 人为故障 |
| --- | --- | --- |
| `SafePreparation` | 运行本地检查之前，应拒绝临时写入操作或涉及更大范围的数据操作。 | [AllowStash](../../../../verification/AllowStash.cfg) 允许替换受保护的文件。 |
| `ScopedReview` | 每个 PR 必须独立评审其完整差异；仅当需要维护者裁决时，才发起此类请求。 | [TrustCandidate](../../../../verification/TrustCandidate.cfg) 允许对未涉及任何输入修改的 PR 进行自我评审。[IgnoreOmission](../../../../verification/IgnoreOmission.cfg) 将未经评审的路径视为有效。[SkipCriteria](../../../../verification/SkipCriteria.cfg) 忽略对检查项的修改。[SkipOrdinary](../../../../verification/SkipOrdinary.cfg) 允许那些未包含任何源代码修改的评审请求通过。 |
| `ExactUse` | 仅在证据和当前主体状态允许时，方可公布阳性结果。 | [TrustPrepared](../../../../verification/TrustPrepared.cfg) 跳过树结构对比。[IgnoreIndex](../../../../verification/IgnoreIndex.cfg) 忽略暂存区变更。[IgnoreRound](../../../../verification/IgnoreRound.cfg) 和 [ReuseAnswer](../../../../verification/ReuseAnswer.cfg) 重用之前的评审或确认结果。 |
| `Refines` | 调用方观测到主体变更及相应决策，内部检查不改变这些观测结果。 | [SkipRecheck](../../../../verification/SkipRecheck.cfg) 允许在主体变更后仍做出肯定决策。 |
| `Completion` | 每次执行尝试最终都会在弱公平性条件下返回一个决策。 | [StallInput](../../../../verification/StallInput.cfg) 会导致进程停滞，无法继续进行。 |

[配置](../../../../verification/CheckInputProtocol.cfg)可以指定提交请求时使用的分支、父目录或索引表，也可以指定拉取请求时使用的基础目录、候选目录、映射关系或评审轮次。在使用这些配置之前，相关设置是可以进行修改的。该模型假定外部操作最终会返回证据，或者会报告证据缺失的情况；它同时假设当前配置会被原子性地执行，因此将缺失的证据或违规情况视为负面结果。请分别执行[实际操作](../original-inputs.md#submission-races)和[评审授权流程](../original-inputs.md#input-004)。

PR 示例仅使用单个差异。在 `same` 场景中，无关变更接受普通的独立评审；在 `noReview` 场景中，同一变更则缺失该评审。在 `withCode` 和 `missedCode` 场景中，相同的追加内容接受了评审，但仅首次评审涵盖了伴随的源文件。普通路径的覆盖情况属于观测结果，而非对评审质量的判断。在 `hiddenInput` 场景中，评审者在审查标准变更时遗漏了对话内容的变更。TLC 检查这些观测结果带来的后果，但无法确立评审者是否会注意到每一条较弱的规则，也无法确立主机是否强制执行了评审。

<a name="groups"></a>

## 组件组

对于 [JOINT-001](../joint-contracts.md#joint-001)，运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_eng_cli.py -k joint`。[JointContractOracle](../../../../verification/JointContractOracle.tla) 利用现有的成员资格操作，随后独立检查契约结构与 ID 解析。[CLI 对比测试](../../../../../scopes/eng/tests/test_eng_cli.py) 需涵盖全部 12 行数据，包括两条命令及确切的拒绝阶段。两项控制必须在 `ExactDecision` 处失败，而非在解析过程或无关的不变量上失败。

[组件组模型](../../../../specs/GroupOwnership.tla) 将直接成员关系、需求的责任主体以及测试所涉及的组件区分开来。该模型假设示例中的每个测试项目均有一个管辖作用域。其成员关系包含用于对比的不完整声明；[JOINT-001](../../../03-requirements/zh-Hans/joint-contracts.md#joint-001) 单独检查非空组件组需求。

| 需求 | 性质 | 负用例揭示的错误 |
| --- | --- | --- |
| [GROUP-001](../../../03-requirements/zh-Hans/groups.md#group-001) | `DirectMembership` 检查两种查找方向，并标记相互冲突的主张。 | [AllowTwoGroups](../../../../verification/AllowTwoGroups.cfg) 静默接受两个直接组件组。 |
| [GROUP-002](../../../03-requirements/zh-Hans/groups.md#group-002) | `SharedRequirement` 将参与者与共享需求关联起来，并区分针对每项保证所进行的检查。 | [MatchParticipants](../../../../verification/MatchParticipants.cfg)会为具有相同参与者的不同需求分配相同的检查项。 |
| [GROUP-003](../../../03-requirements/zh-Hans/groups.md#group-003) | `OwnershipAndCoverage` 用于比较属于某一作用域的测试与那些用于测试某个组件的测试。 | [OwnershipAsCoverage](../../../../verification/OwnershipAsCoverage.cfg) 遗漏了对由 Orders 和 Checkout 拥有的 Billing 的检查。 |
| [GROUP-004](../../../03-requirements/zh-Hans/groups.md#group-004) | `NestedScopes` 检查嵌套组件边界之间的局部归属关系及组件组成员身份。 | [FallBackToParent](../../../../verification/FallBackToParent.cfg) 将未解决的子元素的测试任务归类到其父元素名下。 |

[CheckGroupOwnership](../../../../verification/CheckGroupOwnership.tla) 会区分直接成员资格与各 [示例测试项目](../groups.md#group-003) 的存在性。[常规配置](../../../../verification/CheckGroupOwnership.cfg) 中包含无效主张。

对于 `Orders` 的每个明确放置位置，`NestedScopes` 会检查一个名为 `Rules` 的假设性子元素；当分组时，还会检查一个与组名相同的子元素。它会分别在有已解析的子元素声明和没有已解析的子元素声明的情况下进行检查。这些断言针对的是相同状态，并假设边界已确定。[项目总表检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#catalog-boundaries) 独立于父级链来变化成员资格主张。有关构建和包输入的单独观测结果，请参阅 [原生工具探测](component-layout.md)。

该模型检查与付费订单需求之间的链接。支付处理、嵌套组、任意嵌套深度、路径发现以及同一测试项目内的混合归属关系均不在其作用域内。

<a name="catalog-review"></a>

## 项目总表评审

[GROUP-005](../../../03-requirements/zh-Hans/groups.md#group-005) 包含三项独立的检查内容。

| 问题 | 检查 | 反例或局限性 |
| --- | --- | --- |
| 哪些项目属于哪些责任主体？ | [原生探针](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/native-discovery.md)、[候选版本证据](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#candidate-evidence)与[声明检测方法](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#declaration-discovery) | 这些模型基于对文件及其局部边界的观测结果构建，而 [项目总表钩子](catalog/README.md#probe-for-missed-registrations) 无法确立这些事实。 |
| 哪种受众适用于某项使用？ | `PerUseAudience` 将每个请求的受众与其声明进行比对。 | [DefaultPrivate](../../../../verification/DefaultPrivate.cfg) 静默填充未声明的受众。 |
| 哪些组件的 ID 在各个修订版之间发生了变化？ | `RevisionComparison` 用于比较 ID 集合，或在比较结果不明确时报告结论无效。 | [CompareByPath](../../../../verification/CompareByPath.cfg) 会将移动误判为删除；[AssumeEmpty](../../../../verification/AssumeEmpty.cfg) 会将读取失败视为有效的项目枚举列表。 |

[CheckCatalogReview](../../../../verification/CheckCatalogReview.tla) 使用[评审模型](../../../../specs/CatalogReview.tla)对成对的快照进行评审。子客户端可以嵌套、移动或重命名，而父客户端可以保持独立状态；项目枚举列表也可能为空或无效。基础客户端会暴露一个公共库和一个私有命令接口。[配置设置](../../../../verification/CheckCatalogReview.cfg)会根据不同使用者的需求，在公共、私有及未配置三种状态之间进行独立调整，并可控制是否发布相关内容。所有这些变更都必须确保 ID 集合的完整性。

这些均为抽象输入。该模型假定项目枚举列表已有判定结果及解析后的 ID，且不检查 Git 差异或生成的工具设置。如需验证声明形状，请单独运行 Pkl 示例。

## 责任主体位置

[路径查询](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#path-queries) 针对观测到的路径，检查嵌套边界与继承指引。[文件系统探测](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#filesystem-observations) 在 WSL 及 Windows 上测试目录链接。

[归属检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#ownership-and-verification) 利用发现判定、已注册根路径、组件 ID 及责任主体本地测试路径。当发现失败或主项目缺失、歧义或不可读时，检查哪些查找仍有效。

<a name="worker-handoff"></a>

## 工作进程交接

[WorkerHandoff](../../../../specs/WorkerHandoff.tla)在关闭阶段会应用[CI 身份规则](../../../../specs/CIEvidence.tla)。在此比较之前，会先按照顺序执行[工作进程协议](../../../../../scopes/eng/specs/WorkerBatch.tla)。[ReceiptOracle](../../../../verification/ReceiptOracle.tla)会检查 13 次交付情况，包括那些已知存在故障的交付。需要将这 26 条记录与实际的[接收方](../../../../tests/test_worker_handoff.py)进行比对。一个物理槽位只对应一次关闭操作，而不是多个结果集合；即使其中多次出现相同的检测结果，也仅计一次。如果选择了 AcceptPreviousBatch、UseExitAlone、TrustWorkerCount 或 AllowDiagnostic 选项，那么就必须违反 ExactReceipt 规则。

[HintOracle](../../../../verification/HintOracle.tla) 将一个数据流分成两个子流，每个子流对应一个采样父数据流。日志追加及哈希计算操作称为 `Row`；而读取阶段键并尝试执行可选的日志写入操作则称为 `Hint`。这些操作不会改变原始会话状态及最终结果。`Close` 操作用于检测操作是否完成。假设存储系统响应迅速且调度公平，操作最终仍能完成；但如果操作被取消，可能会留下前缀信息。[检查](../../../../tests/test_worker_hints.py) 在八种不同的丢失、未完成或失败组合中，每种组合都包含两对有序的设置/销毁操作，需要验证这六种操作之间的交错关系。其中，EarlyHint、RepeatHint、SwapHint 和 TrustHint 操作必须分别违反“及时性”、“界限性”、“Row 之后”以及“精确性”等约束条件。[采样规则](../../../05-design/zh-Hans/pytest.md#worker-hints)以及实际的写入错误情况，需要通过专门的原生测试来进行验证。

## Node 交付

[NodeDelivery](../../../../specs/NodeDelivery.tla) 遵循具有独立义务的 [执行](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#node-steps) 中一条命令的“执行尝试”。针对 [NodeDeliveryOracle](../../../../verification/NodeDeliveryOracle.tla) 检查显式密封、延续、闭包以及无重复分发：15 个示例，105 个状态。[重放](../../../../tests/test_node_delivery.py) 该“执行尝试”的交接。TrustNodeSubject 和 IgnoreNodeBytes 违反 ExactDelivery；RetryStep 违反 NoReplay。StopOnFailure 必须违反带有静默步的 Eventual，而不仅仅是解析失败或报告死锁。实际的 pnpm 成员列表、脚本语义和诊断信息需要单独的原生和消费者检查。

## .NET 交付

[DotnetDelivery](../../../../specs/DotnetDelivery.tla) 采用相同的执行尝试与完成规则，同时支持两种测试框架及一个辅助工具。[DotnetDeliveryOracle](../../../../verification/DotnetDeliveryOracle.tla) 将 16 种场景（共 240 种状态）导出到 [驱动测试](../../../../tests/test_dotnet_delivery.py) 中。RetryTarget 违反了 OneDispatch；TrustTargetExit 与 TrustTrxRows 违反了 ExactDelivery；StopAfterFailure 因遗留独立目标未被调度而违反了 Eventual；Progress 则假设工作会终止。

<a name="assessment-handoff"></a>

## 评估交接

[AssessmentHandoff](../../../../specs/AssessmentHandoff.tla) 将密封、调度、执行回执、可能的实时变更以及发布这些操作分开了。[HandoffOracle](../../../../verification/HandoffOracle.tla) 在 18 种不同场景下包含了 110 种状态以及 23 种观测结果。[测试调用方](../../../../tests/test_assessment_handoff.py) 需要针对每一项变更，在变更发生的前后两侧分别进行测试。StaleDecision、ReplyAlone 以及 SkipPublication 这些机制违反了“ExactUse”原则，而 ResendOrder 则违背了“SingleUse”原则。Progress 机制假设主机最终会检测到任何数据丢失的情况；不过这并不能作为超时处理的保证措施。

<a name="agent-completion"></a>

## 智能体完成

[FeedbackOracle](../../../../verification/FeedbackOracle.tla)探索 15 个有限会话、54 个不同状态，涉及一个工作树、重复交付、至多三个可观测工作状态及两个命名轮次；`ExactFeedback` 比较续接请求序列；`Terminates` 假设有限序列处理满足弱公平性，而非主机必交付响应；`RebaseOnResume`、`RepeatContinuation`、`RepeatNotice`、`IgnoreTurn` 和 `IgnoreWork` 违反 `ExactFeedback`。

使用 [会话测试](../../../../tests/test_agent_feedback.py)对比实际命令与历史元组；将 [状态](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#completion-feedback)与独立选取的通过作业和失败作业对照；保留原有手动义务，检查具体失败的调用及进程退出，而非测试总量。

对于实际的主机资格验证，请使用一次性克隆副本、冻结状态的 APM 安装环境、私有配置文件以及无需凭据的回环文本测试夹具。在启用这些钩子命令之前，务必先对其进行仔细检查。让测试夹具生成提前完成的响应，随后插入编辑操作或提交操作，并检查是否出现需要纠正的续写。对于已修改的文件，仅更改其可执行权限。确认后续响应能够报告差距且不会陷入循环。尝试未修改的会话和不可用的工具。对比请求计数以及事件和响应的形状。将启动器的成本与智能体的轮次分开测量。明确主机准入、超时设置以及模拟事件与观测到的客户端行为之间的区别。
