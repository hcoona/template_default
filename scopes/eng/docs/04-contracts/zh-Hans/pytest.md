# 限制 pytest 的执行范围

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../pytest.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-010](../../03-requirements/zh-Hans/pytest.md#eng-010) 是原生执行交接，而非另一种发现机制或接受任意参数的命令。对于正常的本地使用，请运行 `mise exec -- uv run --locked -m repo.scripts test-python`。完整的 [CI](../../../../../repo/docs/05-design/zh-Hans/ci.md) 使用相同的适配层。两者均优先选择并检查直接工具。仅使用受信任的检出目录、原生环境和全新的私有作业存储。这并非沙箱。

<a name="operation"></a>

## 操作

`eng execute pytest` 从标准输入中读取一条 UTF-8 JSON 执行指令。调用方需指定目标项目，提供其准备好的外部工作区及原生环境，并等待命令的输出与退出状态。此工作进程操作既无需再次进行 Pkl 导出，也不要求测试计划成功通过 CI；即便测试计划被拒绝，相关工作进程仍需保持可观测性。请勿将此操作用作完整的验证器。

绑定执行尝试、候选（或本地工作树）、项目、新鲜执行 ID、发现的解释器、pytest 身份标识，以及每个物理分配对应的独立用例 ID。切勿从用例名称中获取程序、命令行或测试表达式。禁止重复、缺失、重叠或空的分配。在运行其用例之前，必须将实际集合与每个分配进行匹配。将工作目录、解释器和插件的观测结果保留在执行上下文中。

| 物理槽位 | 工作进展与完成情况 |
| --- | --- |
| `repository` | 所有常规用例。首个共享的 CLI 消费者。 |
| `independent` | 可选：仅限明确的独立 TLC 用例，无 CLI 交接。 |
| `models` | 未拆分的剩余 TLC 用例或整个模型测试套件。第二个 CLI 消费者。 |
| `companion` | 可选：单独注册的独立 TLC 用例。无需 CLI 交接。 |
| `isolated` | 所有用例均位于一个独立锁定的 pytest 项目中，可单独运行。 |

共享工作流程首先从 `repository` 和任意 `independent` 开始。在完成所有终端观测（包括处理两个输出流）后，启动 `models` 和任意 `companion`。仅同一波次内的槽位允许重叠。Companion 需占用完整的四槽布局。加入最后一波后发布。为每个进程分配独立的 pytest 缓存、临时存储，以及在适用情况下的阶段报告和模型报告。尝试执行所有分配的进程各一次，包括在邻居失败后。在未观测到其原生会话结束、进程退出及两个流关闭之前，不得认定工作进程完成。启动故障属于间隙而非退出。即使退出码为零，若原生会话未结束仍视为间隙。合并报告前，须剔除陈旧或路由错误的证据。

使用已锁定的 pytest 和 pluggy 版本。围绕 [观测生命周期](../../05-design/zh-Hans/pytest.md) 的后续 pluggy 监控不再受支持：适配层依赖 pluggy 的 `add_hookcall_monitoring` 建立的调度身份。升级时请重新检查 `_inner_hookexec` 观测。适配层不替代调度器，也无法从部分钩子链中恢复完成。

## Wire fields

[驱动程序](../../../../../repo/scripts/ci.py) 发送的是项目执行指令，而非用于导入的报告文件；这些内部名称会随对应的检出目录的变更而调整。

- `checkout` 是调用方选定的绝对根目录，`project` 是 `.` 或相对锁定的测试项目，二者需与实际工作目录匹配。在 CI 中，`candidate` 必须通过完整对象 ID 标识 HEAD；仅范围较窄的开发操作才使用字面意义上的 `local`。
- `attempt` 标识作业。`invocation` 是每个项目集合生成的全新紧凑 UUID。`tool` 和 `assemblyHash` 结合绝对路径及小写 SHA-256 哈希值，并对照调用方的完整负载，以识别选定条目；仅凭匹配的摘要不足以完成选择。
- `runtime` 包含原生 `directory`、`python`、`executable`、`prefix`、`pytest` 及 `plugin` 的观测结果。`assignments` 将槽位映射至非空且唯一的原生节点 ID 列表。请对照私有目录 `CI_PYTEST_WORK` 中的 `selection.json` 与实际执行情况进行比对。环境针对共享测试选择 `CI_PYTEST_PYTHON`，针对隔离的锁定 uv 运行选择 `UV_PROJECT_ENVIRONMENT`。

<a name="enrollment"></a>

## 报名注册

对于需要 [额外模型审批](../../../../../repo/docs/05-design/zh-Hans/pytest.md#model-enrollment) 的共享项目，当列表非空时，`runtime.enrollmentHash` 通过小写 SHA-256 哈希值标识具体的 `pyproject.toml` 字节内容。该值应从发现阶段传递至执行指令及工作进程会话中。请勿在独立项目中使用该机制；原有的独立项目体系无需额外权限即可继续使用。

[ENG-014](../../03-requirements/zh-Hans/pytest.md#eng-014) 要求为额外的独立工作提供匹配的声明文件。在启动前，需验证根输入参数及其字面家族成员关系，并确认现有的发现协议；仅有参数后缀是不透明的。对于每一个额外的非 CLI 用例，均需检查其对应的 [特定波段的授权信息](../../../../../repo/docs/05-design/zh-Hans/pytest.md#model-enrollment)。首个非 CLI 槽位不能分配给伴随家族；不同的测试夹具也可能使某个用例不符合要求，此时该用例将保留在 `models` 中。拒绝无效的 order 时不得下发 worker。启动后的失败无法作为不同的分区重试。保留其他工作进程的会话及实际退出观测结果。

## 结果

编写一份 [结果](command-results.md#process-boundary)。原生日志输出至 stderr，绝不通过 protocol stdout 传输。若顺序无效，则生成诊断信息而不执行；否则返回 `execution`，其中包含主体及每个槽位的观测结果（含失败与缺失项，若有）。不完整的观测结果即便伴随已知失败亦会导致测试未通过。切勿以 CLI 退出或聚合退出替换原生退出。成功的执行仅确立所请求的会话；[执行尝试](../../../../../repo/docs/05-design/zh-Hans/pytest.md) 必须协调各个阶段、动态子测试、配置及其他所有工作。

对比返回的 `order` 与 `workers` 的各元素。基于单一流逝时钟检查 `slot`、`ticket`（调用与槽位）、`startedMs` 和 `endedMs`，以及存在的 `drained`、原生 `exit`、`failed`、`gaps` 和原生 `session`。会话包含相同票据、运行时、收集的 `cases`、这些用例的不同绝对 `modules` 路径、会话钩子后的 `finish`、原生命令清理后的 `returned` 以及发出字节的 `phaseHash`。工作进程的 `phaseHash` 和 `configurationHash` 仅证实关闭时的观测日志，而非可信生产者。缺失的配置日志哈希为空。仅退出码 0 和 1 可关闭普通会话。被跳过的阶段可由完整会话准确报告，但仍须保留作业覆盖率缺口。
