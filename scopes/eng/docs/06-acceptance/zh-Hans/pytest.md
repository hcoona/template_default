# 原生执行案例

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../pytest.md) · 简体中文机器译本，请以原文为准。

## ENG-010

通过 [RunAsync](../../../src/PytestExecution.cs) 细化 [ENG-010](../../03-requirements/zh-Hans/pytest.md#eng-010)。在发布一批数据之前，先关闭每个已分配的进程，并比较它们所绑定的会话信息。

TLA+: [Publish](../../../specs/WorkerBatch.tla) → [ExactBatch](../../../verification/WorkerOracle.cfg)

- [回放](../../../tests/test_execution.py)成功、失败以及未完成的会话。在数据尾部受损之前，务必保留失败案例的记录。在最后一次通过性测试结束后，中断原生完成钩子并使程序以零状态退出；仅有一组完整的阶段 ID 是无法弥补缺失的完成信息。在最终测试中，应记录下那些被捕获到的零状态中断事件；同时，在内部完成钩子返回之后，外部封装层也会引发相应的中断。
- 将之前的观测结果替换为使用相同标识符进行的另一次成功调用所产生的观测结果。交换分区，并改变实际的采集方式或解释程序。要求每次观测结果都必须使用当前的工作进程标识符进行生成。
- 需要检查与同步点的实际重叠情况，而不仅仅是经过的时间。应使用独立的通道，最多允许两个进程同时运行，这些进程必须是按顺序使用的共享工具的使用方，并且所选择的工具必须完全一致。在测试过程中，可以模拟出现以下情况：相邻进程失败、可执行文件缺失、输出结果过长、安装的工具不正确、执行顺序混乱，以及项目被锁定导致无法正常运行。在同一次运行中，阻止第一个任务的启动，并导致日志记录目标无法正常工作；同时保留另外两个任务的正常执行结果。
- 请对比[作业证据](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-005)；CLI 执行成功并不能免除人工操作的责任。

## ENG-014

通过 [ValidateAsync](../../../src/PytestExecution.cs) 细化 [ENG-014](../../03-requirements/zh-Hans/pytest.md#eng-014)。在封存该批次之前，必须确保每一个额外的独立组件都经过当前清单的授权，并且与其最初的分配记录相匹配。

TLA+: [MaySeal](../../../specs/ModelEnrollment.tla) → [ExactAdmission](../../../verification/EnrollmentOracle.cfg)

[回放该场景](../../../tests/test_enrollment.py)：属于原始测试系列，包含可接受的额外测试内容、不可接受的测试夹具、独立的故障情况，以及在发现这些问题后对测试夹具进行的调整。将这种情况与被认定为“未完成测试”的情况进行对比。重新整理这些发现和调整事项，以认定其中一例为未获批准的测试案例。在不影响已获批准测试结果的前提下，对基础输入数据进行调整。拒绝处理缺失的摘要、链接错误的清单、格式错误的条目、重复的注册记录或已更改的分配信息。同时保留[工作进程的控制机制](#eng-010)以及[原生处理方式](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-010)。

## ENG-017

通过 [ExecuteAsync](../../../src/PytestExecution.cs) 细化 [ENG-017](../../03-requirements/zh-Hans/pytest.md#eng-017)。[验证这些授权请求](../../../src/ModelEnrollment.cs)，在第二次调度之前，先让前两个工作进程参与处理，然后再让后两个观测结果参与处理。检查它们的[处理时序](../../../src/AttemptAdapters.cs)、[退出状态](../../../src/AttemptPlan.cs)以及[会话发起情况](../../../src/AttemptBindings.cs)。

TLA+: [Ordered](../../../specs/WorkerBatch.tla) → [Isolation](../../../verification/CompanionOracle.cfg)

将[实际执行的命令](../../../tests/test_companion.py)与[有界示例](verification/README.md#second-wave)进行对比。在发布结果时使用 `ExactPair` 算法，无论是否存在间隙，失败情况也必须被包含在内。要求所有配对必须在明确的同步点完成匹配。即使发现结果和分配结果在彼此之间是一致的，但如果只允许第一波请求被处理，也会拒绝这些请求。在任何一波请求中，如果发现存在此类情况，都应阻止相应的操作启动。如果其中一个工作进程失败，那么另一个工作进程的结果将会被保留；只有在有序测试中两个工作进程都失败的情况下，才会导致整个测试结果失败。在测试结果被最终确定后，可以更改相关模块的参与资格；也可以替换某个辅助模块，而这样并不会改变整个项目的结构，即使被替换的模块所涉及的测试位于项目的其他部分也是如此。将 [调用方](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-010) 和 [最终结论](assessment.md#eng-013) 的结果与实际实验数据进行对比。ENG-010 和 ENG-014 中的默认对照组及单独控制组的设置仍然有效。
