# 联合契约验收

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../joint-contracts.md) · 简体中文机器译本，请以原文为准。

## JOINT-001

通过 [CheckParticipants](../../../../scopes/eng/src/Ownership.cs) 细化 [JOINT-001](../../03-requirements/zh-Hans/joint-contracts.md#joint-001)。该模式会首先检查这些声明，随后在出现冲突时帮助读者确定各个组件的身份，并确保契约与其参与方相互独立。

TLA+: [Decision](../../../specs/JointContracts.tla) → [ExactDecision](../../../verification/JointContractOracle.cfg)

请参考[键入式导出示例](../../../tests/test_catalog.py)及[CLI 对比分析](../../../../scopes/eng/tests/test_eng_cli.py)。该判定器列出了 12 个独立的快照，而非一系列连续的修改操作。起始状态应为 `Store` 中的 `Orders`、独立的 `Billing` 以及联合契约 `Paid`。

| 更改 | 预期观测结果 |
| --- | --- |
| 颠倒这两位参与者的顺序 | 这两项命令最终都会导致相同的两个组件发生变化；它们的执行都不会改变任何组件的成员身份。 |
| 添加 `tests/Verify.csproj` 文件 | 其责任主体为 `Paid`，主要标志值为 false，且参与者的身份信息得以保留。 |
| 用组件组路径或未知 ID 替换参与者 | 使用 `invalid-participant` 理由拒绝该契约及目录清单。 |
| 为第二个组件分配相同的原生 ID | 这种模糊性导致了无法成功进行引用。 |
| 仅指定一名参与者；重复上述操作；添加另一名成员；为该契约指定主要负责者；或将某个项目排除在测试范围之外。 | 在目录清单评估阶段拒绝该申报。 |
| 删除 `Store` 类型中的最后一个成员 | 即使该组件组中仍有未通过的测试，也应当予以拒绝。 |
| 通过另一个映射，在 `Paid` 下声明一个组件组、组件或第二个联合契约。 | 报告存在根本性冲突；对于任意一条边界，都不得返回表示“责任主体已确定”的结果。 |

[AllowContractMembers](../../../verification/AllowContractMembers.cfg) 和 [TrustParticipantNames](../../../verification/TrustParticipantNames.cfg) 在初始状态下必须违反 `ExactDecision` 规则。[已安装的解析器](../../../../scopes/eng/tests/test_eng_delivery.py) 还会检查标准化后的 Python ID。[边界情况](../../../../scopes/eng/tests/Eng.Tests/BoundaryTests.cs) 包括两种情况：这两种契约引用了相同的组件。具体细节请参阅相应的[文档路径](../../../tests/test_acceptance.py)。

在评审过程中，需要确认每个被声明的参与者确实为该契约做出了贡献，而且每个本地项目也都需要进行相应的验证。仅通过路径和标识符，是无法排除那些隐藏在辅助组件中或由身份合法但与该项目无关的参与者所造成的影响。
