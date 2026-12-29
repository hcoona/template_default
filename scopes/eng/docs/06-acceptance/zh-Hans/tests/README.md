# 工程 CLI 测试

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../tests/README.md) · [术语表](../../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

从仓库根目录出发，使用 [本地工具](../../../../../../repo/docs/01-governance/zh-Hans/overview.md#local-checks) 以及在检出目录之外的新建目录来替代 `../eng-tests` 路径。[测试项目](../../../../tests/Eng.Tests/Eng.Tests.csproj) 会通过其项目引用来构建 CLI。使用所选 SDK 运行生成的 MSTest 可执行文件即可。

```sh
mise exec -- dotnet build scopes/eng/tests/Eng.Tests/Eng.Tests.csproj -c Release -p:RestoreLockedMode=true --artifacts-path ../eng-tests
mise exec -- dotnet ../eng-tests/bin/Eng.Tests/release/Eng.Tests.dll --results-directory ../eng-tests/results
mise exec -- uv run --locked pytest scopes/eng/tests
```

| [验收区域](../first-version.md) | 自动化证据 |
| --- | --- |
| [ENG-011](../node.md) | [test_node_execution](../../../../tests/test_node_execution.py) 通过在临时工作区中使用惰性 [进程测试夹具](../../../../tests/fixtures/Member.py.in)，对比原生退出码与数据流或输出丢失的情况。[Delivery](../../../../../../repo/tests/test_node_delivery.py) 则将实际执行回执与选定步骤进行比对。 |
| [ENG-012](../dotnet.md) | [目标探针](../../../../tests/test_dotnet_execution.py) 区分两种相同选择集下的差异：有效载荷变更与执行中断。[驱动用例](../../../../../../repo/tests/test_dotnet_delivery.py) 用于演练交接流程及结果归属。 |
| [ENG-013](../assessment.md) | [评估用例](../../../../tests/test_assessment.py) 将命令与 CI 模型进行对比。[调用方控制](../../../../../../repo/tests/test_assessment_handoff.py) 在评估后调整请求或交付内容。 |
| [ENG-010](../pytest.md) | [WorkerTests](../../../../tests/Eng.Tests/WorkerTests.cs) 控制退出与数据清理。[test_execution](../../../../tests/test_execution.py) 重放工作进程历史以验证实际运行行为，涵盖已安装工具及 Linux `/dev/full` 日志写入失败场景。 |
| [ENG-014](../pytest.md#eng-014) | [模型注册](../../../../tests/test_enrollment.py) 通过判定器检查启动门控、物理分配及资格变更。 |
| [ENG-017](../pytest.md#eng-017) | [成对测试](../../../../tests/test_companion.py) 演练工作进程协议。需将各独立退出结果与 [verdict](../../../../tests/test_companion_verdict.py) 进行比对。 |
| [ENG-009](../planning.md) | [ChangeTests](../../../../tests/Eng.Tests/ChangeTests.cs) 注入错误的 Git 观测结果。[test_impact](../../../../tests/test_impact.py) 对比实际变更、关联关系、安装过程及完整规划。 |
| [ENG-008](../trace.md) | [TraceTests](../../../../tests/Eng.Tests/TraceTests.cs) 检查快照及生产者边界。[test_trace](../../../../tests/test_trace.py) 演练已安装的 CLI、直接 CLI 调用、追溯关系、导航及被拒绝的追溯。 |
| [ENG-006](../scopes.md#eng-006) | [test_scope_tree](../../../../tests/test_scope_tree.py)会将验证后的视图与 32 个模型观测结果进行对比，并将责任主体对应的项目与本地查询结果进行对照。 |
| [ENG-005](../scopes.md) | [test_scope_view](../../../../tests/test_eng_cli.py) 检查已选择选项、不可用及失败的观测结果，以及直接测试套件与包含作用域；而 [工作区消费者](../../../../../../repo/tests/test_acceptance.py) 则对比实际路由。 |
| ENG-001 | [test_guidance_oracle](../../../../tests/test_eng_cli.py)将六种查询在四种指导布局下的新鲜[TLC 观测结果](../verification/README.md#guidance-oracle)与直接通过 C# CLI 生成的输出进行了对比分析。 |
| ENG-001 以及 ENG-002 | [ProtocolTests](../../../../tests/Eng.Tests/ProtocolTests.cs) 用于检查[命令矩阵](../../../../verification/CheckProtocol.tla)及[本地用例](../../../../verification/CheckLocal.tla)。该测试流程会结合已部署的声明文件以及预先编写好的技能脚本进行执行，同时也支持单独使用普通版本的相关文件进行测试。 |
| 联合契约 | 运行 [运行 12 个用例的对比](../../../../tests/test_eng_cli.py) 用例并检查 [已安装阅读器](../../../../tests/test_eng_delivery.py) 是否符合 [JOINT-001](../../../../../../repo/docs/06-acceptance/zh-Hans/joint-contracts.md#joint-001) 要求。 |
| 归属关系与检查 | [BoundaryTests](../../../../tests/Eng.Tests/BoundaryTests.cs)涵盖了嵌套作用域、同名组件组及成员项目、测试套件及相关指导原则。[ReaderTests](../../../../tests/Eng.Tests/ReaderTests.cs)则用于检测无效的输出结果、声明内容以及配置设置。 |
| 检出目录项目枚举列表 | [InventoryTests](../../../../tests/Eng.Tests/InventoryTests.cs)主要针对[项目枚举列表](../../../../verification/CheckInventory.tla)展开测试，用于区分路径解析失败与文件内容无法读取这两种情况。 |
| 仓库使用 | [检出目录检查](../../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository) 需要使用真实的项目总表和上下文示例进行测试，包括部分环境下的测试以及新建克隆环境的测试。 |
| ENG-015 | [完成证据](../../../../tests/test_completion.py)通过真实的 Git 代码及合成的原生观测结果来检查已发布的决策内容。[事件测试](../../../../../../repo/tests/test_agent_feedback.py)用于验证会话状态及其延续性。 |
| 命令补全功能 | [CompletionTests](../../../../tests/Eng.Tests/CompletionTests.cs) 控制流式补全顺序及评估器退出流程。[直接 CLI 测试](../../../../tests/test_eng_cli.py) 在临时工作树中运行 Git 和 Pkl，涉及索引表变更、链接及未完成的扫描。 |
| ENG-003 以及 ENG-004 | [交付测试](../../../../tests/test_eng_delivery.py) 对比 [两种安装](../verification/README.md#execution-probe) 并演练检出目录选择集。 |

测试选取已知构建，不识别任意 MSBuild 输入，也不确立 CI 溯源。链接与权限测试需 POSIX 文件系统行为支持。变更路径遍历时，请单独检查 [Windows 快捷方式](../first-version.md#path-boundaries)。假设与反例请参阅 [模型检查](../verification/README.md)。
