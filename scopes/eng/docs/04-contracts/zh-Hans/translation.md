<a name="translating-documentation-locally"></a>

# 在本地翻译文档

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../translation.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

<a name="request"></a>

## 请求

**智能体对维护者请求的总结，2026-12-28。** 应使用本地模型确定术语，将所有文档翻译为中国大陆简体中文并消除歧义。需在 Git 中保留机器可读的术语、消歧规则及可重复的工作流，并附带供读者查阅的术语表。下方的 CLI 及发布格式仅为实现方案。

<a name="local-use"></a>

## 本地使用

使用 [检出目录启动器](../../../../../repo/docs/04-contracts/zh-Hans/bootstrap.md) 从可信且稳定的检出目录根目录运行。离线计划会列出源文件、目标、章节上下文以及术语表匹配项。在**每个**命令中省略最后一个源文件参数，即可处理完整的文档集。示例中使用了单个文件。

```sh
mise run --quiet --raw eng -- translate plan README.md
```

使用两个终端。在第一个终端中，在检出目录之外创建一个新的私有目录；在第二个终端中，也将 `work` 变量设置为上述路径。

```sh
work=$(mktemp -d)
printf '%s\n' "$work"
```

示例假定使用了 WSL 环境，并已针对 [llama.cpp b13759](https://github.com/ggml-org/llama.cpp/releases/tag/b13759) 完成 CUDA 构建，且 `llama-server` 位于搜索路径中。请将以下 GGUF 文件放置于 `$HOME/models` 目录，或调整相应路径。请根据所列 SHA-256 值核对下载的文件。

| 模型 | SHA-256 |
| --- | --- |
| [HY-MT1.5-7B-Q8_0.gguf](https://huggingface.co/tencent/HY-MT1.5-7B-GGUF/tree/126325496bc8e3575f1d8615b8ca951d8483f206) | `d79ab0f3479abe17a716aef8b08edde2208feb3bf363ba3b4ec8e3e8d25bbd68` |
| [Qwen3.5-9B-Q6_K.gguf](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/tree/3885219b6810b007914f3a7950a8d1b469d598a5) | `91898433cf5ce0a8f45516a4cc3e9343b6e01d052d01f684309098c66a326c59` |

在第一个终端中，每次仅启动一个模型。若需在单张 GPU 上切换模型，请先按 Ctrl+C 停止服务器。请保持套接字私密。运行客户端前，务必等待服务器加载完成。可选的术语候选收集步骤请使用 `suggest.sock`，而非 `editor.sock`。每次启动时均需使用新的套接字名称，因为已停止的服务器可能会遗留旧套接字文件。

```sh
llama-server --model "$HOME/models/Qwen3.5-9B-Q6_K.gguf" --alias editor --host "$work/editor.sock" --no-webui --no-mmproj --reasoning off --parallel 12 --ctx-size 65536 --kv-unified --kv-unified-per-slot 8192 --n-gpu-layers 99 --flash-attn on
```

```sh
llama-server --model "$HOME/models/HY-MT1.5-7B-Q8_0.gguf" --alias hy-mt --host "$work/en-zh.sock" --no-webui --parallel 16 --ctx-size 32768 --kv-unified --kv-unified-per-slot 8192 --n-gpu-layers 99 --flash-attn on
```

<a name="terminology"></a>

## 术语表

在第二个终端中，可以先使用 Qwen 提出补充建议，并将其与原文段落进行核对；这些建议不会自动更新术语表。若沿用现有术语，则可跳过此步骤。

```sh
mise run --quiet --raw eng -- translate suggest "$work/suggest.sock" README.md
```

维护 [terms.tsv](../../../../../repo/docs/07-operations/translation/terms.tsv) 文件并参照 [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) 使用。每个英文词条应保留一个默认释义，优先选择最长的匹配短语。[消歧规则](../../../../../repo/docs/07-operations/translation/senses.tsv) 匹配段落或单元格中标记为 `⟦word⟧` 的词条及其后的标题；对于每个术语，首个匹配的正则表达式生效。短横线表示不提供提示。需区分执行指令、执行顺序与 Orders 项目。起草前请先检查离线计划。当本地模型需要不同指导时，请编辑 [模型提示词](../../../../../repo/docs/07-operations/translation/instructions.json)。

<a name="draft-and-review"></a>

## 起草与评审

在第二个终端中，将 JSON 文件保留在本地。这些文件可以包含原始对话文本。在继续之前，请检查每个命令的退出码。使用 HY-MT 生成初稿，切换到 Qwen 进行评审，然后在不使用服务器的情况下渲染。

```sh
mise run --quiet --raw eng -- translate draft "$work/en-zh.sock" README.md > "$work/draft.json"
```

```sh
mise run --quiet --raw eng -- translate review "$work/editor.sock" README.md < "$work/draft.json" > "$work/review.json"
mise run --quiet --raw eng -- translate render "$work/pages" README.md < "$work/review.json"
```

在评审中检查 `translation.pages[].units[].text` 的内容，修正其中的误译及损坏的 Markdown 格式，并重新渲染至新目录。对比生成的页面与已检入版本，核查链接，仅采纳经评审的修改。添加或重命名页面时，请维护 [中文索引表](../../../../../repo/docs/01-governance/zh-Hans/index.md)；随后重新构建 [网站](../../../../../repo/docs/04-contracts/zh-Hans/documentation-site.md#local-use) 并运行 [验收用例](../../06-acceptance/zh-Hans/translation.md#eng-018)。

<a name="mapping"></a>

## 映射

[ENG-018](../../03-requirements/zh-Hans/translation.md#eng-018) 将每次调用视为对固定输入的转换。该方案将源字节、路径映射、解析后的单元、术语及指令绑定到一个摘要中。草案为每个单元提供一段文本。评审重新构建该方案并检查这种绑定关系。渲染检查经过评审的有效负载数据，恢复链接目标，并在写入文件之前比较 Markdown 结构。仅使用伴随成功 JSON 结果和进程正常退出的输出。在发生 I/O 故障后，丢弃部分文件。

已发布的页面保留了先前的编辑内容，包括在原始翻译运行期间所做的修正。该工作流会生成新的候选版本，但无法保证措辞完全一致，也无法确立语义的正确性。
