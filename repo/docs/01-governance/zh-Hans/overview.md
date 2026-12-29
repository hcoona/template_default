# template_default

> [中文目录](index.md) · [原文](../../../../README.md) · [术语表](glossary.md) · 简体中文机器译本，请以原文为准。

具有独立组件和共享需求的仓库模板。

使用 `mise run docs` 构建 [双语文档网站](../../04-contracts/zh-Hans/documentation-site.md)。

## 概述

从人类需求与约束出发，细化为契约、行为模型（如 TLA+ 规范）及实现设计，通过测试、验收和维护追溯每一项保证。

## 核心要点

任何规则，评审者应能查询 [提出者](traceability.md#a-mixed-conversation)、[采纳原因](../../02-architecture/zh-Hans/adr/README.md) 及 [验证修订版](traceability.md#following-a-change)。

## 仓库设计

[组件](component-classification.md) 负责其需求与支持承诺。可使用多个项目构建并测试它们。组件组可负责多个组件共享的测试。[注册每个项目](../../02-architecture/zh-Hans/repository-layout.md#registration) 及其责任主体至 [repo/repoCatalog.pkl](../../../repoCatalog.pkl)。将仓库资产置于 `repo/` 下，独立子项置于父组件的 [scopes/ 槽位](../../02-architecture/zh-Hans/repository-layout.md#physical-layout)。使用 [文档指南](README.md) 查找设计背后的原始输入、当前规则与决策。

## 开始一个新的仓库

从已知提交开始，而非工作目录副本。例如，从此模板导出已提交文件，生成检出目录外的新归档：

```sh
git archive -o ../template.tar HEAD -- . ':(exclude,glob)**/docs/00-human-input/**'
```

提取到空检出目录。保留模板原始输入：继承引用指向确切源提交，保留文件名、片段和作者。在 README 设置仓库名称，在 `apm.yml` 设置消费者名称。复用前检查适用许可证。运行下方文件检查和提交检查，添加首个项目前提交经评审基线。依赖修订版的检查（含 pytest 测试套件中的规划测试）需要现有 `HEAD`。

<a name="local-checks"></a>

## 本地检查

从仓库根目录评审配置，使用已安装 [mise](https://mise.jdx.dev/) 运行以下命令：

```sh
mise trust mise.toml
mise install --locked apm dotnet hk hugo pkl python shfmt uv
mise exec -- uv sync --locked
mise exec -- hk check --all
```

在专用克隆中，使用 `mise exec -- hk install --mise` 安装提交钩子。关联工作树通常共享钩子目录。先检查 `git rev-parse --git-path hooks` 和 `core.hooksPath` 设置。切勿替换其他检出的钩子。若不安装钩子运行检查，对完全暂存选区使用 `mise exec -- hk run pre-commit`，对提议消息使用 `mise exec -- hk run commit-msg <file>`。查看 [仓库检查](repository-checks.md) 了解覆盖范围和待评审部分。

要使用 [检出目录的工程 CLI](../../04-contracts/zh-Hans/bootstrap.md) 且不安装包，运行 `mise run --quiet --raw eng -- context scopes/eng/src/Program.cs` 或 `mise run --quiet --raw eng -- verify layout`。使用可信的检出目录：即使项目总表无效，任务也能构建 CLI。

使用 `mise exec -- uv run --locked -m repo.scripts --help` 执行 [仓库命令](repository-checks.md#repository-scripts)。运行 `mise exec -- uv run --locked pytest -m "not tlc"` 测试脚本、[项目总表与 CLI](../../06-acceptance/zh-Hans/verification/catalog/README.md#checking-the-current-repository)、[组件布局](../../06-acceptance/zh-Hans/verification/component-layout.md) 及 APM。安装 [TLC 工具](../../06-acceptance/zh-Hans/verification/README.md) 并通过 `mise exec -- uv run --locked pytest` 包含模型检查。执行包含 [独立测试套件](../../06-acceptance/zh-Hans/tests/README.md#isolated-python-projects) 的完整 Python 选择，使用 `mise exec -- uv run --locked -m repo.scripts test-python`；单独运行 [原生 .NET 测试套件](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites) 使用 `mise exec -- uv run --locked -m repo.scripts test-dotnet`。[PR 工作流](../../../../.github/workflows/ci.yml) 在 Linux 合并检出目录上执行 [综合检查](../../05-design/zh-Hans/ci.md)。

## 智能体配置

在完成 [本地配置](#local-checks) 后，从仓库根目录运行 `mise exec -- apm install --frozen` 命令。在依赖 [原始输入保护](repository-checks.md#agent-write-checks) 之前，先 [评审并启用钩子](../../02-architecture/zh-Hans/apm-packages.md#agent-setup) 以适配您的 CLI。要启动行为变更，请使用 [`$develop-behavior`](../../../../scopes/develop-behavior/docs/01-governance/zh-Hans/README.md) 命令，并参考 [ENG-001 中提供的 C# 命令示例](../../../../scopes/eng/docs/06-acceptance/zh-Hans/verification/README.md#guidance-oracle)。对于可信的检出目录，可使用 [追溯命令](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md) 来追溯义务的履行情况。仅声明或验证链接并不等同于测试通过。

声明完成前，运行 `mise run --quiet --raw eng -- agent status --base REV` 命令，指定约定的基准提交。[状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md) 显示待处理证据及需人工完成的工作。可选的 [会话与终止事件](../../04-contracts/zh-Hans/agent-feedback.md) 可构建检出目录 CLI 并请求后续轮次。命令或钩子均不批准变更。

使用 `$review-docs` 检查读者能否遵循当前指南，使用 `$review-adr` 审查架构决策及其权衡。使用 [`$review-verification`](../../../../scopes/review-verification/docs/01-governance/zh-Hans/README.md) 独立评审变更的保证与覆盖范围。首先进行 [本地评审与完成检查](repository-checks.md#feedback-during-development)。

## 工程 CLI

使用 [eng](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md) 查找路径的责任主体及相关指导，或 [验证项目总表](../../02-architecture/zh-Hans/repository-layout.md#checking-the-catalog)。运行 `eng verify layout` 检查位置及注册状态。查找包含某文件的配套指南、已接受决策及义务，或检查所有责任主体，请使用：

```sh
mise run --quiet --raw eng -- trace repo/tests/test_apm.py
mise run --quiet --raw eng -- verify trace
```

评审可信任检出目录中提交的变更：

```sh
mise run --quiet --raw eng -- impact --base HEAD
mise run --quiet --raw eng -- plan --base HEAD
```

[影响分析](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md) 说明潜在关系，而非消耗证明。计划要求即使针对空变更也需进行**全面**验证，且不执行测试。若无兼容基线快照，原有归属关系保持未知。

追溯与规划操作会调用检出目录中的 Python 声明解析器，并需要有效的工作区；本地修复请使用 `context`。详见 [构建与安装](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md) 及 [测试](../../../../scopes/eng/docs/06-acceptance/zh-Hans/tests/README.md)。
