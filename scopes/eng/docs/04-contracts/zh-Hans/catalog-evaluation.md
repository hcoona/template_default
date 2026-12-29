# 目录清单评估

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../catalog-evaluation.md) · 简体中文机器译本，请以原文为准。

[ADR-0010](../../../../../repo/docs/02-architecture/zh-Hans/adr/0010-evolve-the-catalog-and-eng-together.md)要求对[命令](../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge)进行一次检出目录级别的评估。对于普通的上下文查询，即使只需要处理一个文件，也需要使用所有可能的身份验证信息。

<a name="evaluation-result"></a>

## 评估结果

对于上下文查询，需要根据原始工作目录来解析调用方的路径。应使用调用环境所选择的 Pkl CLI，并使用与[hk.pkl](../../../../../hk.pkl)中 `catalog-schema` 步骤相同的参数，在检出目录根目录下运行[typed export](../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#typed-export)命令。每个命令都会直接调用 Pkl，而无需加载任何钩子配置或进行 hk 安装。

要求程序正常退出，并在标准输出中生成一份完整的 UTF-8 JSON 文档。诊断信息应单独输出。在程序失败时，应丢弃所有输出内容，包括在程序退出前生成的合法 JSON 文档。请报告受到影响的输入数据，以及故障是发生在启动评估器、执行模块评估、读取结果阶段，还是在解析结果格式的过程中。切勿从一次失败的调用中推断出清单数据为空。

将所有声明合并在一起进行阅读。选择性阅读时可以忽略 [遗漏了无效的兄弟节点/姐妹节点](../../../../../repo/docs/06-acceptance/zh-Hans/verification/catalog/README.md#evaluation-and-inspection)；而 [路径基](../../../../../repo/docs/02-architecture/zh-Hans/repository-layout.md#registration)、主要选择项、承诺内容以及对文件或根目录的各类竞争性主张则应予以保留。项目名称来源于 [检查](project-inspection.md)。

<a name="exported-data"></a>

## 导出的数据

可以直接从[导出文件](../../../../../repo/verification/catalog/Export.pkl)中读取目录清单对象。一个空的目录清单会包含所有三种必需的映射结构。

```json
{"components": {}, "groups": {}, "jointContracts": {}}
```

- 在整个文档中，必须遵循[目录清单模式](../../../../../repo/verification/catalog/Catalog.pkl)的规定。所有声明的映射关系和列表，即使为空也必须显示出来。各名称必须保持原样不变。诸如组件路径之类的映射键属于数据类型；记录的字段名称区分大小写，且其格式是固定的。
- 每个组件组至少需要包含一个直接使用的组件。`jointContracts` 条目仅包含 `participants` 信息（至少两个不同的、非空的组件 ID）以及 `projects` 信息（位于 `tests/` 目录下的验证路径）。即使提供的映射为空，也应拒绝该成员声明。在完成评估后，需核对实际的组件 ID 及[责任主体范围](../../03-requirements/zh-Hans/first-version.md#eng-002)。一个在语法上有效的名称并不能证明某人属于某个群体，甚至不能说明此人已经是该群体的注册成员。
- 拒绝接受重复的键值对、缺失或未知的字段、空值、类型错误或格式不符的数据，包括无效的相对路径以及未知类型的契约。如果某个嵌套组件出现故障，则应拒绝整个解析结果。[仅通过反序列化操作](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#reader-behavior)是无法检测出这些问题的。

将检出目录的语义应用到整个文档中。在尝试其他解析器或直接渲染作者编写的模块之前，应直接拒绝无效输入。在进行评估之前，[先选择合适的解析器](execution.md#repository-checks)；即使重新使用相同的解析器，也需要再次进行评估。

## 交给归属解析环节处理

[AcceptExport](../../../specs/CatalogInputs.tla) 表示评估结果合格且符合要求。如果评估结果被拒绝，那么既无法得到肯定的回复，也无法完成验证流程。

验收允许对已注册的主要项目进行检查。[CompleteClaims](../../06-acceptance/zh-Hans/verification/README.md#catalog-inputs)还要求提供与这些项目相关的证据。对于未注册的文件，则需要通过单独的发现在案事实认定程序来处理。详情请参阅[评估案例](../../06-acceptance/zh-Hans/first-version.md#catalog-evaluation)。
