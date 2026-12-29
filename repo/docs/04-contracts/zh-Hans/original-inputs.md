# 原始输入契约

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../original-inputs.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

<a name="agent-action"></a>

## 智能体动作

对于 [INPUT-001](../../03-requirements/zh-Hans/original-inputs.md#input-001)，最佳努力钩子会在智能体工具运行前检查操作。针对每种受支持的操作，需检查所有暴露的写入目标，包括新文件以及移动操作的两端。解析路径时，须考虑目录移动和别名。除非是 [纯移动](#move-mapping)，否则禁止将数据写入或从受保护路径中读取。如果受支持的写入目标存在歧义，必须在继续之前解析它。

调用其他程序的命令可能隐藏其效果。测试钩子时，需记录未覆盖的工具和间接写入。智能体负责保留原始文件，包括未暂存和未跟踪的文件。[动作模型](../../../specs/OriginalInputs.tla)评估提供的效果，且假设无法从任意命令推断这些效果。

<a name="submission"></a>

## 提交

保留授权的选择，包括任何部分暂存。使用 `git diff --cached` 进行检查。在不写入人类原始文件的情况下运行适用的检查。提交前验证目标分支、父分支和所选树。若检查失败或选择变更，则停止并重新评估。禁止重置索引、暂存更多文件或恢复工作区文件以强制匹配。

[提交模型](../../../specs/InputProtocol.tla)假定选择通过发布时保持最新。在 [并发暂存](../../06-acceptance/zh-Hans/verification/README.md#submission-races) 下，单独的检查无法保证这一点。

<a name="comparison"></a>

## 对比分析

对于 [INPUT-002](../../03-requirements/zh-Hans/original-inputs.md#input-002)，请使用完整的 PR 差异。若要在本地重现，请将 `BASE` 和 `HEAD_SHA` 设置为该差异所示的比较基准和候选值，并从仓库根目录运行。

```sh
git diff "$BASE" "$HEAD_SHA"
git diff --no-renames --name-status "$BASE" "$HEAD_SHA" -- ':(top,glob)**/docs/00-human-input/**'
```

第二个命令有助于定位各层级的原始文件。即使旧组件已不存在，该命令也能显示迁移操作的两端。关于引用及评审标准的变更，请参阅完整差异。

检查旧内容与新内容。精确追加会保留所有原有字节。若显示结果存疑，请核查存储的文件。将替换原始内容的链接视为丢失。缺少修订版、文件不可读或差异被截断，均导致评审不完整。

<a name="move-mapping"></a>

### 移动映射

为每个 [移动](../../03-requirements/zh-Hans/original-inputs.md#input-005) 明确指定旧路径和新路径，确保每个丢失的路径恰好被覆盖一次。每个目标必须是内容相同的新增受保护文件。内容相同的文件可有不同的发言者或引用。通过 `git ls-tree` 比较旧路径和新路径的 blob ID，相似度得分无法确定配对关系。

检查传入的仓库链接及被移动原始文件内的所有相对引用，确保它们指向同一处内容（适用时包括消息 ID 和发言者）。更新候选中的派生引用。若引用覆盖范围存疑，请报告缺口。保持与评审证据的配对，以便读者能追踪基准中的旧路径及候选中的新路径。

<a name="review-evidence"></a>

## 评审证据

利用 PR 评审过程本身记录已审查的修订版、路径、移动对及争议段落。核查各方陈述，并确认变更是否保留了原始含义。依据 [INPUT-003](../../03-requirements/zh-Hans/original-inputs.md#input-003) 确定维护者需确认的事项。在已变更的文件中，内部的批准主张不具评审效力。

## 利用该结果

将 [INPUT-004](../../03-requirements/zh-Hans/original-inputs.md#input-004) 应用于当前差异。若修订版、配对或关注点发生变化，需重新评估受影响的发现。先前的确认无法解决同一路径上的新关注点。依赖评审前，须识别所有未决问题及缺失证据。
