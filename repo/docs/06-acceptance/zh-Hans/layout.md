# 物理作用域验收

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../layout.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## LAYOUT-001

通过 [Topology](../../../../scopes/eng/src/Topology.cs) 细化 [LAYOUT-001](../../03-requirements/zh-Hans/layout.md#layout-001)。独立访问声明的根目录及 Git 路径，包括已注册但无关联项目的责任主体，并要求子槽位必须精确匹配。

TLA+: [Fits](../../../specs/PhysicalLayout.tla) → [ExactLayout](../../../verification/LayoutOracle.cfg)

[使用匹配的 CLI 执行真实检出](../../../tests/test_layout.py)，检查双向操作下的根视图、本地仓库资产及责任主体信息。[模型对比](../../../../scopes/eng/tests/test_layout.py) 必须拒绝插入分类层，即使项目总表一致；同时拒绝缺失中间父节点、子槽位中的异常文件以及位于 `tests/` 下的子节点。单独的中性容器不构成作用域，应予以拒绝。作用域边界处预留槽位的变体用例亦应拒绝；非边界路径（如 `src/scopes/data`）应保持合法。在未占用的子槽位中注册辅助对象后，仅修改忽略规则无法通过任一版本验证。未注册的缺失文件仍需生成独立的诊断信息。

针对迁移操作，需与[先前义务](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)进行比对：

- 映射路径后，比对注册的项目集、组件 ID、直接隶属关系、使用项、参与者及各责任主体的本地验收链接。保留指导信息在其预定用途处的有效性，而非泛化至所有同级项。
- 比对原生工作区成员关系、构建导入项、源代码及按目标的选择情况。库可在无共享源代码的情况下编译：移除共享通配匹配后，验证实际依赖的消费者。
- 修改一个共享输入项，观察各消费项目的 Git 版本计算结果，而非父目录的变化。历史重置或版本号调整应与编译过程分开评审。
- 确认相对引用、部署方案、许可证及交付输入等所有输入项，并完成每项[输入移动](original-inputs.md#input-005)的核查。通过此类机械性核查并不等同于完成评审。
