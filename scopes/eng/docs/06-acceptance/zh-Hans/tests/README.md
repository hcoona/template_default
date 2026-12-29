# 工程 CLI 测试

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · 简体中文机器译本，请以原文为准。

从仓库根目录出发，使用[本地工具](../../../../../../repo/docs/01-governance/zh-Hans/overview.md#local-checks)，并在检出目录之外的新目录中替换 `../eng-tests` 这一路径。[测试项目](../../../../tests/Eng.Tests/Eng.Tests.csproj)会通过其项目引用来构建 CLI。使用所选 SDK 运行生成的 MSTest 可执行文件即可。

```sh
mise exec -- dotnet build scopes/eng/tests/Eng.Tests/Eng.Tests.csproj -c Release -p:RestoreLockedMode=true --artifacts-path ../eng-tests
mise exec -- dotnet ../eng-tests/bin/Eng.Tests/release/Eng.Tests.dll --results-directory ../eng-tests/results
mise exec -- uv run --locked pytest scopes/eng/tests
```

| [验收区域](../first-version.md) | 自动化证据收集系统 |
| --- | --- |
| [ENG-011](../node.md) | [test_node_execution](../../../../tests/test_node_execution.py)通过使用临时工作区中的惰性[进程测试夹具](../../../../tests/fixtures/Member.py.in)，对比了原生退出方式与数据流或输出丢失情况。[Delivery](../../../../../../repo/tests/test_node_delivery.py)则将实际回执与选定的执行步骤进行了对照分析。 |
| [ENG-012](../dotnet.md) | [目标探针](../../../../tests/test_dotnet_execution.py)能够区分两种情况：数据负载的变化以及执行流程的中断。[驱动程序案例](../../../../../../repo/tests/test_dotnet_delivery.py)则用于测试交接机制及结果归属问题。 |
| [ENG-013](../assessment.md) | [评估案例](../../../../tests/test_assessment.py)将上述命令与 CI 模型进行对比。在评估之后，[调用方控制](../../../../../../repo/tests/test_assessment_handoff.py)是否修改请求内容或调整交付方式。 |
| [ENG-010](../pytest.md) | [WorkerTests](../../../../tests/Eng.Tests/WorkerTests.cs) 负责控制工作进程的退出与数据清理操作。[test_execution](../../../../tests/test_execution.py) 会将工作进程的历史记录与实际运行过程进行对比分析，测试范围包括已安装的工具以及 Linux 系统中的 `/dev/full` 日志记录生成失败情况。 |
| [ENG-014](../pytest.md#eng-014) | [模型注册](../../../../tests/test_enrollment.py)会依据判定器来检查启动条件、物理分配情况以及资格变更情况是否符合要求。 |
| [ENG-017](../pytest.md#eng-017) | [这两对工作进程](../../../../tests/test_companion.py)都遵循了工作进程协议。需要将每个独立进程的退出结果与[判定标准](../../../../tests/test_companion_verdict.py)进行对比检查。 |
| [ENG-009](../planning.md) | [ChangeTests](../../../../tests/Eng.Tests/ChangeTests.cs)会注入错误的 Git 观测结果。[test_impact](../../../../tests/test_impact.py)则会对比实际发生的变更、各种关联关系、安装过程以及整体的规划情况。 |
| [ENG-008](../trace.md) | [TraceTests](../../../../tests/Eng.Tests/TraceTests.cs) 检查快照和生成方的边界。[test_trace](../../../../tests/test_trace.py) 覆盖已安装和直接运行的 CLI、导航以及被拒绝的追溯查询。 |
| [ENG-006](../scopes.md#eng-006) | [test_scope_tree](../../../../tests/test_scope_tree.py)会将经过验证的视图与 32 条模型观测结果进行对比，并将责任主体相关的项目与本地查询结果进行对照分析。 |
| [ENG-005](../scopes.md) | [test_scope_view](../../../../tests/test_eng_cli.py) 用于检查那些选择了参与测试、无法获取观测结果或测试失败的案例，以及直接涉及的测试套件和其所属的作用域。而[工作区使用方](../../../../../../repo/tests/test_acceptance.py)则会对比实际执行的路由路径。 |
| ENG-001 | [test_guidance_oracle](../../../../tests/test_eng_cli.py)将六种查询在四种指导布局下的新鲜[TLC 观测结果](../verification/README.md#guidance-oracle)与直接通过 C# CLI 获得的输出进行了对比分析。 |
| ENG-001 以及 ENG-002 | [ProtocolTests](../../../../tests/Eng.Tests/ProtocolTests.cs) 用于检查[命令矩阵](../../../../verification/CheckProtocol.tla)和[本地测试用例](../../../../verification/CheckLocal.tla)。它在已部署的清单基础上，使用预先编写好的技能脚本进行测试；同时也模拟了单独使用普通副本的情况。 |
| 联合契约 | [运行包含 12 个用例的对比](../../../../tests/test_eng_cli.py)，并根据 [JOINT-001](../../../../../../repo/docs/06-acceptance/zh-Hans/joint-contracts.md#joint-001) 检查[已安装的读取器](../../../../tests/test_eng_delivery.py)。 |
| 归属关系与检查 | [BoundaryTests](../../../../tests/Eng.Tests/BoundaryTests.cs)涵盖了嵌套作用域、同名组件组及其成员项目、测试套件及相关指导原则。[ReaderTests](../../../../tests/Eng.Tests/ReaderTests.cs)则用于检测无效的导出操作、声明内容以及配置设置。 |
| 检出目录文件清单 | [InventoryTests](../../../../tests/Eng.Tests/InventoryTests.cs)涉及[清单矩阵](../../../../verification/CheckInventory.tla)，旨在区分路径解析失败与文件内容无法读取这两种情况。 |
| 仓库的使用方式 | [检出目录检查](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository)会使用真实的目录清单和上下文示例，进行部分阶段性的测试，并创建一个新的克隆副本。 |
| ENG-015 | [完成证据](../../../../tests/test_completion.py)通过真实的 Git 代码以及合成的原生观测结果来验证已发布的决策是否正确。[事件测试](../../../../../../repo/tests/test_agent_feedback.py)用于检查会话状态及决策的延续性。 |
| 命令补全功能 | [CompletionTests](../../../../tests/Eng.Tests/CompletionTests.cs)负责控制数据流完成顺序以及评估工具的退出流程。[Direct CLI tests](../../../../tests/test_eng_cli.py)会在临时工作树中运行 Git 和 Pkl 命令，这些工作树会包含索引变更、链接信息以及未完成的扫描结果。 |
| ENG-003 以及 ENG-004 | [交付测试](../../../../tests/test_eng_delivery.py)用于比较[两种不同的安装方式](../verification/README.md#execution-probe)，并验证检出目录选择的正确性。 |

这些测试选取了已知的构建版本作为测试对象，并不针对任意的 MSBuild 输入参数进行检测，也不验证这些构建版本是否通过 CI 流程生成。链接检测与权限检测要求操作系统遵循 POSIX 文件系统规范。在修改路径遍历机制时，请单独参阅[Windows 连接点相关说明](../first-version.md#path-boundaries)；关于这些测试案例所基于的假设及对应的反例，可查看[模型检查相关内容](../verification/README.md)。
