# ADR-0007 — 在 Pkl 中注册受管理的项目

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0007-register-governed-projects-in-pkl.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已被取代

[ADR-0009](0009-distinguish-groups-components-and-projects.md) 于 2026-12-16 替换了项目总表中的相关术语及字段，原有的决策内容保持不变。

在 [2026-12-15 的布局评审](../../../03-requirements/zh-Hans/groups.md#intent-and-constraints) 中，维护者批准了项目总表、责任主体的本地测试以及原生身份标识。CLI 与生成的策略检查属于独立的实现工作。

## 适用范围

审核人员如何识别检出目录中的独立管理项目、其所属组件组，以及用于选择共享规则的支持承诺。[ADR-0005](0005-keep-tests-with-their-owner.md) 涉及测试放置问题。

## 资料来源

### 人工输入

[初始构想，第二轮](../../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-2) 提出将受众、来源与测试的区分以及受支持的使用场景作为潜在的政策输入。[工具选择，第二和第三阶段](../../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) 要求生成 Pkl 并在来源中明确受管理的 APM 技能。[目录结构与项目分组，第二轮](../../../01-governance/zh-Hans/sources/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-2) 提出独立于路径维护元数据的选项。

### 先前的决策与约束

[GROUP-005](../../../03-requirements/zh-Hans/groups.md#group-005)要求审核人员区分独立项目与辅助项目，并根据不同的使用场景选择相应的策略。

### 智能体的提议与研究

该智能体为[示例项目](../../../06-acceptance/zh-Hans/verification/catalog/README.md)提出了一份结构化的项目总表。[Pkl 类型的约束条件](https://pkl-lang.org/main/current/language-reference/index.html#type-constraints)能够帮助在评估过程中验证输入数据的格式是否正确。

## 背景

应用程序可包含多个构建项目。组件组可能拥有工作区声明文件，但自身不产出产品。单个包可提供受支持的库及内部命令。固定深度的遍历无法从文件名中恢复这些决策。

## 决策驱动因素

每个事实须保留单一权威。重分类时应最小化修改，治理变更须可审查，且包内容须保持稳定。

## 考虑过的方案

| 处理方法 | 如何确定一个项目是否属于此类项目 | 成本 |
| --- | --- | --- |
| 分类目录 | 匹配路径并验证原生名称。 | 每个位置对应一个类别。策略变更可能导致项目被调整到其他类别。 |
| 原生发现功能 | 检查构建或包的声明内容。 | 需要额外的信号来区分受支持的项目与辅助工具或工作区。 |
| 本地元数据 | 为每个责任主体设置一个标记。 | 标记随项目移动。标记需要发现规则，且可能影响包的输入。 |
| 显式项目总表 | 相对于项目目录注册一个拥有者条目。 | 移动操作需要编辑路径。新增或删除的注册记录需独立评审。 |

JSON 和 Pkl 均可表示项目总表。Pkl 允许仓库共享类型化定义，并将大型组件组拆分为模块；JSON 则支持其他语言更直接地访问，但需额外的校验步骤。两者均需进行原生身份检查。

<a name="decision"></a>

## 决策

在仓库根目录使用一个 [repoCatalog.pkl](../../../../repoCatalog.pkl)。除非组件组的成员映射从独立导入文件中受益，否则应将其内联。每个键指向相对于其所属仓库或组件组的目录。每个项目命名定义其仓库级唯一 ID 的原生条目；组件组无需原生条目。不得维护第二份成员列表或重复项目 ID。

| 事实 | 来源代码 |
| --- | --- |
| 独立责任主体及直接成员资格 | 在项目总表中的位置。不属于任何组件组的项目属于独立项目。 |
| 项目 ID | 由 `entry` 选定的 [原生声明](../../../01-governance/zh-Hans/component-classification.md#component-identity)。目录名称可以不同。 |
| 支持的使用场景与目标受众 | 当策略依赖明确承诺时，该承诺即构成约束。示例将每种使用场景映射至其对应的受众。 |
| 测试责任主体及参与者 | [本地测试决策](0005-keep-tests-with-their-owner.md#decision) 及其引用的需求或测试套件。 |
| 发布内容与发布方式 | [独立的发布与出版决策](../../../01-governance/zh-Hans/component-classification.md#releases-and-publishing)。 |

评估完整的项目总表。由 `eng` 验证根目录并一次性解析原生名称。Pkl 可消费该结果以选择生成配置的目标。选择项目并不等同于识别其内部的具体文件。对于混合用途项目，需将每项检查绑定至相关的原生目标，并保持测试独立。

检查缺失必要承诺即构成诊断信息。工具或审核人员均不得从包的发布标志中推断此情况。

## 后果

受众变更会修改单一承诺；重命名目录会更新其定位器；替换原生项目需执行新的身份核验。若存在重复根目录、责任主体歧义或缺失条目，则在生成策略前必须导致验证失败。辅助工具不得静默接管缺失条目。

项目总表无法自行识别遗漏项。需将原生候选项与已知责任主体比对，并将无法解释的差异上报以进行分类。评审期间，需将解析后的项目枚举列表与基准修订版进行比对，涵盖剩余父目录内部被移除的内容。新的辅助项目与新的独立项目可能拥有相同的原生声明，由维护者决定适用何种契约。

## 确认

核对[项目总表](../../../../repoCatalog.pkl)是否符合[布局规则](../repository-layout.md#registration)。运行[项目总表探测](../../../06-acceptance/zh-Hans/verification/catalog/README.md)、[验收用例](../../../06-acceptance/zh-Hans/groups.md#group-005)及[APM 安装检查](../apm-packages.md#install-and-update)。模式校验声明结构。原生查找、数据调和及生成的策略覆盖率仍需端到端验证。

## 相关工件

- [当前工程 CLI 需求](../../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md)
- [项目归属检查](../../../06-acceptance/zh-Hans/verification/README.md)

## 替代关系

本文档取代 [ADR-0002](0002-group-source-by-visibility-and-kind.md) 和 [ADR-0003](0003-use-native-project-identities.md)。

[ADR-0009](0009-distinguish-groups-components-and-projects.md) 取代本决策。
