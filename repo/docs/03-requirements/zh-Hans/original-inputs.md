# 原始输入保护

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../original-inputs.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [初始设想](../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1) 中的第 2 项和第 4 项，具体内容由维护者进一步说明如下。

智能体可以帮助人类提交源文档，而无需获得编辑该文档的权限。审核人员需要了解哪些内容发生了变化、是谁做出了哪些决策，以及哪些决策仍需由人类来处理。

<a name="intent-and-constraints"></a>

## 目标与约束

[初始构想，第一轮](../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-1) 中的第 2 项和第 4 项要求来源可追溯，使用钩子限制智能体的编辑操作，采用仅允许追加且修正受限的输入方式，并在拉取请求中增加额外的 AI 审核环节。[第三轮](../../01-governance/zh-Hans/sources/2026-12-14_01_initial-idea.md#2026-12-14-wave-3) 指出对话导出中存在混合作者的情况。

维护者决策的智能体汇总，2026-12-16。原始文件由人类编写，智能体可以检查并提交人类提供的内容，并在其他地方提出修改建议。维护者必须确认就地修正并解决评审关切。清晰且无争议的追加内容无需针对输入保护进行额外审批。维护者允许人类和智能体在保持内容不变、更新仓库引用的前提下重新定位原始文件，该操作需经过独立的 AI 评审和维护者确认。维护者同意直接审查 Git 差异，排除对编辑工具的审查，并提议尽最大努力拦截智能体的写入操作。

[职责划分](../../01-governance/zh-Hans/repository-checks.md#where-a-rule-belongs)明确了各项保障措施的具体内容，包括如何处理缺失的路径以及过期的评审结果。目前的[规则](../../01-governance/zh-Hans/document-governance.md#original-input)仍在有效执行中。[架构设计](../../02-architecture/zh-Hans/input-protection.md)与[契约条款](../../04-contracts/zh-Hans/original-inputs.md)详细规定了[智能体钩子](../../01-governance/zh-Hans/repository-checks.md#agent-write-checks)的运作机制以及变更审核的流程。[模型检查](../../06-acceptance/zh-Hans/verification/README.md#original-input-protection)则是在特定的假设条件下对各项需求进行验证。

## INPUT-001

在每个[作用域](../../02-architecture/zh-Hans/documentation-layout.md#directories-by-purpose)中，必须保护位于 `docs/00-human-input/` 目录下的原始资料。智能体不得对这些内容进行任何修改，唯一允许的操作是执行[纯移动操作](#input-005)。该规则同样适用于间接或临时性的写入操作，包括那些会替换现有文件后再将其恢复的检查操作。

依赖智能体遵守此规则。使用尽力而为的智能体钩子在执行前拦截已识别的违规。测试并记录其可检测的操作；未被拦截的操作仍受此规则约束。

仍可以阅读、检查并在其他地方提出修改建议。当获得提交权限后，智能体必须保留人类的选择结果，包括任何阶段性修改内容，并确保原始文件保持不变。[使用相同的材料分别练习这两种权限](../../06-acceptance/zh-Hans/original-inputs.md#input-001)即可。无论是无声的钩子机制还是 Git 历史记录，都无法确定具体是哪一方进行了某次写入操作。

## INPUT-002

使用[Git diff](../../04-contracts/zh-Hans/original-inputs.md#comparison)来查找变更前后所有受影响的原始文件，包括那些从项目总表中删除的嵌套作用域。需按路径明确识别每个新生成的文件、仅进行追加操作的文件、其他类型被修改的文件，以及丢失的原始文件。其中，追加操作会保留原有文件的全部内容作为前缀。

缺失的原始资料或用间接引用替代的材料不能被视为有效的修正。不完整的比对无法证明数据集始终未发生变化。[请对比相同示例](../../06-acceptance/zh-Hans/original-inputs.md#input-002)，在有无基线数据的情况下分别进行测试。

需通过[显式移动操作](#input-005)来修复丢失的路径；比较工具建议的重命名不具备任何效力。

## INPUT-003

任何对原始素材的 Pull Request 修改均需由独立于作者工作的 AI 智能体进行评审；评审应涵盖修改内容的来源、引用依据、限定条件及原有含义的保留情况；文件是否经智能体编辑不属于 Pull Request 评审范围。

例如，人类可记录包含智能体输出的对话；需核查每句话的陈述者，并区分提问与决策。

对每个受影响的输入适用以下条件：若来源未决、解释存争议或证据缺失，则评审保持开放；若确认变更了原有含义，则需创建新条目以保留旧条目；审批不得将重写内容视为修正。

| 观测结果 | 独立评审后所需的证据 |
| --- | --- |
| 新建文件或精确追加 | 来源清晰且无待决关切 |
| 原位修正，含结合追加的修正 | 维护者确认修正保留了含义与出处 |
| [纯粹移动](#input-005) | 维护者确认映射关系及更新后的引用 |
| 对任何变更的关切 | 维护者针对该关切所采取的解决措施。 |

检查[更正内容、归属说明及分歧之处](../../06-acceptance/zh-Hans/original-inputs.md#input-003)。完成本次评审不会赋予来源文件中任何陈述新的权威性。采纳提议时，请遵循[决策流程](../../01-governance/zh-Hans/document-governance.md#maintaining-decisions-and-current-rules)。

## INPUT-004

在[常规 PR 评审](../../01-governance/zh-Hans/repository-checks.md#where-a-rule-belongs)中，需审查完整差异，包括[评估标准的变更](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)，即使原始内容未变。评审与确认必须基于相同的基线、候选项及变更映射关系；若其中任何一项发生变化，须重新评估。部分覆盖、缺失独立评审或确认信息过时，均不能视为评审完成。在保持提议文本不变的前提下，[可调整佐证材料](../../06-acceptance/zh-Hans/original-inputs.md#input-004)。

此结果仅涵盖输入保护，既不授权合并，也未验证[可追溯性](../../01-governance/zh-Hans/traceability.md#following-a-change)所要求的下游变更。

## INPUT-005

个人或智能体可将原始内容迁移至新的受保护路径。每条消失的路径须与恰好一条新路径配对。每个目标路径对应唯一源路径，保持存储字节一致，并在同一变更中更新仓库引用。保留消息 ID、发言者及引用所标识的段落。若移动文件会导致原始内容中的链接失效，应寻找能保留该链接的放置位置，或保留原始内容原位不动。

智能体可准备迁移并调整派生引用。每对路径的两端均需经过独立 AI 评审及维护者确认。同一 PR 中的其他人工贡献仍须满足各自的评审要求。请检查 [迁移与新增内容的关联](../../06-acceptance/zh-Hans/original-inputs.md#input-005)。
