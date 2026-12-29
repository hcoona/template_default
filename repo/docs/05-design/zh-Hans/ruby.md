# Ruby 原生证据

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../ruby.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[PLATFORM-014](../../03-requirements/zh-Hans/engineering-platform.md#platform-014) 在 [原生序列](ci.md#native-overlap) 末尾检查 gem，该操作发生在见证绑定之前。项目需提供其 [声明](../../../../scopes/eng/docs/04-contracts/zh-Hans/project-inspection.md#ruby-gems)、测试配置、实际示例及消费者检查项。仅完整作业可执行 [交接](../../../../scopes/eng/docs/04-contracts/zh-Hans/ruby.md)。

1. [计划](../../../../scopes/eng/src/Planning.cs) 与 [驱动程序](../../../scripts/ci.py) 独立枚举 gemspec 及常规 RSpec 文件。切勿因项目枚举列表缺失而认定义务已履行；松散规范必须保持可见。
2. 针对每个项目，[准备](../../../scripts/ruby.py) 候选项的新鲜克隆、私有 home 目录及 gem 目录。使用选定的 Ruby 运行 Bundler，启用活跃版本、冻结安装、StandardRB JSON 及全套 RSpec JSON 发现。保留原生配置。对比 StandardRB 文件与跟踪的 Ruby 源码、测试文件（如有）、gemspec、Gemfile 及 Rakefile（如有），排除子作用域。检查克隆中生成的文件（含被忽略项）。保留配置失败可见，并继续独立工作。
3. 在安装前拒绝不同的 Ruby 版本。在分发前，要求完整的无错误 RSpec 3 发现过程且所有测试用例均通过。在发送执行指令之前，先绑定清单、源位置及示例 ID。在发送前拒绝被占用的标记和输出（包括链接）。主管仍可拒绝被占用的槽位。在归因失败前应用 [保留规则](../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md#execution)。将 [回执](../../../scripts/process_receipt.py) 与实际 CLI 退出码、预期命令及两份原始输出进行比对。通过 ID、位置和描述比较 RSpec 行与发现结果，而不考虑顺序。重复项不能替代缺失的行。分别保留失败的 ID、处理失败及摘要差异。重复的摘要字段会使报告无效，而非使无歧义行中的可识别失败无效。归一化报告中不得包含原始 stdout、异常内容或堆栈跟踪。
4. [RSpec 钩子](../../../tests/ci_rspec.rb) 会观察示例 ID，并以当前工单、过滤状态、Ruby 版本、交付包及评估名称结束测试套件；空运行不会触发任何钩子；即使两个过滤后的报告匹配，被覆盖范围的文件中仍可能丢失某个示例；请检查出席情况与过滤器，同时兼顾常规的文件覆盖率。
5. 在 [评估](assessment.md) 阶段，将经过验证的作用域与独立来源的承诺同 `rubyExecutions` 关联，并明确 `inputs` 中预分配的顺序、选择项、结果及流程退出点。由责任主体依据本地文件路径及精确的叶节点描述识别单一示例。对比实际数据与选定元数据，包括两份报告中的版本信息及当前会话数据。一个示例无法覆盖见证的移除。

将准备工作视为 [PlanHandoff](../../../specs/PlanHandoff.tla) 阶段的工作发现。Git 集合先于环境搭建；`Seal` 锁定原生选择，`Observe` 记录独立退出点及当前结果，而 `Close` 是合并操作，并非流程退出点。[测试套件模型](../../../../scopes/eng/specs/RubySuite.tla) 细化执行步骤。任一模型均无法检测可信项目代码中任意的条件性遗漏。在独立评审中，对比实际新旧示例集、设置及断言。工具、配置及外部依赖的稳定性仍为作业假设。
