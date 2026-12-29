# template_default

> [中文目录](index.md) · [原文](../../../../README.md) · 简体中文机器译本，请以原文为准。

适用于包含独立组件和共享需求的仓库模板。

运行 `mise run docs` 即可构建[中英文文档网站](../../04-contracts/zh-Hans/documentation-site.md)。

## 概述

从人提出的需求和约束出发，逐步细化为契约、行为模型（如 TLA+ 规范）和实现设计。在测试、验收和维护的各个阶段跟踪每一项保证。

## 核心理念

对于任何一条规则，评审者都应该能够查到[是谁提出这条规则的](traceability.md#a-mixed-conversation)，[为什么它会被采纳](../../02-architecture/zh-Hans/adr/README.md)，以及[是哪个修订版本经过了验证](traceability.md#following-a-change)。

## 仓库设计

每个[组件](component-classification.md)都对自己的需求和支持承诺负责，可以使用多个项目来构建和测试。组件组可以负责多个组件共用的测试。请在 [repo/repoCatalog.pkl](../../../repoCatalog.pkl) 中为每个责任主体[注册所属项目](../../02-architecture/zh-Hans/repository-layout.md#registration)。仓库资产放在 `repo/` 下，独立的子作用域放在父作用域的 [scopes/ 目录](../../02-architecture/zh-Hans/repository-layout.md#physical-layout) 下。可通过[文档指南](README.md)查阅设计所依据的原始输入、现行规则和决策。

## 创建新仓库

应从已知的提交版本开始操作，而不是从工作目录的副本开始。例如，可以从这个模板出发，将已提交的文件导出到检出目录之外的新归档文件中。

```sh
git archive -o ../template.tar HEAD -- . ':(exclude,glob)**/docs/00-human-input/**'
```

将归档解压到空的检出目录。模板的原始输入保留在上游仓库。继承的引用要指向准确的源提交，保留文件名、章节锚点和作者信息。在 README 中设置仓库名，在 `apm.yml` 中设置使用方名称。复用前请检查适用的许可证。运行下文中的文件和提交检查，并在添加首个项目前提交已评审的基线。依赖特定版本的检查（包括 pytest 套件中的规划测试）需要已有的 `HEAD`。

<a name="local-checks"></a>

## 本地检查

在仓库根目录下，确认配置无误后，在已安装 [mise](https://mise.jdx.dev/) 的环境下运行这些命令。

```sh
mise trust mise.toml
mise install --locked apm dotnet hk hugo pkl python shfmt uv
mise exec -- uv sync --locked
mise exec -- hk check --all
```

在独立的克隆环境中，可以使用 `mise exec -- hk install --mise` 命令来安装提交钩子。关联的工作树通常会共享同一个钩子目录。首先，请检查 `git rev-parse --git-path hooks` 的输出结果以及任何与 `core.hooksPath` 相关的设置。切勿替换其他检出目录中的钩子配置。若要在不安装这些检查工具的情况下运行检测，可以对已选中的所有文件使用 `mise exec -- hk run pre-commit` 命令，而对于待提交的提交信息，则可以使用 `mise exec -- hk run commit-msg <file>` 命令。有关覆盖范围以及仍需进行评审的部分，请参阅[仓库检查工具](repository-checks.md)。

若要在不安装任何包的情况下使用[检出目录的 eng CLI](../../04-contracts/zh-Hans/bootstrap.md)，可以运行 `mise run --quiet --raw eng -- context scopes/eng/src/Program.cs` 或 `mise run --quiet --raw eng -- verify layout` 命令。请使用可靠的检出目录：即使目录清单无效，该任务仍能够构建其对应的 CLI。

要使用[仓库命令](repository-checks.md#repository-scripts)，请执行 `mise exec -- uv run --locked -m repo.scripts --help`。若要运行与脚本、[目录清单和 CLI](../../06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository)、[组件布局](../../06-acceptance/zh-Hans/verification/component-layout.md)以及 APM 测试相关的操作，请执行 `mise exec -- uv run --locked pytest -m "not tlc"`。为使 `mise exec -- uv run --locked pytest` 能够包含模型检查功能，需先安装[TLC 工具](../../06-acceptance/zh-Hans/verification/README.md)。对于 CI 提供的完整 Python 测试套件，包括[独立测试套件](../../06-acceptance/zh-Hans/tests/README.md#isolated-python-projects)，请使用 `mise exec -- uv run --locked -m repo.scripts test-python` 命令进行检测。而[原生 .NET 测试套件](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites)则需要单独运行 `mise exec -- uv run --locked -m repo.scripts test-dotnet` 命令。[PR 工作流程](../../../../.github/workflows/ci.yml)会在 Linux 环境下，针对合并后的代码检出目录执行[综合检测](../../05-design/zh-Hans/ci.md)操作。

## 智能体设置

在完成[本地配置](#local-checks)后，从仓库根目录运行 `mise exec -- apm install --frozen` 命令。在启用[原始输入保护功能](repository-checks.md#agent-write-checks)之前，先[评审并配置相应的钩子](../../02-architecture/zh-Hans/apm-packages.md#agent-setup)以保障 CLI 的安全性。然后通过[`$develop-behavior`](../../../../scopes/develop-behavior/docs/01-governance/zh-Hans/README.md)命令开始行为变更的测试过程。具体操作可参考[ENG-001 文档中关于 C# 命令的示例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#guidance-oracle)。对于需要被信任的检出目录操作，可以使用[追踪命令](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)来确保相关义务得到履行。而已声明或经过验证的链接，并不能说明相应的测试已经通过。

在宣布完成之前，请使用约定的基础提交版本运行 `mise run --quiet --raw eng -- agent status --base REV` 命令。[状态信息](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)会显示尚未处理的证据和需要人工完成的工作。可选的[会话启动与终止事件](../../04-contracts/zh-Hans/agent-feedback.md)可用于构建检出目录 CLI 并请求后续处理。该命令及对应的智能体都不会直接批准任何变更。

可以使用 `$review-docs` 来检查读者是否能够遵循当前的指导原则，而使用 `$review-adr` 来分析某个架构决策及其所涉及的权衡因素。对于某项变更所涉及的保证内容及覆盖范围，应通过 [`$review-verification`](../../../../scopes/review-verification/docs/01-governance/zh-Hans/README.md) 进行独立评审。首先应进行[本地评审及完成情况检查](repository-checks.md#feedback-during-development)。

## 工程命令行工具

可以使用[eng](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)来查询路径的责任主体及相关指导信息，或[验证目录清单](../../02-architecture/zh-Hans/repository-layout.md#checking-the-catalog)。使用 `eng verify layout` 命令可以检查文件的位置信息及其注册状态。若需查找与某文件相关的封装指南、已通过的决策或相关义务，或查看所有责任主体信息，可使用以下命令：

```sh
mise run --quiet --raw eng -- trace repo/tests/test_apm.py
mise run --quiet --raw eng -- verify trace
```

要在可信任的检出目录中评审某次提交所引入的变更，请执行以下操作：

```sh
mise run --quiet --raw eng -- impact --base HEAD
mise run --quiet --raw eng -- plan --base HEAD
```

[影响分析](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)说明潜在的关联，无法证明实际使用情况。即使变更为空，计划也会要求执行**完整**验证。生成计划本身不会运行测试。如果缺少兼容的基准快照，就无法确定先前的归属关系。

追溯和规划操作会运行检出目录中的 Python 声明读取器，需要有效的工作区。可用 `context` 在本地排查并修复问题。参阅[构建与安装](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md)和[测试](../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)。
