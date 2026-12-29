# 项目总表评估

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../catalog-evaluation.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ADR-0010](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md)要求针对任一[命令](../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge)进行一次检出目录级别的评估。对于普通的上下文查询，即使实际上只需要访问一个文件，也需要考虑所有可能的主张。

<a name="evaluation-result"></a>

## 评估结果

对于上下文查询，需将调用方的路径相对于原始工作目录进行解析。应使用由调用环境选定的 Pkl CLI，并在检出目录根目录下运行 [类型化导出](../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)，其参数须与 [hk.pkl](../../../../../hk.pkl) 中的 `catalog-schema` 步骤保持一致。每个命令均直接调用 Pkl，无需加载钩子配置或安装 hk。

要求进程成功退出，并在标准输出中生成一份完整的 UTF-8 JSON 文档。诊断信息须单独保留。若发生故障，须丢弃所有输出内容（包括在异常退出前已写入的有效文档）。需报告受影响的输入以及故障发生的具体阶段（启动评估器、评估模块、读取结果或解析格式）。严禁从失败的调用中推断出项目枚举列表为空。

一起消费所有声明。选择性读取可能会 [遗漏无效兄弟节点](../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#evaluation-and-inspection)。保留 [路径基础](../../../../../repo/docs/02-architecture/zh-Hans/repository-layout.md#registration)、主选择项、承诺以及对根或文件的主张。项目名称来自 [检查](project-inspection.md)。

<a name="exported-data"></a>

## 导出的数据

可以直接从[导出文件](../../../../../repo/verification/catalog/Export.pkl)中读取项目总表对象。一个空的项目总表会包含所有三种必需的映射结构。

```json
{"components": {}, "groups": {}, "jointContracts": {}}
```

- 在整个文档中，必须使用[项目总表模式](../../../../../repo/verification/catalog/Catalog.pkl)。所有声明的映射和列表即使为空也会显示出来。名称必须保持原样不变。诸如组件路径之类的映射键属于数据类型。记录的字段名称区分大小写且是固定不变的。
- 每个组件组必须至少包含一个直接组件。`jointContracts` 条目仅包含 `participants`（至少两个不同的非空组件 ID）和 `projects`（位于 `tests/` 下的验证路径）。即使提供的映射为空，也须拒绝成员声明。评估后需核对实际 ID 与 [责任主体边界](../../03-requirements/zh-Hans/first-version.md#eng-002)。语法上有效的名称并不能证明其属于某成员，甚至不能证明其为已注册的参与者。
- 系统会拒绝以下情况：重复的键值对、缺失或未知的字段、空值、类型错误或格式不符的数据，包括无效的相对路径以及未知类型的契约。如果某个嵌套组件出现故障，整个解析结果也会被拒绝。[仅通过反序列化操作](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#reader-behavior)是无法确定这些属性的正确性的。

将检出目录的语义应用到整个文档中。对于无效输入，应直接予以拒绝，而无需尝试使用其他解析器或直接渲染作者编写的模块。在进行评估之前，[请先选择合适的解析器](execution.md#repository-checks)；即使重复使用同一解析器，也需要重新进行评估。

## 交接至归属关系解析

[AcceptExport](../../../specs/CatalogInputs.tla) 表示评估通过且符合规范。若评估结果为拒绝，则既无法生成肯定性上下文回答，也无法完成验证。

验收允许检查已注册的主项目。[CompleteClaims](../../06-acceptance/zh-Hans/verification/README.md#catalog-inputs) 同样要求提供这些身份主体的证据。针对未注册文件，需由独立的发现裁决进行处理，详见 [评估用例](../../06-acceptance/zh-Hans/first-version.md#catalog-evaluation)。
