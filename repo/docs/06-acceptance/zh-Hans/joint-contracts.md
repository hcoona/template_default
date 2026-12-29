# 联合契约验收

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../joint-contracts.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## JOINT-001

通过 [CheckParticipants](../../../../scopes/eng/src/Ownership.cs) 细化 [JOINT-001](../../03-requirements/zh-Hans/joint-contracts.md#joint-001)。该模式首先检查声明，随后在解决冲突后由读取器解析组件身份，并确保契约与其参与者分离。

TLA+: [Decision](../../../specs/JointContracts.tla) → [ExactDecision](../../../verification/JointContractOracle.cfg)

使用 [键入式导出用例](../../../tests/test_catalog.py) 和 [CLI 对比](../../../../scopes/eng/tests/test_eng_cli.py)。判定器枚举 12 个独立快照，而非一系列编辑序列。起始状态为 `Store` 中的 `Orders`、独立的 `Billing` 以及联合契约 `Paid`。

| 变更 | 预期观测结果 |
| --- | --- |
| 反转这两个参与者的引用。 | 两份执行指令均解析为相同的两个组件，且成员资格均未变更。 |
| 添加 `tests/Verify.csproj` 文件 | 其责任主体为 `Paid`，主标志为 false，且参与者保持身份不变。 |
| 用组件组路径或未知 ID 替换参与者。 | 以 `invalid-participant` 为由拒绝该契约和项目总表。 |
| 为第二个组件分配相同的原生 ID。 | 歧义导致引用失败。 |
| 仅提供一个参与者、重复引用、添加成员、将契约设为主契约，或将项目置于测试范围之外。 | 在项目总表评估阶段，拒绝该声明。 |
| 移除 `Store` 中的最后一个成员 | 即使该组件组仍有测试用例，也予以拒绝。 |
| 通过另一个映射文件，在 `Paid` 下声明某个组件、组件组或联合契约。 | 报告根本性冲突；不得为任一边界指定责任主体。 |

[AllowContractMembers](../../../verification/AllowContractMembers.cfg) 与 [TrustParticipantNames](../../../verification/TrustParticipantNames.cfg) 在初始状态下必须违反 `ExactDecision`。[已安装的读取器](../../../../scopes/eng/tests/test_eng_delivery.py) 还会检查标准化的 Python 标识符。[边界用例](../../../../scopes/eng/tests/Eng.Tests/BoundaryTests.cs) 涵盖引用相同组件的两种契约情形。请分别检查 [文档路径](../../../tests/test_acceptance.py)。

评审时，需确认每位声明的参与者确实为契约做出了贡献，且每个本地项目均用于验证该契约。仅凭路径和身份标识，无法排除那些隐藏在辅助组件中或由无关参与者（拥有有效身份）参与的情况。
