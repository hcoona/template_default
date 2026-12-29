# 文档结构

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../documentation-layout.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

选择负责该行为的作用域。将共享策略及系统范围内的决策放在 `repo/docs/` 目录中。将组件的需求、模型及实现设计与源代码保存在同一位置。为共享协议指定相应的责任主体。对于[联合契约](../../03-requirements/zh-Hans/joint-contracts.md#joint-001)而言，其作用域应独立于参与者的作用域，不应作为参与者的上级结构。每个参与组件都应链接到该共享协议。

<a name="directories-by-purpose"></a>

## 按用途分类的目录

以下路径均相对于 [资产目录](repository-layout.md#physical-layout)：`repo/` 用于仓库，或组件组、联合契约及组件的作用域根目录。当目录包含内容时，应创建该目录。数字编号用于文档浏览，并支持跨层级批量变更。

| 路径 | 目录 |
| --- | --- |
| `docs/README.md` | 作用域的入口点，包括指向继承规则的链接 |
| `docs/00-human-input/` | 包含 [保留作者身份](../../01-governance/zh-Hans/document-governance.md#original-input) 的原始笔记和源材料 |
| `docs/01-governance/` | 业务决策、仓库政策、工程规范与运营职责 |
| `docs/02-architecture/` | 当前边界、依赖关系、假设条件及系统设计 |
| `docs/02-architecture/adr/` | [架构决策及其理由](adr/README.md) |
| `docs/03-requirements/` | 可观察行为、质量目标、禁止出现的结果以及相关假设 |
| `docs/04-contracts/` | 接口语义、兼容性规则，以及指向原生模式和行为规范的链接 |
| `docs/05-design/` | 实现方式如何体现该模型，包括原子性、故障处理及恢复机制 |
| `docs/06-acceptance/` | 验收场景、预期结果以及用于验证这些结果的检查项目 |
| `docs/07-operations/` | 部署与恢复流程、运营观测结果及事件后续处理措施 |
| `specs/` | 可执行行为模型、性质及其精化关系 |
| `verification/` | 验证映射、可复现的输入数据、反例以及基线 |

将原生 API 模式和工程声明文件保存在工具所需使用的位置。将接口契约与相应的模型操作及性质关联起来。例如，取消契约可以指定具体操作名称，模型可以说明允许哪些并发结果出现，而实现设计则能确定哪些事务能使最终结果确定下来。

<a name="components-and-tests"></a>

## 组件与测试

将验收标准保存在责任主体的 `docs/06-acceptance/` 目录中。本地 [测试套件](repository-layout.md#registration) 通过 [稳定标识符](../../01-governance/zh-Hans/traceability.md#identifiers-and-references) 引用标准。当组件组承诺共享行为时，应将标准及组合模型与该组件组一同保存，并由各参与者链接至这些内容。

<a name="acceptance-index"></a>

## 验收索引表

在 `repo/` 目录下，无论组件的规模、目标受众或发展阶段如何，**所有**已注册的组件组、组件及联合契约都应采用这种文档编写格式。属于同一责任主体的项目应共享该责任主体的文档资源。产品说明文件是为用户准备的，但它不能替代文档索引表或验收标准。切勿编造空洞的章节内容、需求描述或人工输入信息。

责任主体应在 `docs/03-requirements/` 目录下，使用 Markdown 格式创建标题为 `## ID` 的文件以明确作出保证。在该文件的第一个保证之前，需添加一行 `Basis:` 并附上描述性的来源链接。保证内容应包含作者或决策者、相关依据及任何限制条件。来源须为本地记录、已记录的决策或已固定的外部记录。继承的契约不能替代对新意图的人工审批。

每个 `Basis:` 声明占一行。该行中第一个 ID 之前的所有内联源链接均计入。链接置于开头。标签使用普通方括号，目标地址不含括号或空格，标题可选双引号。正文或引用链接不得使用额外方括号。首个定位标识始终作为代表性依据；合格的追溯包含全部标识。在 `Refines` 行的解释中对其他本地文件使用相同的内联链接形式。它们提供反向引用，而非替代实现或依赖关系的证明。

对于每个 ID，在 `docs/06-acceptance/` 中使用相同的标题，并在 `docs/README.md` 中指定一条路由。为所有声明的交付种类编制索引表：使用 `group` 表示组件组，使用 `joint-contract` 表示联合契约，根目录下的资源或未声明种类的组件使用 `repository` 或 `component`。ID 由大写字母和数字组成，以连字符分隔，并以数字结尾。每个 ID 仅属于一个责任主体。以下是一个索引表条目的示例：

```markdown
- app: [ENG-001](06-acceptance/first-version.md#eng-001) — [test_guidance_oracle](../tests/test_eng_cli.py)
```

应使用具有代表性的测试名称和文件，而非测试套件目录或计数；共享测试可归属于外层已注册的作用域或仓库自身的测试套件，仅凭中间目录不符合要求。请查看 [经过验证的作用域视图](../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md)。对于 Vitest，使用用例标题；对于包交付脚本，使用 `test:delivery`；对于 [RSpec](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems)，在其 `*_spec.rb` 文件中使用该文件内唯一的叶级描述。对于真正的手动观测，使用 `manual: <reason>` 而非第二个链接。在验收用例中提供操作步骤和预期结果。未经评审，无法撤销自动化义务。

在验收部分链接需求，命名具体的符号或步骤，并解释对应关系。命名模型运算符及其验证配置中的性质：

```markdown
## ENG-001

Refines [ENG-001](../03-requirements/first-version.md#eng-001) via [ReadLocal](../../src/Checkout.cs): ancestor visits yield ordered instruction paths.
TLA+: [Lookup](../../specs/ContextPaths.tla) → [InheritedGuidance](../../verification/GuidanceOracle.cfg)
```

每个映射占一行。对于 [非时间保证](../../01-governance/zh-Hans/traceability.md#what-is-required)，用 `Predicate:` 替换 TLA+ 行，并说明具体关系和理由。保留假设、边界情况以及指向更丰富契约和精化的链接。这些是代表性链接，并非断言某个示例穷尽了需求。

在可信任的检出目录中，可使用[`eng verify trace`](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)来检查整个图结构。对于单个文件，`eng trace <path>` 能够报告该文件在已验证的父链中所具有的直接义务、明确的反向引用关系以及被接受的约束条件。若仅需要检查结构声明内容，可执行 `mise exec -- uv run --locked -m repo.scripts check-acceptance --json` 命令。这种快速检查方式仅会读取本地文件及简单的名称引用信息，而不会涉及远程内容或编译后的符号表。而[CI 检查](../../05-design/zh-Hans/ci.md#case-evidence)则会添加运行标识信息。需要注意的是，这两种检查方式都无法判断两个相互关联的操作是否实际上表示相同的意思。

**智能体对 2026-12-17 维护者讨论的总结。** 维护者要求每个项目都必须采用统一的文档格式，并将引入现有工作视为开发过程，而非独立流程。索引表的格式正是这一要求的工程实现方式。

<a name="template-ownership"></a>

## 模板的归属关系

| 模板 | 权威位置 | 如何复用 |
| --- | --- | --- |
| 正式记录 | 该仓库中用于该集合的共享模板，例如[ADR 模板](adr/0000-template.md) | 通过引用方式继承该模板。在此基础上创建本地记录，并在本地文档中说明任何额外的字段信息。 |
| 任务辅助工具 | 所编写技能对应的 `templates/` 目录 | 使用该技能的工作流来创建模型或配置等工作文件。 |
| 生成的配置文件 | 生成器所属方的输入，包括规划的 Pkl 定义 | 修改输入内容后，重新生成输出结果。 |

当记录集合规模扩大时，应利用其中的 `README.md` 文件来说明何时需要创建新记录、如何更新记录以及现有记录的存放位置。请注意，模板不应被计入记录数量或用于状态检查中。

## 资料来源

- **依据** [初始构想，第一轮](../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)中提到了第 2 至 3 项内容，即关于如何整理正式文档以及追溯其来源。
- **依据** [工具选择，第二轮](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) 关于生成的配置，以及 [第三轮](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) 关于人工撰写的 APM 技能。
- **参考** 在[工作流导出结果](../../01-governance/zh-Hans/sources/2026-12-14_01_tla-to-csharp-workflow.md)中，最后收到了两位助理的回复。其中，消息 `c703d10f-a3e2-52d2-9c2f-6390b17f9144` 建议将第 2.1、8 和 18 节中的规范与实现设计内容分开处理；而消息 `9a09e9e8-9c75-5ff8-b220-8851a753db17` 则提议按组件进行分类整理，并将任务相关辅助信息与技能要求放在第 3 节和第 5.2 节中。
