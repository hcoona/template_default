# 检出目录访问与项目查找功能

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../checkout-access.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

这两个命令都需要指定具体路径。其中，仅 [验证](../../02-architecture/zh-Hans/ownership.md#eng-002--catalog-verification) 需要针对整个检出目录的项目枚举列表。例如，当存在无法读取的兄弟目录导致无法完成完整枚举时，对 Orders 的查找仍可能成功。

<a name="checkout-and-path"></a>

## 检出目录与路径

确定包含调用方原始工作目录的 Git 工作树，例如使用 [`git rev-parse --show-toplevel`](https://git-scm.com/docs/git-rev-parse)。需保留这两个位置：工作树根目录是 [项目总表评估](catalog-evaluation.md)、注册路径及枚举操作的锚点；调用方目录用于解析相对参数。若无法建立工作树，则报告失败。已安装工具的位置不提供任何锚点。

将原始路径解析为根目录下的名称序列、文件或目录类型，以及沿途访问过的目录。保持磁盘上的实际拼写。对于 [路径模型](../../../specs/ContextPaths.tla)，使用解析后的测试套件作为抽象的 `tests` 段，并将任何独立的兄弟节点单独保留。`path` 包含最终序列，`via` 包含因后续 `..` 段而被移除的目录。

- 检查每个段，包括根目录以下通向调用方的所有路径部分，以及叶子节点本身。中间文件、缺失段、链接、联合点或不可读目录会阻断遍历。即使后续段返回成功，在离开检出目录前也必须停止。
- 仅当存在且被允许的目录时，方可遍历并随后通过 `..` 离开。对于 `Orders/docs/../src/File.cs`，在移除 `docs` 前需检查其存在性。以最终的目录链作为指引。
- 对于已注册的路径、枚举的候选项、测试根目录及辅助文件，须采用相同的检查规则。严禁通过目录链接来发现更多文件。须将 [比较键](../../06-acceptance/zh-Hans/verification/README.md#case-collisions) 与文件系统对实际参数的解析结果保持分离。无论文件系统是否区分大小写，已注册的根目录和项目路径的拼写必须与用于确定归属关系的磁盘拼写一致。在主机解析路径段后，可利用包含目录的条目来恢复拼写。即使拼写错误的注册项解析到了同一目录，仍会阻止 [回退到祖先目录](../../06-acceptance/zh-Hans/first-version.md#case-collisions)。

<a name="observations-at-a-path"></a>

## 路径上的观测结果

确定 [路径边界](../../03-requirements/zh-Hans/first-version.md#path-boundaries)，并保留任何失败段的所在位置。在解释内容之前，须先区分这些结果。

| 观测结果 | 调用方所掌握的证据 |
| --- | --- |
| 已确认不存在 | 检查路径下无文件。完整的父级查找或明确的“文件缺失”结果可确立不存在状态。 |
| 禁止访问的路径 | 该路径违反了放置或链接规则。须在未跟随链接的情况下识别违规项。 |
| 读取未完成 | 访问失败，读取提前终止或所需输入不可用。须保留失败路径及原因。 |
| 已全部阅读完毕 | 解析字节数据及相关辅助文件，明确区分数据格式错误与输入/输出故障这两种情况。 |

仅凭 [存在标志](../../06-acceptance/zh-Hans/verification/catalog-inputs.md#file-observations) 无法确立缺失。直接观测结果使 ENG-001 即便在已知特定主项目缺失的情况下，也能对主张进行裁决。ENG-002 推迟公布缺失的注册文件清单，直至 [枚举完成](../../03-requirements/zh-Hans/first-version.md#discovery)。

<a name="directory-evidence"></a>

## 目录证据

独立于在该处发现的文件，检查每个已注册的根目录。仅在确立根目录后，检查其直接的 `tests/`。即使无法返回可用的测试套件，也须保留路径与观测结果。

| 观测结果 | 已注册的根目录 | 本地测试目录 |
| --- | --- | --- |
| 目录 | 利用这个边界。 | 供[本地查找](../../03-requirements/zh-Hans/first-version.md#lookup-outcomes)使用。 |
| 已确认缺失 | 报告缺失的根目录。 | 没有测试套件。 |
| 禁止路径 | 拒绝该路径。 | 报告该缺陷时，请勿提及相应的测试套件。 |
| 无法读取或未被观察到 | 报告证据不完整。 | 报告其中的差异，并忽略该测试套件。 |

[DirectoryChecks](../../../specs/ContextPaths.tla) 适用于本地查找中被请求的责任主体，以及验证中的所有责任主体。仅测试目录存在问题不会改变已确立的源代码查询责任主体；直接查询被禁止的路径仍会失败。[验证](command-results.md#verification) 会将目录检查结果与项目枚举列表相结合，即使没有任何项目声明测试。

<a name="candidate-inventory"></a>

## 候选版本项目枚举列表

使用 [发现范围](../../03-requirements/zh-Hans/first-version.md#discovery) 收集工作树中的候选名称，保留三个输入项供 [`ToInspect`](../../../specs/CheckoutInventory.tla) 使用。

1. 被追踪的候选版本路径，包括位于被忽略目录下的路径。
2. Git 标准排除处理后仍剩余的未追踪候选版本路径。
3. 所有注册的项目路径均会与其责任主体进行匹配，即使该责任主体未出现在两个列表中。请显式检查不受支持的声明。

前两项输入与注册无关。通过执行 [`git ls-files -z --cached --others --exclude-standard`](https://git-scm.com/docs/git-ls-files) 从根目录列出 Git 路径可提供名称。保留以 NUL 分隔的路径（包括其中的空白字符），合并同一路径的重复出现项而不丢弃相互冲突的主张；保留不同的拼写形式以进行冲突检查。

检查上述边界内各路径下的当前文件。使用 [项目检测](project-inspection.md) 区分项目、配置或部署与未解析的文件。索引条目在被删除后仍可能保留，或包含旧字节；即使 Git 按设计跳过目录，不可访问的祖先目录仍可能阻碍观测。若路径解析为文件但读取内容失败，则该文件存在且未解析。仅凭此次读取失败即可判定枚举完成。

<a name="completeness"></a>

## 完整性

返回观测到的文件、分类、失败情况及枚举状态。仅凭 [成功的 Git 退出](../../06-acceptance/zh-Hans/verification/README.md#checkout-inventory) 无法确立覆盖率。未能列出目录、存在遗漏路径的证据、输出被截断或未检查的必要路径，均导致扫描不完整。保留受影响的作用域；不得声称被遗漏的子树已覆盖。

将状态传递给 [`Discovery`](../../../specs/CatalogOwnership.tla)。报告观测到的缺陷，包括未注册的项目，即使其他目录无法扫描。仅当扫描完整时，方可报告已注册文件缺失。内容未解析的文件会阻止验证通过，即使项目枚举列表已完成。参见 [项目枚举用例](../../06-acceptance/zh-Hans/first-version.md#checkout-inventory)。
