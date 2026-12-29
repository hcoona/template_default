# 仓库验证

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../verification/README.md) · 简体中文机器译本，请以原文为准。

该目录将需求与模型配置、反例以及可复现的检测方法相对应起来。有关 pytest 测试套件和共享测试夹具的信息，请参阅[仓库中的测试内容](../tests/README.md)。

<a name="run-from-the-repository-root"></a>

## 从仓库根目录运行

```sh
mise install --locked python uv java github:tlaplus/tlaplus
mise exec -- uv run --locked pytest -m tlc
```

[共享的 TLC 测试](../../../../tests/test_ownership.py)以及[责任主体本地的指导判定器](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#guidance-oracle)会记录每种配置下的预期状态数量或违规情况。常规测试必须覆盖所有的状态组合；存在缺陷的配置变体必然会违反所规定的不变量、行为属性或时间属性。[命令协议](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#command-protocol)会同时检查测试结果以及测试是否最终完成。

非 TLC 测试套件中的 `test_model_inventory` 命令会检查这两个验证目录：每个 `.cfg` 文件是否都对应一条清单记录，以及每个 `Check*.tla` 文件是否都具有正确的配置内容。[完整命令](../../../05-design/zh-Hans/ci.md#case-evidence)还会检测正在运行的测试实际使用了哪些配置项。即使同时删除某项配置及其对应的测试用例，覆盖范围仍然有可能下降。请查看[完整的变更记录](../../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)。

pytest 运行器会为每个 JVM 分配一个独立的临时目录。在[TLA+ Tools 1.7.4](https://github.com/tlaplus/tlaplus/blob/v1.7.4/tlatools/org.lamport.tlatools/src/util/SimpleFilenameToStream.java#L223-L224)中，即便是为各个 JVM 设置了单独的临时目录，像 `Sequences.tla` 这样的标准模块仍然可能被其他进程[删除](https://github.com/tlaplus/tlaplus/issues/378)。在进行并行人工测试时，可以为每个 JVM 将 `-Djava.io.tmpdir` 环境变量设置为不同的现有目录。

<a name="ci-evidence"></a>

## CI 证据

运行 `mise exec -- uv run --locked pytest -m tlc -k CheckCIEvidence`。[CIEEvidence](../../../../specs/CIEvidence.tla) 会根据一个请求来评估一系列观测结果。重复的交付操作以及数据到达的顺序对评估结果没有影响。重试会改变执行尝试来识别该请求的具体检查内容，但这可能会导致在之前的检查结果仍然可见的情况下产生时间间隔。

| 需求 | 属性 | 故意设置的错误 |
| --- | --- | --- |
| [CI-001](../../../03-requirements/zh-Hans/ci.md#ci-001) | `FullScope` 要求进行四种测试套件检查或文件检查，同时还需对每条接收到的消息分别进行单独检查。`CurrentEvidence` 则能够区分那些仅完成部分检查的结果。 | [OmitMessages](../../../../verification/OmitMessages.cfg) 仅执行固定的检查项。[TrustSubset](../../../../verification/TrustSubset.cfg) 会将不完整的测试套件视为完整的测试集来处理。 |
| [CI-002](../../../03-requirements/zh-Hans/ci.md#ci-002) | `CurrentEvidence` 会将某次检查的实际结果与该情况下预期的观测结果进行对比。 | [UseHead](../../../../verification/UseHead.cfg) 会使用不同的修订版本。[IgnoreCheck](../../../../verification/IgnoreCheck.cfg) 会用另一种检查方式来替代原有的检查。[IgnoreInputs](../../../../verification/IgnoreInputs.cfg) 和 [ReuseAttempt](../../../../verification/ReuseAttempt.cfg) 会将过时的报告纳入统计范围。[UseUnknown](../../../../verification/UseUnknown.cfg) 会匹配两个未知的输入值。[TrustSummary](../../../../verification/TrustSummary.cfg) 会接受那些没有参考依据的结果。 |
| [CI-003](../../../03-requirements/zh-Hans/ci.md#ci-003) | `Verdict` 用于检测是否成功、作用域是否完整，以及是否存在具体的失败情况或遗漏之处。 | [AcceptPartial](../../../../verification/AcceptPartial.cfg) 允许使用不完整的历史记录进行执行尝试。[SkipIsPass](../../../../verification/SkipIsPass.cfg) 会清除那些被跳过的检查项。[HideConflict](../../../../verification/HideConflict.cfg) 当某次执行尝试同时报告通过与失败结果时，该功能会隐藏这些矛盾信息。 |

[CheckCIEvidence](../../../../verification/CheckCIEvidence.tla) 能够将报告案例与第二轮检查的结果结合起来，从而分析完整记录、部分记录、空白记录以及无法获取的记录中的情况。对于那些已知为空白的记录范围，显然无需进行任何检查；而对于那些记录信息无法获取的情况，即使进行了相同的检查，也会留下数据缺失的问题。

该模型以历史数据、测试套件的完整性、输入身份信息以及当前的执行尝试结果作为输入参数。[相关协议](#ci-protocol)明确了如何根据各个观测结果来计算测试套件的完整性。

<a name="ci-protocol"></a>

## CI 协议

运行 `mise exec -- uv run --locked pytest -m tlc -k CheckCIProtocol`。[CIProtocol](../../../../specs/CIProtocol.tla) 会收集每次执行尝试结束时的观测结果。[CheckCIProtocol](../../../../verification/CheckCIProtocol.tla) 会使用包含两种情况以及一个或两个进程退出结果的测试套件来进行测试；其他检查项也都各自有一条记录，用于记录它们的执行过程及退出结果。预期的故障情况及其覆盖范围是按照具体场景来规定的，这与数据收集过程以及[覆盖范围比较](../../../04-contracts/zh-Hans/ci.md#coverage)结果无关。

| 属性 | 观测结果 | 故意设置的错误 |
| --- | --- | --- |
| `WaitForReports` | 在完成评估之前，需要等待所有观测结果全部收集到位。 | [CIIgnorePending](../../../../verification/CIIgnorePending.cfg)可以在接收这些文件之前对其进行评估。 |
| `ExactResult` | 该裁决与[`Assess`](../../../../specs/CIEvidence.tla)中对当前请求所涉及事实的认定一致。 | [CICountResults](../../../../verification/CICountResults.cfg)允许使用重复的尝试来替代缺失的尝试结果。[CIIgnoreExit](../../../../verification/CIIgnoreExit.cfg)允许忽略未完成的尝试。[CIAcceptAnyExit](../../../../verification/CIAcceptAnyExit.cfg)将两种不同的退出结果视为同一种情况来计数。[CIIgnoreUnexpected](../../../../verification/CIIgnoreUnexpected.cfg)会忽略那些因额外尝试而产生的差异。[CIAllowEmpty](../../../../verification/CIAllowEmpty.cfg)允许单独出现某种退出结果。[CISameNumber](../../../../verification/CISameNumber.cfg)会将两次运行中的第一次尝试结果合并在一起进行计数。 |
| `Refines` | 在[使用场景](../../../02-architecture/zh-Hans/ci.md#from-observations-to-a-verdict)中，调用方会观察到请求内容发生了变化，同时也会进行相应的评估。数据收集与准备工作均为内部操作。 | [CIUseStale](../../../../verification/CIUseStale.cfg)会在请求发生变化后使用预先准备好的处理结果。 |
| `Completion` | 在公平性较弱的条件下，调用方最终仍能得到判决结果，即使所掌握的证据并不完整。 | [CIStall](../../../../verification/CIStall.cfg) 在准备阶段结束后就会停止运行。 |

在[常规配置](../../../../verification/CheckCIProtocol.cfg)下，报告可以以任意顺序到达。即使在准备完成后，请求也可能会发生变化。该模型假设交付是有限的、数据收集有明确的结束时间，并且当前只有一个请求在运行中。它无法为某个宿主确定这些条件，也无法识别缺失的 Git 历史记录或证明某项测试已经执行过。在集成 CI 时，需要执行[验收测试用例](../ci.md)。

<a name="verification-planning"></a>

## 验证计划

[PlanHandoff](../../../../specs/PlanHandoff.tla)会在任务派遣前确认各项预期目标是否已经达成，这一过程并不依赖于任何报告结果。[PlanOracle](../../../../verification/PlanOracle.tla)能够将缺失的目标单元分为七种类型进行分类：包括目标缺失但系统仍能正常运行的情况、目标确实缺失的情况，以及主题字段数据失效的情况。[Replay](../../../../tests/test_selection.py)功能可用于回放从 1,436 种可达状态中获取到的 14 个最终观测结果。比较在弱公平性条件下的 `ExactCoverage`、`NoEarlyWork` 以及任务完成情况。采用[提前开始执行任务](../../../../verification/StartBeforeSeal.cfg)、[仅计算已调度执行的任务](../../../../verification/CountDispatch.cfg)、[忽略额外的退出操作](../../../../verification/IgnoreExtraExit.cfg)以及[接受过时的选择结果](../../../../verification/UseStalePlan.cfg)这些策略必然会导致失败。输入数据为规模较小的抽象集合；该模型假设发现机制是可靠的，具体细节可另行参考[原生选择算法](../../../05-design/zh-Hans/planning.md)。[影响模型](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#impact-and-planning)用于确保没有任何解释会限制这些功能的发挥。

<a name="trace-evidence"></a>

## 追溯证据

[TraceEvidence](../../../../specs/TraceEvidence.tla) 规定了在 [作业选择](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#one-job-build) 之后才能执行完整的执行尝试。[判定器](../../../../verification/TraceEvidenceOracle.tla) 包含了 14 项关于声明内容、责任主体以及测试套件的观测结果，以及 6 组退出/状态对应关系。[回放](../../../../tests/test_trace_evidence.py) 则涉及针对报告使用方作出的全部 84 项决策。只有那些能够形成完整成功执行轨迹的两种排列组合才符合要求。在计数之前忽略 [评审](../../../../verification/OnlyTests.cfg)、[去重处理](../../../../verification/SameSet.cfg)，而直接考虑 [无视退出选项](../../../../verification/TrustDocument.cfg)、[信任替代责任主体](../../../../verification/AnyKnownOwner.cfg) 或 [忽略该测试套件](../../../../verification/TrustWitnessOwner.cfg)，就会违反 `ExactEvidence` 的规定。对于自动声明功能而言，`Witness` 会对比所提供的直接测试套件、符合条件的集合以及文件前缀，但它无法检测目录。该模型假定预期的结果集是已知的。它不会从候选版本的输出中推断出任何义务，也不会确认是否执行了任何测试。请在实际的检出目录上完成[PLATFORM-003](../engineering-platform.md#platform-003)练习。

<a name="checkout-bootstrap"></a>

## 从检出目录启动

运行 `mise exec -- uv run --locked pytest repo/tests/test_bootstrap.py`。[PLATFORM-002](../../../03-requirements/zh-Hans/engineering-platform.md#platform-002) 从读取者的作用域中获取 [CheckoutExecution](../../../../../scopes/eng/specs/CheckoutExecution.tla)。[BootstrapOracle](../../../../verification/BootstrapOracle.tla) 会检查初始的空集合，以及为四组保存的构建结果所对应的 32 种转换规则。`ExactLaunch` 能区分 [不必要的构建操作](../../../../verification/AlwaysCompile.cfg)、[受损的命中记录](../../../../verification/TrustCacheEntry.cfg)、[提前发布](../../../../verification/PublishFailedBuild.cfg) 和 [搜索路径回退方案](../../../../verification/TryPath.cfg)。

[测试](../../../../tests/test_bootstrap.py)使用受控的 SDK 退出状态和文件，通过选择器回放最新 TLC 记录。另外，使用实际的 mise 任务、关联检出目录和已安装的 CLI 检查构建输入与进程边界。观察到子作业已经启动，将其输出与该作业通过 CLI 直接执行的结果进行比较；发现仅修改了读取规则之后，输出结果却发生了变化。无论是通过回放方式还是使用原生方法进行测试，都无法证明这种[任意输入发现机制](../../../05-design/zh-Hans/bootstrap.md#reuse-profile)的有效性。

## 物理作用域布局

[LAYOUT-001](../layout.md#layout-001) 将 [100 个输入参数](../../../../verification/LayoutOracle.tla) 与真实的 CLI 进行比较。该模型将宿主条目和仓库文件视为明确的观测结果。需要确保 `ExactLayout` 在 [仅依赖注册这一方式](../../../../verification/TrustMappedPaths.cfg)、[跳过文件放置操作](../../../../verification/SkipLooseFiles.cfg)、[放弃那些被忽略的归属声明要求](../../../../verification/SkipRegistered.cfg) 和 [仅匹配一种拼写形式](../../../../verification/LiteralSlotOnly.cfg) 上发生失败。该模型并不涉及任意原生工具的发现过程、文件系统别名，也不涵盖所有的宿主文件。

<a name="original-input-protection"></a>

## 原始输入保护

运行 `mise exec -- uv run --locked pytest -m tlc -k "CheckOriginalInputs or CheckInputMoves"`，即可测试[输入模型](../../../../specs/OriginalInputs.tla)及其对应的反例。

| 需求 | 属性 | 有缺陷的替代方案 |
| --- | --- | --- |
| [INPUT-001](../../../03-requirements/zh-Hans/original-inputs.md#input-001) | `AgentBoundary` 允许读取数据、在其他地方提出修改建议，并最终提交由人类做出的选择结果。 | [AllowWrites](../../../../verification/AllowWrites.cfg) 允许进行编辑操作。[CheckFinalOnly](../../../../verification/CheckFinalOnly.cfg) 会忽略临时添加的内容。[StageAll](../../../../verification/StageAll.cfg) 会将未进入测试阶段的新增内容也包含在内。 |
| [INPUT-002](../../../03-requirements/zh-Hans/original-inputs.md#input-002) | `ExactChanges` 会将这四组路径与示例进行对比。 | [TrustLength](../../../../verification/TrustLength.cfg) 将一个插入的标题后紧接着的追加操作误认为是纯粹的追加操作。 |
| [INPUT-003](../../../03-requirements/zh-Hans/original-inputs.md#input-003) | `ReviewOutcome` 会同时检查独立评审的结果，以及是否确实需要维护者进行确认。 | [SelfReview](../../../../verification/SelfReview.cfg)允许作者对自己提交的评审内容进行再次审核。[SkipEdits](../../../../verification/SkipEdits.cfg)与[IgnoreConcerns](../../../../verification/IgnoreConcerns.cfg)这两种选项分别会省略一个需要确认的环节。 |
| [INPUT-004](../../../03-requirements/zh-Hans/original-inputs.md#input-004) | `ReviewOutcome` 还会检查覆盖范围以及修订版本对证据内容的变化情况。 | [OnlyBase](../../../../verification/OnlyBase.cfg)和[OnlyCandidate](../../../../verification/OnlyCandidate.cfg)会重复使用过时的证据。[TrustClaim](../../../../verification/TrustClaim.cfg)则接受候选版本提供的证据。 |
| [INPUT-005](../../../03-requirements/zh-Hans/original-inputs.md#input-005) | `ExactMove` 用于检测某个智能体能够执行哪些动作；`ReviewedMove` 则用于判断该拉取请求是否满足评审需求。 | [PermitFanIn](../../../../verification/PermitFanIn.cfg) 和 [PermitFanOut](../../../../verification/PermitFanOut.cfg) 允许存在含义模糊的配对情况。[IgnoreBytes](../../../../verification/IgnoreBytes.cfg) 支持对数据字节进行重新编码处理。[IgnoreMapping](../../../../verification/IgnoreMapping.cfg) 会将已确认的配对信息重新用于其他配对场景中。 |

[这些有限案例](../../../../verification/CheckOriginalInputs.tla)在行动方式、变更内容以及所提供的证据方面存在差异。相同的内容可能出现在不同的修订版本中。而[常规检查](../../../../verification/CheckOriginalInputs.cfg)会独立地对不同的修订版本对进行评审与确认，包括那些缺乏证据的情况。

[移动案例](../../../../verification/CheckInputMoves.tla)测试了两种相同源代码与两种可能目标代码之间的所有映射关系。[配置方案](../../../../verification/CheckInputMoves.cfg)将局部处理效果与每个端点的评审及确认流程分开处理。[AssumeReviewedTarget](../../../../verification/AssumeReviewedTarget.cfg)用于补充缺失的目标代码评审信息。[SkipSourceDecision](../../../../verification/SkipSourceDecision.cfg)仅需要在移动的目标位置进行确认。只要修改局部内容，评审结果就不会发生变化。即使提交的内容完全相同，临时进行的编辑也会违反局部规则。评审的范围包括提交的路径、内容以及引用信息。

该模型假定各种效果及快照内容都是已确定的。它无法判断某个钩子会观察到哪些具体效果。该模型以来源代码的评估结果(`supported`)、评审人员的独立性以及证据的可信度作为输入参数。在没有任何输入信息发生变化或提出任何修改要求的情况下，`Satisfied` 无需承担针对特定输入内容的评审责任；而[PR 模型](#input-protocol)仍然需要进行常规评审。

请将 `AgentBoundary` 与[钩子行为](#agent-hooks)以及[提交效果](#temporary-writes)进行对比。对于 `ExactChanges`、`ReviewOutcome` 和 `ReviewedMove`，需参照[Git 对比方法](../../../04-contracts/zh-Hans/original-inputs.md#comparison)并审查相应的[评审证据](../../../04-contracts/zh-Hans/original-inputs.md#review-evidence)。可以使用[验收用例](../original-inputs.md)来执行这些决策，同时参考[文档评审示例](../../../../../scopes/review-docs/docs/06-acceptance/zh-Hans/review.md#review-docs-001)，以检查评审人员是否能够发现那些被描述为“追加内容”或“引用信息变更”导致的发言者调整情况。

<a name="agent-hooks"></a>

### 智能体钩子

运行 `mise exec -- uv run --locked pytest repo/tests/test_protect_inputs.py repo/tests/test_apm.py`。这些[事件测试](../../../../tests/test_protect_inputs.py)会使用伪造的路径和工具参数来执行[`check`](../../../../scripts/protect_inputs.py)操作。它们用于检测与宿主相关的决策、路径别名、混合补丁、目录删除及移动等操作是否正确。对于 `ExactMove` 来说，`test_preserve_selection_and_reject_overwrite` 需要确保 `unsafe_rename` 会拒绝使用已被占用的目标位置，并且所有已准备好的数据以及未准备好的数据都能完好无损地保留下来。不过，即使满足了这些条件，仍需要 [存储文件的对比分析](../../../04-contracts/zh-Hans/original-inputs.md#move-mapping) 来完成相应的操作。

[安装测试](../../../../tests/test_apm.py)会在完成冻结安装后，检查从[钩子声明](../../../../../scopes/protect-inputs/src/protect-inputs/.apm/hooks/originals.json)中配置的已部署工具过滤器及命令是否正常工作。

在进行客户端检查时，应在一次性检出目录中使用[智能体设置](../../../02-architecture/zh-Hans/apm-packages.md#agent-setup)功能。通过使用本地模型测试夹具，可以请求对合成原始文件进行编辑操作，同时实现 shell 重定向到目标目录并创建普通文件。随后需要检查工具生成的结果以及这些文件。受保护的写入操作应被智能体有效阻止，而普通文件的创建则应被允许。如果客户端尝试跳过所有写入操作，那么这种检测机制将会失效。

在 WSL 环境中，Copilot CLI 1.0.128 版本阻止了 `edit`、`create` 操作以及目录重定向功能；Codex CLI 0.177.4 版本则阻止了 `apply_patch` 操作以及从嵌套工作目录中进行的重定向操作。这两种工具在运行时都会启用测试夹具钩子，但它们并不会对其他检出目录建立信任关系。此外，Antigravity 工具的覆盖范围仅限于部署过程及模拟事件相关的测试。

<a name="temporary-writes"></a>

### 临时写入操作

若要在一次性克隆环境中重现[只读边界条件](../original-inputs.md#input-001)，可在原始输入之外使用一个被标记为“已跟踪”的 Markdown 测试夹具。先提交第一部分修改，然后再保留第二部分未提交的修改状态。在执行 `mise exec -- hk run pre-commit` 命令时，通过另一个进程观察目标文件的变化情况。接着再次重复实验，但这次要让整个测试夹具都保持未提交状态，同时只提交另一个不同的文件。

在 WSL 环境下使用[Git stashing](../../../../../hk.pkl)功能以及 hk 2.18.0 版本时，这两种方法在检查过程中都会将索引版本显示在工作文件中。不过这两种方法都能恢复工作文件的内容，并保留索引信息。这种行为可能会影响到未提交修改的文件；如果只检查最终的差异文件，就会忽略这些被修改但尚未提交的内容。

对于某个控件，可以使用 `git write-tree` 命令来记录该工作树的状态。接下来，在相同的基目录下创建一个分离的工作树，并将该工作树的索引和文件内容复制到新工作树中。然后，在新工作树上运行相同的检查流程，并在安装了所有钩子的情况下执行提交操作。在这两种情况下，选定的工作树状态都成功被提交了。然而，在第三种情况下，虽然只修改了原始工作文件中的尾随空白字符，但在执行提交操作时出现了问题，导致提交失败。

在三种实验条件下，原始的索引树以及测试夹具中的内容、文件索引节点和修改时间均保持不变。

<a name="submission-races"></a>

### 提交竞赛

在一次性克隆的环境中，按照上述步骤准备一个分离出来的提交。在原始工作树中为该测试夹具准备不同的测试内容，同时不要修改其分支。比较所选的工作树 ID，然后尝试仅基于原始父提交来更新相应的分支。在 WSL 上使用 Git 2.53.0 时，该更新会接受之前的提交，而索引则保留新的选择内容。如果使用过时的父提交尝试重新执行操作，将会失败。父提交的检查机制能够检测到分支的移动情况，但却无法发现索引的变化。[提交模型](../../../04-contracts/zh-Hans/original-inputs.md#submission)假定在提交时这两种状态都是当前的。该实验清楚地说明了为什么仅依靠父节点的检查是无法确定这一点的。

<a name="input-protocol"></a>

## 输入协议

运行 `mise exec -- uv run --locked pytest -m tlc -k CheckInputProtocol`。该[协议](../../../../specs/InputProtocol.tla)会将[输入规则](../../../../specs/OriginalInputs.tla)应用于本地代码发布及 PR 评审流程。[示例](../../../../verification/CheckInputProtocol.tla)列出了各类阶段转换情况下的成功案例。

| 属性 | 它检查的内容 | 故意设置的缺陷 |
| --- | --- | --- |
| `SafePreparation` | 在运行本地检查之前，应拒绝执行临时写入操作或进行范围更广的数据操作。 | [AllowStash](../../../../verification/AllowStash.cfg) 允许替换受保护的文件。 |
| `ScopedReview` | 每项拉取请求都需要对其完整的差异内容进行独立评审。只有那些需要维护者判断的情况才需要提交进行评审。 | [TrustCandidate](../../../../verification/TrustCandidate.cfg)允许对未引起代码修改的 Pull Request 进行自我评审。[IgnoreOmission](../../../../verification/IgnoreOmission.cfg)会将未经过评审的代码路径视为有效代码。[SkipCriteria](../../../../verification/SkipCriteria.cfg)会忽略对检查规则所做的修改。[SkipOrdinary](../../../../verification/SkipOrdinary.cfg)则允许那些未包含任何代码修改的评审请求通过。 |
| `ExactUse` | 只有在证据和实验对象情况允许的情况下，才公布阳性结果。 | [TrustPrepared](../../../../verification/TrustPrepared.cfg)会跳过树结构比较操作。[IgnoreIndex](../../../../verification/IgnoreIndex.cfg)会忽略阶段变更内容。[IgnoreRound](../../../../verification/IgnoreRound.cfg)和[ReuseAnswer](../../../../verification/ReuseAnswer.cfg)则会重用之前的评审结果或确认信息。 |
| `Refines` | 某个调用方发现某些观测结果发生了变化，并据此做出了某个决策。然而内部检查机制使得这些观测结果并未发生改变。 | [SkipRecheck](../../../../verification/SkipRecheck.cfg)允许在主题发生变化后仍作出肯定决策。 |
| `Completion` | 每次执行尝试最终都会产生一个符合弱公平性标准的决策结果。 | [StallInput](../../../../verification/StallInput.cfg) 已停止取得进展。 |

[配置设置](../../../../verification/CheckInputProtocol.cfg)可用于指定提交请求所对应的分支、父分支或索引目录，以及用于拉取请求的基分支、候选版本、映射关系或轮次。在实际使用之前，这些配置内容可以更改一次。该模型假定外部操作最终会返回相应的证据，或者会报告证据缺失的情况。它假定当前主题会被原子性地使用，并将缺失的证据及违规行为视为负面结果。需分别行使[实际操作权](../original-inputs.md#submission-races)和[评审权](../original-inputs.md#input-004)。

这些示例中的 Pull Request 都使用了单差对比格式。在 `same` 模式中，那些无关的变更会接受常规的独立评审；而在 `noReview` 模式中，同样的变更则不会接受任何评审。在 `withCode` 和 `missedCode` 模式中，虽然对相同的代码添加操作进行了评审，但只有第一次评审会涉及相应的源文件。普通路径的覆盖范围仅属于观测结果，并不能用来评判评审质量。在 `hiddenInput` 案例中，评审者在评审标准变更时忽略了相关对话内容的变更。TLC 仅能检测这些观测结果所带来的后果，但它无法确定评审者是否一定会注意到那些较为宽松的规则，也无法确认宿主是否真正执行了评审流程。

<a name="groups"></a>

## 组件组

对于[JOINT-001](../joint-contracts.md#joint-001)，需要运行 `mise exec -- uv run --locked pytest scopes/eng/tests/test_eng_cli.py -k joint`。[JointContractOracle](../../../../verification/JointContractOracle.tla)使用现有的成员关系操作，然后分别检查契约格式和 ID 解析结果。[CLI 对比](../../../../../scopes/eng/tests/test_eng_cli.py)要求提供全部 12 行数据，包括命令内容以及具体的拒绝处理流程。在 `ExactDecision` 中，这两个检查必须都失败，而不能只是解析过程出现问题，或者与不变量相关的内容出错。

[组模型](../../../../specs/GroupOwnership.tla)将直接成员关系、需求的责任主体以及测试所涉及的组件区分开来。该模型假设示例中的每个测试项目都拥有一个明确的控制作用域，其成员关系中包含用于比较的不完整声明；[JOINT-001](../../../03-requirements/zh-Hans/joint-contracts.md#joint-001)则会单独检查那些非空的组需求。

| 需求 | 属性 | 负例所暴露出的错误 |
| --- | --- | --- |
| [GROUP-001](../../../03-requirements/zh-Hans/groups.md#group-001) | `DirectMembership` 会检查两种查找方向，并标记出相互冲突的声明。 | [AllowTwoGroups](../../../../verification/AllowTwoGroups.cfg)会默默接受两个直接组件组。 |
| [GROUP-002](../../../03-requirements/zh-Hans/groups.md#group-002) | `SharedRequirement` 将相关参与者与某一共同需求关联起来，并明确指出针对每一项保证措施应进行的检查内容。 | [MatchParticipants](../../../../verification/MatchParticipants.cfg) 会将相同的检查规则应用于那些参与者完全相同的不同需求。 |
| [GROUP-003](../../../03-requirements/zh-Hans/groups.md#group-003) | `OwnershipAndCoverage` 用于比较属于某个作用域的测试与那些使用某个组件的测试。 | [OwnershipAsCoverage](../../../../verification/OwnershipAsCoverage.cfg)未对属于订单和检出目录的计费项目进行检测。 |
| [GROUP-004](../../../03-requirements/zh-Hans/groups.md#group-004) | `NestedScopes` 用于检查嵌套组件边界之间的归属关系及组件组成员身份。 | [FallBackToParent](../../../../verification/FallBackToParent.cfg)功能会将未解决的子元素的测试任务分配给其父元素。 |

[CheckGroupOwnership](../../../../verification/CheckGroupOwnership.tla)会直接影响成员身份的认定，以及各个[示例测试项目](../groups.md#group-003)的存在情况。而[常规配置](../../../../verification/CheckGroupOwnership.cfg)中则包含一些无效的声明。

对于每个明确指定的 `Orders` 位置，`NestedScopes` 会检查一个名为 `Rules` 的假设性子组件，而在这些组件被组合成组件组时，则会检查一个名称与该组件组名称相同的子组件。它会分别尝试在存在已解析的子组件声明的情况下以及不存在此类声明的情况下进行检测。这些检测都是针对相同的状态进行的，且它们假定相关的边界已经确定好了。[目录清单检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#catalog-boundaries)会独立于母链来验证成员资格声明的有效性。关于构建过程及包输入相关的观测结果，请参阅[原生工具探测](component-layout.md)。

该模型会检查与付费订单需求相关的链接。在一个测试项目中，支付处理、嵌套组件组、任意的嵌套深度、路径发现以及混合归属关系等超出了它的作用域。

<a name="catalog-review"></a>

## 目录清单评审

[GROUP-005](../../../03-requirements/zh-Hans/groups.md#group-005) 包含三项独立的检查内容。

| 问题 | 检查 | 反例或局限性 |
| --- | --- | --- |
| 哪些项目分别属于哪些责任主体？ | [原生探针](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/native-discovery.md)、[候选版本证据](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#candidate-evidence)以及[声明发现机制](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#declaration-discovery) | 这些模型假定人们已经掌握了关于该文件及其局部边界的观测结果，但[目录清单钩子](catalog/README.md#probe-for-missed-registrations)本身无法获取这些信息。 |
| 哪种受众适用于这种使用场景？ | `PerUseAudience` 会将每个请求中指定的受众群体与其自身所声明的受众群体进行对比。 | [DefaultPrivate](../../../../verification/DefaultPrivate.cfg)会默默地为那些未被明确指定的受众对象提供相应内容。 |
| 哪些组件的 ID 在不同的修订版本中发生了变化？ | `RevisionComparison` 用于比较 ID 集合，或在比较结果无法确定时给出相应提示。 | [CompareByPath](../../../../verification/CompareByPath.cfg)会将某个操作误认为是移除操作。[AssumeEmpty](../../../../verification/AssumeEmpty.cfg)则会将读取失败的情况视为正常的清单状态。 |

[CheckCatalogReview](../../../../verification/CheckCatalogReview.tla) 使用[评审模型](../../../../specs/CatalogReview.tla)来处理成对快照。子客户端可以被嵌套、移动或重命名，而父客户端可以保持独立状态；清单信息也可能为空或无效。基础客户端会提供一个公共库以及一个私有的命令接口。[配置设置](../../../../verification/CheckCatalogReview.cfg)会根据不同受众的需求，在公开、私有以及未公开三种状态之间进行独立调整，同时还可以控制这些内容的是否被公开。仅仅这些变化本身，就足以确保各种标识符集合的完整性得以保持。

这些都属于抽象输入数据。该模型假定已获得清单确认结果以及相应的 ID 信息，但不会检查 Git 差异文件或生成的工具配置设置。对于声明格式的相关测试，需要单独运行 Pkl 示例程序。

## 责任主体所在地

[路径查询](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#path-queries)会检查嵌套边界以及继承的导航规则是否与实际观察到的路径相符。而[文件系统检测](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#filesystem-observations)则会测试 WSL 以及 Windows 系统中的目录链接功能是否正常。

[归属关系检查](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#ownership-and-verification)会利用发现结果、已注册的根节点、组件 ID 以及责任主体本地的测试路径来进行判断。当发现过程失败，或者主项目信息缺失、不明确或无法读取时，这些检查机制会用来确定哪些查找操作仍然有效。

<a name="worker-handoff"></a>

## 工作进程交接

[WorkerHandoff](../../../../specs/WorkerHandoff.tla)在结束阶段会应用[CI 身份规则](../../../../specs/CIEvidence.tla)。在此比较之前，会先按照顺序执行[工作进程协议](../../../../../scopes/eng/specs/WorkerBatch.tla)。[ReceiptOracle](../../../../verification/ReceiptOracle.tla)会检查 13 次交付情况，包括那些已知存在问题的交付记录。需要将这 26 条记录与实际的[接收方](../../../../tests/test_worker_handoff.py)进行比对。每个物理插槽只对应一次结束操作，而不是多个结果集合。其中重复出现的相同检测结果仍会被计为一次。AcceptPreviousBatch、UseExitAlone、TrustWorkerCount 和 AllowDiagnostic 这些选项必须违反“ExactReceipt”这一规则。

[HintOracle](../../../../verification/HintOracle.tla) 将一个波形数据分成两路流进行处理，每路流都对应一个采样后的父数据样本。`Row` 负责将日志数据追加到相应流中并对这些数据进行哈希处理；`Hint` 则负责读取相位关键信息，并可选择性地执行日志写入操作。这些操作并不会改变实际的会话状态及最终结果。`Close` 的任务则是检测操作是否已经完成，或者判断是否发生了任何异常情况。假设存储系统具有响应能力，调度机制也能确保任务最终能够完成；如果任务被取消，可能会留下一些残留数据。请[查看](../../../../tests/test_worker_hints.py)在八种不同的损失情况、完成时间缺失情况以及任务失败情况下，两种有序的设置/拆除操作组合所形成的六种交错执行顺序。EarlyHint、RepeatHint、SwapHint 和 TrustHint 必须分别违反 Timely、Bound、AfterRow 和 Exact 这些约束条件。针对[采样规则](../../../05-design/zh-Hans/pytest.md#worker-hints)以及实际编写过程中可能出现的错误，需要另行进行专门的原生测试。

## Node 交付

[NodeDelivery](../../../../specs/NodeDelivery.tla)在遵循[执行](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#node-steps)发出的命令后，会独立地执行另一项任务。需要检查是否存在明确的密封机制、执行尝试的连续性、任务的完成情况，以及是否会出现重复派发的情况，这些都需要针对[NodeDeliveryOracle](../../../../verification/NodeDeliveryOracle.tla)来进行验证：共包含 15 个示例和 105 种状态。[回放](../../../../tests/test_node_delivery.py)表示执行尝试的交接过程。TrustNodeSubject 和 IgnoreNodeBytes 违反 ExactDelivery，RetryStep 违反 NoReplay。StopOnFailure 必须通过停顿行为违反 Eventual，单纯解析失败或报告死锁均不符合要求。实际的 pnpm 成员列表、脚本语义和诊断信息投影还需要单独开展原生检查与使用方检查。

## .NET 交付

[DotnetDelivery](../../../../specs/DotnetDelivery.tla) 在两个测试框架和一个辅助项目上应用共享的执行与完成规则。[DotnetDeliveryOracle](../../../../verification/DotnetDeliveryOracle.tla) 向[驱动程序测试](../../../../tests/test_dotnet_delivery.py)导出 16 个场景（240 个状态）。RetryTarget 违反 OneDispatch。TrustTargetExit 和 TrustTrxRows 违反 ExactDelivery。StopAfterFailure 因未分派独立目标而违反 Eventual。进展性假设任务最终终止。

<a name="assessment-handoff"></a>

## 评估交接

[AssessmentHandoff](../../../../specs/AssessmentHandoff.tla) 将密封、调度、回执处理、可能的实时变更以及发布等环节分离开来。[HandoffOracle](../../../../verification/HandoffOracle.tla) 在 18 种不同场景下包含了 110 种状态和 23 种观测结果。[Test the caller](../../../../tests/test_assessment_handoff.py) 需要针对每次变更的双方进行测试。StaleDecision、ReplyAlone 和 SkipPublication 这些机制违反了“ExactUse”原则，而 ResendOrder 则违背了“SingleUse”原则。Progress 机制假设宿主最终会观察到任何数据丢失的情况；但这并不能作为超时处理的保证措施。

<a name="agent-completion"></a>

## 智能体任务完成

[FeedbackOracle](../../../../verification/FeedbackOracle.tla)研究了 15 种有限的会话类型、54 种不同的状态，其中涉及一个工作树、重复的交付过程、至多三种可观察到的工作状态，以及两种被命名的转换方式。`ExactFeedback` 则用于比较用户请求继续进行会议的序列。`Terminates` 假设在处理有限序列时存在弱公平性，但并不要求宿主必须作出响应。`RebaseOnResume`、`RepeatContinuation`、`RepeatNotice`、`IgnoreTurn` 以及 `IgnoreWork` 这些机制均违反了 `ExactFeedback` 原则。

使用[会话测试](../../../../tests/test_agent_feedback.py)将实际执行的命令与历史记录中的命令元组进行对比。将[状态信息](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#completion-feedback)与另外选定的、能够通过或失败的作业进行对照分析。同时，仍需遵守原有的人工操作规范，重点检查那些具体导致失败的操作以及进程的退出情况，而不仅仅是整体的测试结果。

对于实际的宿主资格验证，可以使用一次性克隆副本、已冻结的 APM 安装环境、私有配置文件以及无需凭据即可使用的回环文本测试夹具。在启用这些钩子命令之前，先仔细检查它们的内容。让测试夹具发出提前完成的信号，然后对其进行修改或提交更改，最后检查是否出现了需要纠正的情况。只需修改已修改文件的执行权限即可完成操作。确认下一次响应能够在不导致循环的情况下报告存在的问题。尝试使用未发生任何变化的会话以及无法使用的工具进行测试，然后比较请求次数以及事件和响应的形态。将启动器的成本与智能体的运行成本分开进行测量。明确说明宿主的接入规则、超时设置，以及模拟事件与实际客户端行为之间的区别。
