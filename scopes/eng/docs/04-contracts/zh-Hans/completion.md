# 智能体状态

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../completion.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

对于[ENG-015](../../03-requirements/zh-Hans/completion.md#eng-015)，请在可靠的稳定 Linux 检出目录中使用[匹配工具](execution.md)进行操作：

```sh
mise run --quiet --raw eng -- agent status --base REV
mise run --quiet --raw eng -- agent status --base REV --handoff /private/task
```

在提交代码后，请使用事先约定的比较提交版本，而非 HEAD。提交内容应包含完整的、Git 可见的工作树和索引表，而不仅仅是最后一次提交的变更。请保留原有的[规划假设](planning.md#requests)及代码历史记录。在此步骤中，无需执行任何测试、部署操作或进行第二次评估。

<a name="reading-the-answer"></a>

## 阅读答案

期望得到 [命令结果](command-results.md#process-boundary)。`completion` 标识基线、头版本、脏污状态、不同变更路径的数量、完整计划步骤、可能受影响的需求 ID、未知项以及所有手动义务。检查 [计划](planning.md#reading-the-answer) 以获取完整路径和原因。索引中删除某路径的文件，而该路径存在未跟踪文件时，会产生两条变更记录，但在汇总中计为一条路径。切勿仅凭这些提示缩小矩阵范围。

- `idle`：表示未发生任何新的提交或交接操作，属于纯粹的对比状态。这种情况下，既不存在任何证据，也不需要任何审批流程。
- `attention`：查看诊断信息以及单独的 `job` 和 `review` 记录。如果进一步的工作无法进行或超出了授权范围，应明确说明其中存在的不足。某项观测结果的缺失，并不能证明相应的检查从未进行过。
- `recorded`：提供了准确的自动化通过结果以及相应的评审参考信息。但这些信息并未说明评审人员的身份、是否存在未被发现的遗漏、是否进行了人工验收、是否获得了合并代码的许可，也没有提及其他相关的候选选项。

当观测结果为空或已记录时，退出码为 0；当观测结果需关注或不可用时，退出码为 1。须保留失败记录与数据缺失记录；在 `status` 中，数据缺失的优先级高于观测结果为空。若作用域（scope）信息缺失，则不能将其判定为观测结果为空。

<a name="optional-handoff"></a>

## 可选的交接方式

若无 `--handoff`，则设置 `ENG_AGENT_HANDOFF` 时予以使用。切勿搜索上一次成功的报告。由**可信协调器**（而非寻求批准的智能体）提供位于检出目录之外、权限为 0700 的私有绝对目录，其中包含普通单链接文件。须使用 Linux [statx](https://man7.org/linux/man-pages/man2/statx.2.html) 确认文件类型及链接数。每个任务使用一个目录，在检查期间保持其稳定，并在开始**重试**前替换其选定的请求。将先前工件单独保存。使用 UTF-8 JSON，不得存在重复键。每个控制文件限制为 64 KiB，报告限制为 32 MiB。

1. 在分发前，编写包含确切 [CI 主题](../../../../../repo/docs/04-contracts/zh-Hans/ci.md#request) 的 `request.json`：`{"base":"…","head":"…","candidate":"…","attempt":"…"}`。使用全小写 Git 对象 ID 及唯一的“执行尝试”标识。状态更新与评审须使用相同的基准。此初始版本要求包含源代码 HEAD、本地 Git 中用于测试的双亲合并对象、其确切有序双亲以及与 HEAD 相同的树结构；若涉及不同的合并树，则需单独检查，不得通过分支审查流程。
2. 保持完整的未修改 [CI 发布](../../../../../repo/docs/05-design/zh-Hans/assessment.md#using-the-result) 为 `report.json`。在观测到实际 **作业** 退出及存储的字节后，独立记录 `delivery.json`，例如 `{"exit":0,"sha256":"…"}`，其中包含该文件的低字母 SHA-256 哈希值（含末尾换行符）。切勿从报告中推导预期的请求或退出状态。切勿更新摘要以适配后续字节。
3. 在对确切变更、其先前承诺、本证据及适用的人工工作进行 [独立评审](../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks) 后，协调员可提供 `review.json`：`{"base":"…","head":"…","reportSha256":"…","reference":"…","outcome":"reviewed"}`。请使用非空定位符指向实际评审，而非其内容。对于未决关切，使用 `open`。切勿将部分评审报告为已评审。禁止自我认证。[原始输入评审与确认](../../../../../repo/docs/03-requirements/zh-Hans/original-inputs.md#input-003) 及人工决策仍属独立要求。

`job.state` 用于区分证据缺失、无法获取、过时以及匹配成功的情形。唯有匹配成功的记录才能为此次对比提供观测结果，包括所选请求、发布哈希值、观察到的退出状态、作用域、原始决策、失败情况、存在的差距以及执行摘要等详细信息。针对特定的原生身份和链接，可参考相关报告获取更多细节。`review.state` 在未匹配到任何证据时将处于未绑定的状态；否则，它会被进一步区分为证据缺失、无法获取、过时、待处理或已被引用的情形。需要注意的是，损坏的评审记录无法覆盖那些已经匹配成功的失败记录。

假设记录、工具链、原生观测结果及存储均为可信，包括协调者所选的**当前**请求及其输入。调用方需将外部依赖或环境的任何变更与该请求进行比对校验。工具针对该作业观测发布内容，而非开发者环境中的成功运行结果。遇任何变更须重新评估；严禁将这些文件输入新的裁决流程。参见 [限制](../../05-design/zh-Hans/completion.md) 和 [事件时序](../../../../../repo/docs/04-contracts/zh-Hans/agent-feedback.md)。
