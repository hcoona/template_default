# 从本检出目录启动 eng

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../bootstrap.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

对于 [PLATFORM-002](../../03-requirements/zh-Hans/engineering-platform.md#platform-002)，请使用受信任且稳定的 Git 工作树，并搭配所选工具链。运行启动器将执行读取器项目的构建逻辑。此处并非用于检查他人检出目录的沙箱环境。任务与 CI 驱动的构建器使用 [受控构建环境](../../05-design/zh-Hans/bootstrap.md#direct-build-environment)。任意 Shell 变量均不得隐式视为构建选项。请在调用方环境中运行所选 CLI。

```sh
mise run --quiet --raw eng -- context scopes/eng/src/Program.cs
mise run --quiet --raw eng -- verify layout
```

从根目录运行，或使用相对于调用目录的路径执行。该任务使用现有的 [脚本入口](../../../scripts/__main__.py)。其前导的 `--` 将剩余参数传递给一个固定的可执行文件，该符号本身并非命令名称。即便是帮助信息、未知单词、选项或第二个 `--`，均属于 [eng](../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md) 的范畴。主机不得解析结果，也不得决定是否接受检查。

| 条件 | 可观察行为 |
| --- | --- |
| 无需安装或存在可用的本地记录 | 私下构建显式项目。有效的项目总表或已安装的工具均非先决条件。 |
| 存在匹配记录 | 使用前验证其文件。切勿编译或安装。应选择调用方的工作树，而非生成方的工作树。 |
| 构建输入超出了支持配置文件的范围 | 仅为此次调用使用全新的直接构建。任何先前的选择均不得作为复用的理由。 |
| 现有记录已损坏、准备工作失败或可执行文件无法启动 | 在标准错误输出中诊断并失败。不得来自早期工具的回答、重试或安装。 |
| 命令已运行 | 将标准输出、标准错误及正常退出码（含带有发现项的非零退出码）全部转发。主机消息仅发送至标准错误。切勿缓存命令响应。 |

一个 [已知安装](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#repository-checks) 仍可直接调用。该任务不会从其路径或版本推断已安装构建的身份。CI 从精确候选项中选择并保留其 [私有交接](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#one-job-build) 独立。无论是快速的 Git 钩子还是原始输入守卫调用，均不会调用此任务。[生命周期包](agent-feedback.md) 在显式信任的检出目录中于会话开始和回合结束时使用它。这些并非预提交或预写入检查。

参见[选择集](../../05-design/zh-Hans/bootstrap.md)、[诊断与恢复](../../07-operations/zh-Hans/bootstrap.md)及[验收](../../06-acceptance/zh-Hans/engineering-platform.md#platform-002)。
