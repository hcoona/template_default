# Bound Node 命令

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../node.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

[ENG-011](../../03-requirements/zh-Hans/node.md#eng-011) 针对单个选定成员步骤使用 `eng execute node`。常规用途下，建议优先使用 [工作区驱动程序](../../../../../repo/docs/06-acceptance/zh-Hans/tests/README.md#nodejs-workspaces)。该匹配 - 检出接口要求具备可信且稳定的检出目录、私有作业目录、Git、Node 及 pnpm。该接口既不解析项目总表，也不接受命令行输入或标准输入中的任意程序。初始目标为 Linux 作业。包钩子运行原生代码。

## 顺序

从选定成员处通过标准输入发送一条 UTF-8 JSON 顺序。需提供确切的候选提交、首次执行尝试、新的运行时调用、绝对克隆根目录、相对成员、选定工具路径及程序集摘要、运行时和 pnpm 版本、路径及哈希值。启动器在使用前验证完整的 CLI 负载。该调用针对冻结的运行时克隆唯一有效。在该克隆中，每个成员步骤仅执行一次。在分发前绑定实际的原生成员列表、声明文件及步骤输入。新的私有输出位置并非先前的报告。严禁提交重复或空的测试 ID。[未绑定的诊断信息](../../../../../repo/docs/05-design/zh-Hans/node.md#dispatch-and-closure) 不是验证步骤的第二种方式。

| 步骤 | 操作 |
| --- | --- |
| `lint`, `build`, `test:delivery` | 通过 pnpm 运行命名的包脚本。不得以构建替代交付。 |
| `typecheck` | 执行常规类型检查；当传统测试需要输入覆盖时，添加 `--listFiles --pretty false`。 |
| `test` | 要求使用精确脚本 `vitest run`。匹配动态列表及预选定用例 ID。在新生成的私有文件中请求 JSON。 |

检查 pnpm 环境以及所选用的 Node 和 pnpm 工具下的实际运行环境；上述观测结果仅适用于该环境，无法证明任意包脚本实际使用的是哪种解释器来执行。

## 结果

请使用 [命令流程边界](command-results.md#process-boundary) 进行处理：对于无效的执行指令，应直接拒绝而无需启动相关成员脚本；在调度返回时，需通过 `nodeExecution` 标识该执行指令、原生完成状态、数据流排空情况以及必要的输出摘要；对于缺失的启动，应报告为缺口而不得虚构退出原因；同时需等待子进程及两个数据流；原生日志绝不可写入协议标准输出流。

CLI 退出代码为 0 表示交接过程已完成且进程成功；原生退出代码非零则表示发现了问题。在 Linux 上，实际的子进程退出代码与被映射为 128 加上其编号的信号可能无法区分。请将 128 及以上的代码视为可能中断，即使文件完整。缺失的证据虽具有状态优先权，但无法掩盖该发现。请使用 [作业对比功能](../../../../../repo/docs/05-design/zh-Hans/node.md) 将实际字节与命令及所需用例集进行匹配。无论是摘要还是命令退出代码，均不能确立语义覆盖。

## Wire fields

- `runtime`：`checkout`、`candidate`（完整 Git 对象 ID）、`attempt`、`invocation`（新生成的紧凑 UUID），以及 `node` 和 `pnpm` 程序，各包含 `path`、`version` 和 `digest`。需与已准备的运行时清单、Git 根目录及 HEAD 进行匹配。同时检查 `pnpm exec node` 下的版本信息。摘要值均为小写 SHA-256 格式。
- `member`：精确的仓库相对路径。使用 `roster.json` 中 `checkout-INVOCATION` 旁的序号来指定对应的私有 `reports/INDEX` 目录。绑定 `manifestHash`、`step`、`tool` 和 `assemblyHash`。每个步骤预留一个槽位。
- `files`：必需的成员相对路径编译器测试输入，否则为空。`cases` 和 `listingHash`：测试用 `cases.json` 的唯一标识符及摘要，否则为空列表和空字符串。比较完整的原生发现结果，而非过滤后的请求。
- 可选 `deliveryFile`：用于 [直接交付](../../../../../repo/docs/06-acceptance/zh-Hans/tests/README.md#nodejs-workspaces) 的成员相对文件。若提供该字段，仅 `test:delivery` 有效。必须确保声明文件能用 Node 运行该文件。切勿将该字段作为可执行参数。省略该字段则无法授权文件交付。
- `nodeExecution`：原始 `order`；若观测到 `nativeExit` 则记录；若有 `results.json` 或 `types.txt` 则记录 `drained` 和 `outputHash`。作业仅消费这些字节一次。即使命令本身正常结束，也需检查 [保留的投影](../../../../../repo/docs/05-design/zh-Hans/node.md#reading-a-report)。
