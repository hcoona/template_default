# 原生执行用例

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../pytest.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-010

通过 [RunAsync](../../../src/PytestExecution.cs) 细化 [ENG-010](../../03-requirements/zh-Hans/pytest.md#eng-010)。在发布批次数据之前，需关闭每个已分配的进程，并比较其关联的会话信息。

TLA+: [Publish](../../../specs/WorkerBatch.tla) → [ExactBatch](../../../verification/WorkerOracle.cfg)

- [重放](../../../tests/test_execution.py)成功、失败及未完成的会话。在数据尾部受损之前，务必保留失败的用例。在最后一次通过性测试结束后，中断原生完成钩子并使程序以零状态退出；仅有一组完整的阶段标识是无法弥补缺失的完成信息。在最终测试中，应记录下那些被捕获到的零状态中断事件；同时，在内部完成钩子返回后，外部封装层也会引发相应的中断。
- 用相同 ID 的先前成功调用的观测结果替换当前观测结果。交换分区并变更实际的收集器或解释器。每次观测必须验证当前工作进程的身份。
- 检查与同步点的真实重叠，而非仅依赖经过的时间。要求使用独立通道，最多两个活跃进程，按序共享工具消费者，且选择集完全一致。需覆盖失败邻居、缺失可执行文件、长输出、已安装工具、顺序不匹配及锁定隔离项目等场景。在同一运行中阻止一个启动并导致日志目标失败，同时保留另外两个退出路径。
- 对比 [作业证据](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-005)；CLI 执行成功不能免除手动义务。

## ENG-014

通过 [ValidateAsync](../../../src/PytestExecution.cs) 细化 [ENG-014](../../03-requirements/zh-Hans/pytest.md#eng-014)。在封存批次前，要求每个额外的独立族均获当前声明文件授权，且匹配原始分配。

TLA+: [MaySeal](../../../specs/ModelEnrollment.tla) → [ExactAdmission](../../../verification/EnrollmentOracle.cfg)

重放带有原始家族、合格额外工作、不合格测试夹具、独立失败以及发现后变更的[门控](../../../tests/test_enrollment.py)。将其与已承认的不完整运行拒绝情况进行对比。重写发现与顺序以主张一个未批准用例。在不改变已批准集合的前提下修改根输入。拒绝缺失摘要、链接声明文件、格式错误条目、重复注册或变更分配的情况。保留[工作进程控制](#eng-010)和[原生用例](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-010)。

## ENG-017

通过 [ExecuteAsync](../../../src/PytestExecution.cs) 细化 [ENG-017](../../03-requirements/zh-Hans/pytest.md#eng-017)。验证[授权操作](../../../src/ModelEnrollment.cs)，在第二次调度前让前两个工作进程加入，随后让后两个观测结果加入。检查它们的[时序](../../../src/AttemptAdapters.cs)、[退出](../../../src/AttemptPlan.cs)及[发行会话](../../../src/AttemptBindings.cs)。

TLA+: [Ordered](../../../specs/WorkerBatch.tla) → [Isolation](../../../verification/CompanionOracle.cfg)

将[实际命令](../../../tests/test_companion.py)与[有界示例](verification/README.md#second-wave)进行对比。发布时使用 `ExactPair`，涵盖间隔旁的失败情况。要求所有对均在显式同步点汇合。拒绝仅凭第一波授权且发现与分配相互一致的情况。阻止任一波的启动。使任一后浪工作进程失败并保留另一结果。仅在有序测试失败时丢失伴生完成结果。封签后变更资格。替换不改变项目并集的伴生模块，包括那些命名测试位于他处的配置。将[调用方](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-010)与[裁决](assessment.md#eng-013)同物理结果对比。ENG-010 和 ENG-014 中的默认控制与孤立控制依然适用。
