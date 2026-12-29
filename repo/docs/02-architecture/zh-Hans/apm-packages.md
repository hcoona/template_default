# APM 包

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../apm-packages.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

<a name="source-and-consumer"></a>

## 发送方与消费者

每个 APM 组件从其所属包的 `apm.yml` 文件中获取 [组件 ID](../../01-governance/zh-Hans/component-classification.md#component-identity)。消费该组件的工作区会在自身的 `apm.yml` 文件中指定依赖项及部署目标。根声明文件用于配置该工作区，其中规定的名称和版本描述了消费者。

每个独立的技能都是一个可单独安装的 [混合交付包](https://microsoft.github.io/apm/reference/package-types/#skill-bundle-skillmd-at-root)。在 `src/<skill-name>/` 目录下，将 `SKILL.md` 与 `apm.yml` 并列放置。目录名称必须与 [技能名称](https://agentskills.io/specification#name-field) 一致。APM 会部署整个交付包（包括其声明文件）。请将测试代码置于交付包之外，以确保对测试的修改不会破坏消费者端已锁定的快照。

| 技能 | 任务 | 验收用例 |
| --- | --- | --- |
| [行为开发](../../../../scopes/develop-behavior/src/develop-behavior/SKILL.md) | 编写保证并检查其精化 | [编写与交付](../../../../scopes/develop-behavior/docs/06-acceptance/zh-Hans/workflow.md) |
| [评审文档](../../../../scopes/review-docs/src/review-docs/SKILL.md) | 现行指导、重复规则、责任归属及证据 | [文档评审](../../../../scopes/review-docs/docs/06-acceptance/zh-Hans/review.md) |
| [评审验证](../../../../scopes/review-verification/src/review-verification/SKILL.md) | 缺失的消费者故障、覆盖范围损失及过时的证据 | [验证评审](../../../../scopes/review-verification/docs/06-acceptance/zh-Hans/review.md) |
| [评审-adr](../../../../scopes/review-adr/src/review-adr/SKILL.md) | 决策作用域、备选方案、后果及替代方案 | [ADR 评审](../../../../scopes/review-adr/docs/06-acceptance/zh-Hans/review.md) |

私有的[protect-inputs 包](../../../../scopes/protect-inputs/src/protect-inputs/apm.yml)为该工作区提供了一个[钩子声明](../../../../scopes/protect-inputs/src/protect-inputs/.apm/hooks/originals.json)。该包通过[mise 任务](../../../../mise.toml)在检出目录的根目录处执行现有的 Python 入口脚本，无论会话是在该目录的下方启动的还是其他位置启动的。该包需要使用该检出目录中的脚本及工具配置文件才能正常运行。

独立的 [agent-completion 包](../../../../scopes/agent-completion/docs/01-governance/zh-Hans/README.md) 提供 [会话与停止事件](../../04-contracts/zh-Hans/agent-feedback.md)。其命令可构建并运行检出后的 CLI，并在受支持的主机上请求额外的模型轮次。在信任该代码前，请审查其代码及 30 秒超时机制。该包不运行验证作业，也不替代原始输入防护。

不同的包目录名称可避免 [本地依赖冲突](https://github.com/microsoft/apm/issues/6544)。APM 1.0.0 会拒绝安装至同一目录的两个本地依赖项。若两条路径必须以相同名称结尾，请在其中一条上设置 `alias`，并在执行冻结安装后验证两项技能。

| 输入 | 责任主体 | 变更内容 |
| --- | --- | --- |
| [mise.toml](../../../../mise.toml) 与 [mise.lock](../../../../mise.lock) | 工具链 | APM CLI 版本 |
| [apm.yml](../../../../apm.yml)与[apm.lock.yaml](../../../../apm.lock.yaml) | 工作区 | 包的选择集、目标及锁定内容 |
| 包 `apm.yml`、`SKILL.md` 或 `.apm/hooks/` | 组件编写 | 包元数据、技能行为或钩子注册信息 |

<a name="packaged-skill-commands"></a>

## 打包后的技能命令

市场插件可以包含由技能用户调用的 Python 命令。请将这些文件直接放置在 `<owner>/src/<bundle>/skills/<skill>/scripts/` 目录中，与技能的 `SKILL.md` 文件并列存放。确保 `plugin.json` 和 `apm.yml` 位于交付包的根目录。使用常规的文件和目录结构，并将脚本包含在包中。更新锁定配置时，请检查完整的已部署文件列表：即使这些文件未在 `includes` 中单独命名，市场插件仍可将额外文件部署到技能目录。请将仅用于测试的辅助工具保留在交付包之外，切勿在这些目录中放置仓库检查文件，也不应在测试、验证或其他自动化根目录下使用这些目录。

[脚本钩子](../../../scripts/policy.py)会识别该布局并拒绝针对同一命令的竞争性来源，但它不验证声明文件的内容。[安装测试](../../../tests/test_apm.py)要求在执行冻结安装后，每个命令必须与其在 `.agents/skills/<skill>/scripts/` 下被忽略的部署内容相匹配。请评审这些命令是否服务于技能的消费者，而非仓库自动化。Shell 脚本和插件级脚本目录不适用此例外。

<a name="install-and-update"></a>

## 安装与更新

在 [安装完这些工具](../../01-governance/zh-Hans/overview.md#local-checks) 后，从仓库根目录运行 `mise exec -- apm install --frozen`。[目标](https://microsoft.github.io/apm/reference/targets-matrix/) 共享 `.agents/skills/<name>/` 目录。请将生成的部署文件保留在 Git 之外。

<a name="agent-setup"></a>

### 智能体配置

在信任检出目录之前，请评审钩子命令、Mise 任务以及 [编写检查](../../01-governance/zh-Hans/repository-checks.md#agent-write-checks)。

**在启用生命周期钩子之前**，请遵循 [相同配置的预检](../../04-contracts/zh-Hans/agent-feedback.md#preflight)。已冻结的 APM 安装不会配置 CLI。特别是，即使已缓存包，冷 NuGet 还原也可能超过事件超时时间。

| CLI | 如何检查本地设置 |
| --- | --- |
| [Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | 从受信任的仓库根目录开始。检查 `/env` 中的 `.github/hooks/protect-inputs-originals.json` 和 `.github/hooks/agent-completion-feedback.json`。仅信任子目录可能会跳过仓库钩子。 |
| [Codex CLI](https://developers.openai.com/codex/hooks/) | 在受信任的项目中打开 `/hooks`，以评审并确认来自 `.codex/hooks.json` 的条目。当定义变更时请重复此操作。 |
| [Antigravity CLI](https://antigravity.google/docs/hooks/) | 检查 `.agents/hooks.json` 中的 `apm` 组件组，确认是否包含 `edit_file`、`write_file`、`run_command` 以及独立的 `SessionStart` 和 `Stop` 命令。 |
| [Pi CLI](https://docs.pi.dev/latest/skills) | 使用共享技能、仓库说明及手册中的 [智能体状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)。这些包不提供任何 Pi [工具扩展](https://docs.pi.dev/latest/extensions)。 |

### 修改包

若 APM 报告“无可信本地部署基线”，请对比受影响部署与其源文件。将该部署目录移至一旁，重试冻结安装，并在丢弃备份前合并所有本地修改。

编辑源包。在临时检出目录中，基于这些修改重新生成共享锁文件。仅针对 `apm install --no-frozen` 命令设置 `CI=1`（在 Linux 上，执行 `mise exec -- env CI=1 apm install --no-frozen`）。此举可防止 [APM 1.0.0](https://github.com/microsoft/apm/blob/0bed940a8fc4319254c7b32b29ef09de7eed03cc/src/apm_cli/install/harness_overlay.py#L564-L590) 自动添加个人目标；否则，即使字节内容未变，也可能生成额外的被忽略文件或更改共享技能的目标记录。

评审锁文件差异，包括目标路径和责任主体，并运行 `mise exec -- apm audit --ci`。将源文件与锁文件一同提交。修改包或升级 APM 时，需运行 `mise exec -- uv run --locked pytest -m apm`。该命令会校验 [工作区部署](../../../tests/test_apm.py) 与其源文件的一致性，并测试 [第二个消费者](../../../../scopes/review-adr/tests/test_install.py)。

<a name="second-workspace"></a>

## 第二个工作区

请检出所需的 producer 修订版，并将其与 consumer 置于同一工作区；在 consumer 中，可使用类似 `../producer/scopes/review-adr/src/review-adr` 的 [本地依赖](https://microsoft.github.io/apm/producer/test-packages/) 来引用该包。APM 会锁定包内容；重新应用该锁时，仍需从声明的路径检出目录。

对于使用 SHA-256 Git 对象 ID 的 producer，请使用 `path`。APM 1.0.0 明确拒绝来自此类仓库的 Git 子目录依赖，无论是分支还是完整提交 ID。此前使用 SHA-1 时 [本地镜像探测](https://github.com/microsoft/apm/issues/6503) 已通过；升级后若需依赖直接 Git 安装，请先重复该探测。

## 资料来源

- **依据** [工具选择，第三轮](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) 涵盖技能及其消费者，[ADR-0009](adr/0009-distinguish-groups-components-and-projects.md) 涵盖注册。
- **2026-12-15 布局评审的智能体总结。** 维护者批准针对两种评审技能使用 HYBRID bundle，保留其现有包标识并配置独立的测试目录。
- **2026-12-16 工具评审的智能体总结。** 维护者优先支持 Copilot CLI 和 Codex CLI，其次支持 agy 和 Pi。
- **参考** [APM 的 Copilot 匹配器支持](https://github.com/microsoft/apm/pull/6534)。声明使用纯工具名称，以确保过滤器在部署后依然有效。
- **参考** APM 的 [manifest 架构](https://microsoft.github.io/apm/reference/manifest-schema/) 及 [安装行为](https://microsoft.github.io/apm/reference/cli/install/)。
