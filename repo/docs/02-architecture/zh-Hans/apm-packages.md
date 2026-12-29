# APM 包

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../apm-packages.md) · 简体中文机器译本，请以原文为准。

<a name="source-and-consumer"></a>

## 源端与使用方

每个 APM 组件都会从其所属包的 `apm.yml` 文件中获取自己的[组件 ID](../../01-governance/zh-Hans/component-classification.md#component-identity)。使用方会在自己的 `apm.yml` 文件中指定所需的依赖项及部署目标。根清单文件用于配置整个工作区，其中规定的组件名称及版本信息用于标识该使用方所需的具体组件。

每个独立的技能都是一个可以单独安装的[混合包](https://microsoft.github.io/apm/reference/package-types/#skill-bundle-skillmd-at-root)。请将 `SKILL.md` 文件放在 `src/<skill-name>/` 目录中，该文件应与 `apm.yml` 文件位于同一目录下。目录名称必须与相应的[技能名称](https://agentskills.io/specification#name-field)保持一致。APM 会部署整个混合包，包括其中的清单文件。建议将测试代码放在混合包之外，这样在修改测试代码时，使用方的锁定快照就不会受到影响。

| 技能 | 任务 | 验收案例 |
| --- | --- | --- |
| [开发行为规范](../../../../scopes/develop-behavior/src/develop-behavior/SKILL.md) | 出具保证书，并对其细化内容进行审核。 | [编写与交付](../../../../scopes/develop-behavior/docs/06-acceptance/zh-Hans/workflow.md) |
| [评审文档](../../../../scopes/review-docs/src/review-docs/SKILL.md) | 当前的指导原则、重复性的规则、出处说明以及相关证据 | [文档评审](../../../../scopes/review-docs/docs/06-acceptance/zh-Hans/review.md) |
| [评审验证](../../../../scopes/review-verification/src/review-verification/SKILL.md) | 缺失的使用方故障记录、覆盖范围变化以及过时的证据 | [验证评审](../../../../scopes/review-verification/docs/06-acceptance/zh-Hans/review.md) |
| [评审-ADR](../../../../scopes/review-adr/src/review-adr/SKILL.md) | 决策的作用域、备选方案、后果以及替代方案 | [ADR 评审](../../../../scopes/review-adr/docs/06-acceptance/zh-Hans/review.md) |

私有的[protect-inputs 包](../../../../scopes/protect-inputs/src/protect-inputs/apm.yml)为这个工作区提供了一个[钩子声明](../../../../scopes/protect-inputs/src/protect-inputs/.apm/hooks/originals.json)。该包中的命令会使用[mise 任务](../../../../mise.toml)在检出目录的根目录处运行现有的 Python 入口程序，即使在该目录下启动会话时也是如此。这个包需要使用该检出目录中的脚本及工具配置文件。

独立的[智能体完成包](../../../../scopes/agent-completion/docs/01-governance/zh-Hans/README.md)提供了[会话启动与终止事件](../../04-contracts/zh-Hans/agent-feedback.md)。该智能体完成包所包含的命令能够构建并运行已检出的 CLI，在支持相应宿主的系统中，还可以请求再次执行模型推理。在信任这些代码之前，请先对其进行评审，并注意其中设置的 30 秒超时机制。需要注意的是，该智能体完成包并不会执行验证作业，也不会替换原有的输入防护检查机制。

不同的包目录名称可以有效避免[本地依赖冲突](https://github.com/microsoft/apm/issues/6544)。APM 1.0.0 会拒绝将两个会安装到同一目录的本地依赖项进行合并。如果这两个路径的名称必须相同，可以在其中一个路径上设置 `alias`，并在完成安装后验证这两个技能的相关性。

| 输入内容 | 责任主体 | 需要修改的内容 |
| --- | --- | --- |
| [mise.toml](../../../../mise.toml) 与 [mise.lock](../../../../mise.lock) | 工具链 | APM CLI 版本 |
| [apm.yml](../../../../apm.yml) 与 [apm.lock.yaml](../../../../apm.lock.yaml) | 工作区 | 包的选择、目标及锁定内容 |
| 包文件 `apm.yml`、`SKILL.md` 或 `.apm/hooks/` | 组件编写 | 包元数据、技能行为或钩子注册信息 |

<a name="packaged-skill-commands"></a>

## 打包后的技能命令

市场插件可以允许技能的使用者执行 Python 命令。只需将这些文件直接放置在 `<owner>/src/<bundle>/skills/<skill>/scripts/` 目录中，即可与该技能的 `SKILL.md` 文件放在同一位置。请将 `plugin.json` 和 `apm.yml` 文件保存在打包包的根目录下。这些脚本属于普通文件和目录，因此可以直接包含在打包包中。在更新锁定设置时，请检查所有已部署的文件列表：即使这些文件在 `includes` 文件中没有被单独列出，marketplace 插件仍可能将其他文件部署到技能目录中。请将仅用于测试的帮助文件放在包的外部，切勿将这些文件放入仓库目录中，也不应在测试、验证或其他自动化相关目录中使用这些文件目录。

[脚本钩子](../../../scripts/policy.py)能够识别布局结构，并拒绝同一命令存在多个竞争性来源；它不会验证清单的内容。而[安装测试](../../../tests/test_apm.py)则要求在完成冻结安装后，每个命令所对应的部署文件必须与 `.agents/skills/<skill>/scripts/` 目录下的文件相匹配。请确认该命令确实是为技能的使用方服务的，而非用于仓库自动化操作。Shell 脚本以及插件级别的脚本目录也不例外。

<a name="install-and-update"></a>

## 安装并更新

在[安装完这些工具](../../01-governance/zh-Hans/overview.md#local-checks)后，从仓库根目录运行 `mise exec -- apm install --frozen` 命令。这些[目标配置文件](https://microsoft.github.io/apm/reference/targets-matrix/)的路径为 `.agents/skills/<name>/`。请将生成的部署文件保存在 Git 仓库之外。

<a name="agent-setup"></a>

### 智能体设置

信任检出目录前，检查钩子命令、mise 任务以及[写入检查](../../01-governance/zh-Hans/repository-checks.md#agent-write-checks)。

**在启用生命周期钩子之前，请先执行[具有相同配置的预检](../../04-contracts/zh-Hans/agent-feedback.md#preflight)操作。** 被冻结的 APM 安装环境不会自动准备 CLI 环境；特别是，即使相关包已经缓存，执行冷启动式的 NuGet 包下载操作也可能导致事件超时问题。

| CLI | 如何检查本地环境配置 |
| --- | --- |
| [Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | 从受信任的仓库根目录开始查找。检查 `/env` 目录中是否存在 `.github/hooks/protect-inputs-originals.json` 和 `.github/hooks/agent-completion-feedback.json` 文件。如果只信任某个子目录，那么就可以忽略仓库中的钩子配置。 |
| [Codex CLI](https://developers.openai.com/codex/hooks/) | 在可信项目中打开 `/hooks` 文件，对 `.codex/hooks.json` 中的条目进行评审并确认其可靠性。当这些条目的定义发生变更时，需重复这一流程。 |
| [Antigravity CLI](https://antigravity.google/docs/hooks/) | 检查 `.agents/hooks.json` 文件中的 `apm` 组件组，查找 `edit_file`、`write_file`、`run_command` 命令，以及独立的 `SessionStart` 和 `Stop` 命令。 |
| [Pi CLI](https://docs.pi.dev/latest/skills) | 请使用这些共享的技能、仓库说明以及人工指南来查看[智能体状态](../../../../scopes/eng/docs/04-contracts/zh-Hans/completion.md)。这些资源并不提供任何 Pi[工具扩展功能](https://docs.pi.dev/latest/extensions)。 |

### 修改软件包

如果 APM 显示“没有可信任的本地部署基线”，请将受影响的部署版本与其源代码进行比较。将此部署目录暂时隔离起来，重新尝试执行冻结安装操作，并在删除备份之前确保所有本地修改都已得到正确处理。

编辑源代码包。在临时创建的检出目录中应用这些修改后，重新获取共享锁。仅针对“apm install --no-frozen”命令，将 `CI=1` 设置为 `apm install --no-frozen`（在 Linux 系统中，执行 `mise exec -- env CI=1 apm install --no-frozen`）。这样就可以防止[APM 1.0.0](https://github.com/microsoft/apm/blob/0bed940a8fc4319254c7b32b29ef09de7eed03cc/src/apm_cli/install/harness_overlay.py#L564-L590)自动添加额外的目标。否则，即使文件的字节内容没有发生变化，该版本也可能会生成一些被系统忽略的文件，或者改变某个共享技能所记录的目标设置。

请审核锁文件中的差异内容，包括目标路径和责任主体信息，然后运行 `mise exec -- apm audit --ci` 命令。接下来，请将源代码与锁文件一起提交。在修改某个软件包或升级 APM 时，需要运行 `mise exec -- uv run --locked pytest -m apm` 命令。该命令会对比[工作区部署版本](../../../tests/test_apm.py)与其对应的源代码，并激活[第二个使用方](../../../../scopes/review-adr/tests/test_install.py)进行验证。

<a name="second-workspace"></a>

## 第二个工作区

请在使用方处检出所需的生产者修订版本。在使用方代码中，可以使用诸如 `../producer/scopes/review-adr/src/review-adr` 这样的[本地依赖路径](https://microsoft.github.io/apm/producer/test-packages/)来引用该修订版本。APM 会锁定包的内容，因此即使重新应用这种锁定机制，仍然需要在指定的路径处进行检出目录操作。

对于使用 SHA-256 这种 Git 对象 ID 的生产者，应使用 `path`。APM 1.0.0 明确拒绝接受来自此类仓库的 Git 子目录依赖关系，无论是针对分支还是完整的提交 ID 都是如此。在升级后如果想要直接通过 Git 进行安装，需要再次执行上述操作，并使用 [本地镜像探测工具](https://github.com/microsoft/apm/issues/6503) 和 SHA-1 这些参数。

## 来源

- **依据** 关于作者所拥有的技能及其使用方的相关内容，可参考[工具选择——第三轮](../../01-governance/zh-Hans/sources/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3)；而关于注册的相关信息，请参阅[ADR-0009](adr/0009-distinguish-groups-components-and-projects.md)。
- **智能体关于 2026-12-15 布局评审的总结。** 维护者批准为这两项评审技能使用 HYBRID 包，这些包将保留原有的包标识，并拥有独立的测试目录。
- **2026-12-16 工具评审总结——智能体视角。** 维护者将 Copilot CLI 和 Codex CLI 列为优先开发对象，同时对 agy 和 Pi 也提供了支持。
- **参考** [APM 的 Copilot 匹配器支持](https://github.com/microsoft/apm/pull/6534)。该声明中使用的工具名称均为通用名称，因此这些过滤器在部署后依然能够正常使用。
- **参考** APM [清单模式](https://microsoft.github.io/apm/reference/manifest-schema/)和[安装行为](https://microsoft.github.io/apm/reference/cli/install/)。
