# RSpec 的执行与结束流程

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ruby.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-016](../../03-requirements/zh-Hans/ruby.md#eng-016) 在内部使用 `eng execute ruby` 这一命令。请在可靠的、稳定的 Linux 检出目录中使用[作业驱动程序](../../../../../repo/docs/05-design/zh-Hans/ruby.md)来执行相关操作。切勿使用此方法来检查不可信的 gemspec 文件。评估和测试过程可以执行项目中的任意代码以及依赖项代码，但不会涉及任何部署凭证或私人数据。

## 一个执行指令

在完成原生准备与相关检测后，需将相同的 UTF-8 JSON 数据分别存储在新建的私有目录中的 `selection.json` 文件中，以及从项目目录的 `checkout-INVOCATION` 克隆分支中通过 stdin 输入。要求如下：

- `checkout`、`candidate`、`attempt` 以及一个全新的紧凑型 UUID `invocation`。需要使用实际的绝对克隆路径和具体的 Git 提交信息。
- 作业 CLI 的绝对 `tool` 路径以及 `assemblyHash` 值。在整个过程中应使用[相同的构建配置](execution.md#repository-checks)。
- 以根目录为参考点的 `project`、`projectHash`，相邻锁对应的 `lockHash`，以及处于活动状态的 `ruby` 和 `bundle`（绝对路径下的 `path`、`version`、`digest`）。这些摘要值实际上是整个文件字节的 SHA-256 哈希值，且所有这些哈希值都是小写形式。
- `rspec`（实际的 RSpec 3 版本）、用于成功干跑且无失败、挂起示例或外部错误的 `listing.json` 的 `listingHash`，以及有序的 `examples`：原生 `id`、相对于成员且以 `./tests/` 开头的 `file`、正数 `line`、叶级 `description` 和完整 `title`。使用整个非空的原生选择。不要选择单个 ID。

监督者检查输入内容，独占预留 `rspec.started` 资源，并使用原生 [考勤支持功能](../../../../../repo/tests/ci_rspec.rb) 运行整个测试套件；被拒绝的指令不提供测试结果；切勿重试任何可能已发出的指令。

## 执行回执的领取与使用

在调度协议中由调用方下发、执行端接收或拒绝的执行指令（order）返回时，[命令结果](command-results.md#execution) 中的 `rubyExecution` 应包含以下内容并按此顺序排列：可执行文件及其参数向量、观测到的原生退出状态、执行回执结果，以及（如存在）`examples.json` 的 SHA-256 值、一个 NUL 字节和 `session.json`；这两项输出必须是最新的。此执行回执标识的是数据字节，而非通过的测试用例。

[评估](assessment.md) 需要绑定的执行指令、被接纳的交付、观测到的出口与负载、RubyGems 中匹配的包名、已冻结的 Bundler 及其锁定版本、实际工具链、同一调用过程的未过滤会话以及每个被选中 ID 的唯一性。需分别将文件与代表性示例同计划及追溯进行比对。报告中的 ID、文件、行号及描述须与选取内容相符，且两份报告与会话中使用的 RSpec 版本必须一致。不得采用来自不同会话的见证或相互矛盾的执行结果。钩子可证明出席情况，却无法证明断言的强度。缺失、跳过或模糊的观测结果无法提供通过的见证。
