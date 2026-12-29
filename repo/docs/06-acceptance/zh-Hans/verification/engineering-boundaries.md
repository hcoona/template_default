# 工程责任审计

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../verification/engineering-boundaries.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

使用 [ADR-0014](../../../02-architecture/zh-Hans/adr/0014-engineering-authority.md)。对**每个决策评审一个边界**，并寻找达成相同决策的其他途径。有效的索引并非证明所有调用方都使用了正确的实现。本次审计涵盖共享的工程路径，而非每个产品或主机配置的语义。

## 可观察到的失败决策

| 主动决策 | 在一次性检出目录中可以尝试哪些操作 | 剩余边界 |
| --- | --- | --- |
| [0004：封装工具](../../../../../scopes/eng/docs/06-acceptance/zh-Hans/first-version.md#eng-003) | 运行两个相同版本但规则不同的安装实例，检查加载的字节数据及最终结果是否一致。 | 版本不等于构建身份。应将原生打包与启动过程分离。 |
| [0005：本地测试](../groups.md#group-004) | 将收集的验收测试放入中间容器的 `tests/` 目录，并将其绑定关系与 [已验证的作用域视图](../../../../../scopes/eng/docs/04-contracts/zh-Hans/scopes.md) 进行比对。 | 某种测试可能能够有效验证产品的正确性，但却不存在相应的责任主体。 |
| [0006: 工具链](../../../01-governance/zh-Hans/repository-checks.md#ecosystem-defaults) | 对比原生工具的实际文件列表、诊断信息与运行时表现与其预期角色；如有差异，执行 [构建覆盖](component-layout.md#shared-properties-and-package-versions)。 | 默认设置并不构成“所有导入项目均使用默认运行器”的主张。需逐一核查各项例外及其对应目标。 |
| [0009: 注册](../groups.md#group-005) | 可添加辅助工具，或直接修改注册信息。需分别检查类型化导出、实际查找结果以及检出目录的验证情况。 | 声明的作用域不等于观测到的身份。跨修订版对比仍需依赖两份有效的项目枚举列表。 |
| [0010：阅读器选择集](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks) | 仅修改读取逻辑时，才需更新项目总表数据；两者均需评审；仅当其有效输入发生变化时，才需生成新的可执行文件。 | [自动选择](../../../05-design/zh-Hans/bootstrap.md) 针对的是受限的构建配置，而非任意的 MSBuild 逻辑。 |
| [0012: 评审](../../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks) | 移除区分性检查及其对应需求时，即便 CI 状态为绿色，也须与先前的承诺进行对比。 | 没有任何候选版本检查能提供独立审批依据；评审提示无法强制要求主机权限。 |
| [0013：参与度](../joint-contracts.md#joint-001) | 可用组件组替换参与者，或通过契约下方的第二层映射注册责任主体。 | 模式校验无法解析原生 ID；参与者不属于上级测试套件。 |
| [0014：权限](../engineering-platform.md#platform-001) | 在已批准的 Python 入口点之后，注册第二个责任主体查询。仅修改读取者。将 `Test:` 链接改为仅限手动的用例。 | 命令名称绑定的是增长量，而非保留命令内部的执行轨迹；请追溯实际调用并对比输出。 |

[ADR-0011](../../../02-architecture/zh-Hans/adr/0011-compare-original-inputs-from-a-trusted-revision.md) 为提议状态，而非另一项必需的验证器。

<a name="callers-to-inspect"></a>

## 调用方需进行检查

[运行器](../../../../scripts/__main__.py) 仍服务于十个顶层命令。这些属于过渡性义务，并非公共 CLI 的模板。

| 今日 | 保留或迁移的内容 |
| --- | --- |
| `check-acceptance`, `adr-index` | 快速结构检查使用 [声明的路径](../../../../scripts/acceptance.py)，而非已验证的成员资格。[追溯工作流](../../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md) 使用其结构读取器，而非其声明的责任主体近似值。将当前链接改为非活动决策并对比结果。 |
| `review-scope` | 展示决策逻辑变更的双面性。切勿使用该路径列表来减少测试数量。对比普通共享代码、删除操作及带有 [影响](../../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md) 的显式次要引用。 |
| `script-policy`, `commit-title`, `protect-inputs` | 即使读取者无法构建，也需保留快速主机反馈和 [预操作边界](../../../04-contracts/zh-Hans/original-inputs.md#agent-action)。保留现有的事件与退出契约。 |
| [生命周期钩子](../../../04-contracts/zh-Hans/agent-feedback.md) | 对比会话编辑与基于相同起始树的新干净提交，验证 [本地状态](../../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)、主机反馈及续行时的抑制情况；更改所选执行尝试但不替换报告；主机退出并不等于完成。 |
| [本地 eng 任务](../../../04-contracts/zh-Hans/bootstrap.md) | 前导的 `--` 会将整个请求转发给选定的可执行文件。[测试](../../../../tests/test_bootstrap.py) 发现未知参数、过时的安装环境以及执行失败的情况。切勿在 Python 环境中解读以 eng 开头的命令。 |
| `test-python`, `test-dotnet`, `test-node` | 保持原生集合、构建、包/消费者检查及隔离环境。对于 [pytest](../../../05-design/zh-Hans/pytest.md)，若以零退出码截断会话，则尝试查看先前报告。保留完整选择集，并区分各工作进程的退出状态与执行命令。在 [.NET 发现或执行](../../../05-design/zh-Hans/dotnet.md) 期间，若遇到大小写名称相同的兄弟程序集，请予以替换。 |
| `ci` | [eng assess](../../../../../scopes/eng/docs/04-contracts/zh-Hans/assessment.md) 将完整计划与目标选择、观测结果及进程退出状态进行协调。暂存确认消息，并将 [已发布结果](../../../05-design/zh-Hans/assessment.md) 与原始请求进行比对。[Node](../../../../scripts/node.py) 负责准备、发现及投影工作；[成员命令](../../../../../scopes/eng/docs/04-contracts/zh-Hans/node.md) 需凭 eng 回执方可执行。在进一步停用驱动程序前，须对比 [准入情况](../../../../scripts/node_execution.py)、保留的失败项及丢失的响应。 |

追溯 [hk](../../../../../hk.pkl)、[智能体任务](../../../../../mise.toml) 及 [工作流](../../../../../.github/workflows/ci.yml) 的实际调用方。特别要测试原生工具所消费的配置，而不仅限于其在 Git 中的存在。例如，可借助模型工作进程的环境变化来调整构建规则。若 [会话夹具](../../../../tests/worktrees.py) 按工作进程分别构建，则通过模型比对可能指向错误的可执行文件。检查 [单一选择及所有观测结果](../../../05-design/zh-Hans/ci.md#case-evidence)。快速检查可能通过，而完整检查却无法启动。切勿使原始输入保护机制依赖于项目总表读取的成功与否。

## 在变更边界处进行评审

对于新增命令、变更读取器、修改责任主体类型或适配层变更的情况，需从用户交互入口开始，追溯一条正常请求和一条被拒绝的请求，直至生成最终响应。哪些层可能会改变响应？哪些观测结果不可用？若忽略某项决策，哪些实际的检出目录操作会失败？请使用[相同的对比标准](../../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)分析完整差异。比较选定的身份标识与出口点，而不仅仅是统计总数。将每次运行的证据保留在源代码树之外。故意引入的故障不属于生产缺陷，历史通过记录也不能授权新规则。
