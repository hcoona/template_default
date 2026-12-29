# Ruby 验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ruby.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-016

通过 [RunSuiteAsync](../../../src/RubyExecution.cs) 细化 [ENG-016](../../03-requirements/zh-Hans/ruby.md#eng-016)。在调度前进行预留，合并数据流并保留退出与输出观测结果；[关闭操作](../../../src/RubyEvidence.cs) 单独匹配考勤记录，而 [计划工作](../../../src/AttemptPlan.cs) 则另行匹配。

TLA+: [Close](../../../specs/RubySuite.tla) → [Exact](../../../verification/RubyOracle.cfg)

将 [实际监考员与评估结果](../../../tests/test_ruby_execution.py) 与每个 [有限画像](../../../verification/RubyOracle.tla) 进行比对。仅需一个项目、两个示例及一条命令，即可区分缺失或重复的 ID 以及顺序错乱的考勤记录。将检出、启动及存储失败视为有界输入。需验证可达的成功、完全失败、时序完成以及四种故障变体。

- 在 [ValidateAsync](../../../src/RubyExecution.cs) 中，输入检查与预留实现遵循 `Reserve` 规则；任何已变更的可执行文件、候选项、列表项、被锁定的资源或被占用的槽位均无法启动示例。在调用方完成检查后，需使用标记及失败行来标识该槽位；若监督程序拒绝该执行指令，则无需触发原生退出或返回用例结果。
- 实际启动实现 `Start`。流式观测与退出观测可能以任意顺序到达。双端排水后的文件检查细化了 `Close`；其余读取表现为静默步。需检查中断及非零退出导致的报告缺失。丢失的响应不得抹去当前失败的示例。
- 仅 [消费作业](../../../../../repo/docs/06-acceptance/zh-Hans/engineering-platform.md#platform-014) 可见完整性：即使预执行行看似成功，仍需会话。拒绝迟到或重复的考勤、过滤器、不同名称、待定或外部错误以及丢失的交付。拥有完整证据的失败示例本身并非覆盖缺口。

假设受信任的进程最终返回、管道关闭且存储系统响应。测试夹具控制运行器的观测结果；需分别对比真实交付包与已安装产品。此处不隐含对钩子诚实性或进程无界进展的证明。
