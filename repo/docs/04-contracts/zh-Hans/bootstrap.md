# 从当前检出目录启动 eng

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../bootstrap.md) · 简体中文机器译本，请以原文为准。

对于[PLATFORM-002](../../03-requirements/zh-Hans/engineering-platform.md#platform-002)，应使用与所选工具链相匹配的、可靠且稳定的 Git 工作树。运行启动程序即可执行读取器项目的构建逻辑。该环境并非用于检测第三方检出目录的沙箱环境。任务执行及 CI 直接使用的构建环境均为[受控构建环境](../../05-design/zh-Hans/bootstrap.md#direct-build-environment)；任意 shell 变量均不能被自动视为构建选项。请在调用方的环境中运行所选 CLI 工具。

```sh
mise run --quiet --raw eng -- context scopes/eng/src/Program.cs
mise run --quiet --raw eng -- verify layout
```

可以从根目录运行该命令，或者使用相对于调用目录的路径来执行它。该任务会使用现有的[脚本入口点](../../../scripts/__main__.py)来运行；前面的 `--` 符号会将剩余的参数传递给一个固定的可执行文件。这个符号本身并不是一个命令名称。无论是帮助信息、未知词汇、选项，还是第二个 `--` 符号，都属于[eng](../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md)的范畴。宿主不应尝试解析执行结果，也不应自行决定是否接受检查结果。

| 条件 | 可观察的行为 |
| --- | --- |
| 无需进行任何安装，也不存在可供使用的本地记录。 | 私下构建该项目即可。既不需要有效的目录清单，也不需要安装任何工具。 |
| 存在匹配记录。 | 在使用之前，请先验证其中的文件。切勿进行编译或安装操作。应选择调用方的工作树，而非生成方的工作树。 |
| 该构建过程使用了不受支持配置文件中规定的输入参数。 | 仅针对此次调用使用新的直接构建结果。任何先前的选择都不应成为重复使用该构建结果的理由。 |
| 现有的记录已损坏，准备工作失败，或者可执行文件无法启动。 | 在标准错误上输出诊断信息并导致程序失败。如果之前的工具没有返回任何响应，应重新尝试或重新进行安装操作。 |
| 该命令已执行完毕。 | 将标准输出、标准错误以及正常的退出码（包括带有错误信息的非零退出码）全部转发出去。宿主发出的消息仅会被记录到标准错误中。切勿缓存命令的执行结果。 |

[已知的安装方式](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks)仍然可以直接被调用。该任务并不会根据路径或版本来推断已安装的构建版本的身份。CI 会从具体的候选版本中选择合适的那个进行构建，并将其[内部交接](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#one-job-build)版本单独保存起来。无论是快速的 Git 钩子，还是原始输入防护检查，都不会触发这个任务。[lifecycle 包](agent-feedback.md)在会话开始和结束时，会在明确受信任的检出目录中执行相应的检查。这些检查并非预提交检查，也不属于预写入检查。

请参阅[选择方案](../../05-design/zh-Hans/bootstrap.md)、[诊断与恢复方法](../../07-operations/zh-Hans/bootstrap.md)以及[验收流程](../../06-acceptance/zh-Hans/engineering-platform.md#platform-002)。
