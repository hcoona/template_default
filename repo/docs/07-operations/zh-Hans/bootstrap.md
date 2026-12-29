# 诊断检出目录的启动过程

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../bootstrap.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

在完成[本地配置](../../01-governance/zh-Hans/overview.md#local-checks)后，在一个可信的工作树中执行该[任务](../../04-contracts/zh-Hans/bootstrap.md)。需在其环境中设置 `ENG_BOOTSTRAP_TRACE=1`，以便为选定的汇编路径生成诊断信息，并在标准错误输出中为每个构建文件记录一条 SHA-256 值。检查时应使用任务执行时的路径，而非构建日志中的临时路径。即使 CLI 命令返回非零退出码，也不意味着需要运行其他版本；例如，可以通过 [命令诊断信息](../../../../scopes/eng/docs/04-contracts/zh-Hans/command-results.md) 来修复损坏的项目总表。

如果没有任何可执行文件启动，请检查 Git、调用目录、所选 SDK、锁定的恢复操作以及构建输出。[显式构建](../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md#building-on-demand) 将构建过程与本地重用隔离。切勿通过运行 PATH 上的工具来修复失败的构建。

对于受损的本地状态，请保留诊断信息、受影响的记录及文件以供比对。停止并发使用后，仅删除受影响的输入目录，并以新请求重试。该任务将构建产物存储于用户绝对路径下的 `eng/<repository>/<input>/` 目录中，具体位置取决于 `XDG_CACHE_HOME`、`LOCALAPPDATA` 或 `~/.cache`。仓库键由绝对公共 Git 目录派生。缓存必须保持私密，位于检出目录和 Git 元数据之外，不得在用户间共享，也不应在 CI 中恢复。由于无自动驱逐机制，所有使用停止后，该仓库命名空间中的过时条目及废弃临时目录可能会被丢弃。

重复构建可能意味着 [重用配置](../../05-design/zh-Hans/bootstrap.md#reuse-profile) 不再适用。更新配置前，请比对配方、工具链及环境的变化。切勿篡改执行回执以伪造匹配结果。
