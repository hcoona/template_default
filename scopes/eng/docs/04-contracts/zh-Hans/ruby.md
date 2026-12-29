# RSpec 的执行与结束过程

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ruby.md) · 简体中文机器译本，请以原文为准。

[ENG-016](../../03-requirements/zh-Hans/ruby.md#eng-016) 在内部使用了 `eng execute ruby` 这一命令。请在可靠、稳定的 Linux 检出目录中使用 [作业驱动程序](../../../../../repo/docs/05-design/zh-Hans/ruby.md) 来执行相关操作。切勿使用此方法来检查不可信的 gemspec 文件。评估和测试过程可以执行任意的项目代码及依赖项代码，但不会涉及任何部署凭据或私人数据。

## 单条指令

在完成原生准备及发现步骤后，需将相同的 UTF-8 JSON 字节数据放入新创建的私有目录中的 `selection.json` 文件中，同时也要从项目目录的 `checkout-INVOCATION` 克隆版本中通过标准输入流传递这些数据。要求如下：

- `checkout`、`candidate`、`attempt` 以及一个全新的紧凑型 UUID `invocation`。请使用实际的绝对克隆路径和具体的 Git 提交信息。
- 作业 CLI 的绝对 `tool` 路径以及 `assemblyHash` 值。在整个过程中应使用[相同的构建配置](execution.md#repository-checks)。
- 相对于根目录的 `project`、`projectHash`，相邻锁的 `lockHash`，处于活动状态的 `ruby` 和 `bundle`（绝对路径为 `path`、`version`、`digest`）。摘要信息则用小写字母 SHA-256 表示整个文件的字节内容。
- `rspec` 表示实际使用的 RSpec 3 版本。`listingHash` 对应成功试运行生成的 `listing.json`，其中不得有失败、待处理用例或外部错误。按顺序列出的 `examples` 包含原生 `id`、相对成员目录且以 `./tests/` 开头的 `file`、正整数 `line`、叶级 `description` 和完整 `title`。使用原生选择得到的完整非空集合。不得单独挑选 ID。

监督者会检查输入参数，专门预留 `rspec.started` 变量，然后使用原生[考勤支持功能](../../../../../repo/tests/ci_rspec.rb)来运行整个测试套件。被拒绝的命令不会生成任何测试结果。切勿重试那些可能已经被发送的命令。

## 回执及使用方式

在返回时，应按以下顺序输出[命令执行结果](command-results.md#execution)中的 `rubyExecution`：确切的顺序、包含可执行文件的参数向量、观察到的原生退出状态、数据清除结果，以及（如果存在的话）`examples.json` 中的 SHA-256、一个 NUL 字节，最后是 `session.json`。这两个输出必须是最新的数据。此回执所记录的是具体的字节内容，而非示例数据。

[评估](assessment.md) 需要以下信息：已完成的交付、记录在案的交付情况、观察到的输出结果及所携带的数据、与 RubyGems 中的名称相匹配的信息、被冻结的 Bundler 及其锁文件版本、实际使用的工具链、同一调用操作对应的未过滤会话记录，以及每个被选中的 ID。需要将匹配文件和代表性示例分别与计划内容进行对比分析。确保报告中的 ID、文件名、行号及描述内容与选择项一致，并确保两份报告以及整个测试过程中使用的 RSpec 版本完全相同。不得使用来自其他测试会话的验证依据，也不得出现相互矛盾的执行结果。钩子只能用来证明测试是否被执行，而无法证明某个断言的正确性。如果存在缺失、被跳过或描述模糊的观测结果，那么这些都无法作为有效的验证依据。
