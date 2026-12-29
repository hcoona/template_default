# Translating documentation locally

## Request

**Agent summary of the maintainer's request, 2026-12-28.** Use local
models to establish terminology, translate all documentation into
mainland Simplified Chinese and resolve ambiguous usage. Keep the
machine-readable terms, disambiguation rules and repeatable workflow
in Git with the reader's glossary. The CLI and staging format below
are implementation choices.

## Local use

Run from the root of a trusted, stable checkout with the
[checkout launcher](../../../../repo/docs/04-contracts/bootstrap.md).
The offline plan lists sources, targets, section context and glossary
matches. Omit the last source argument in **every** command to process
the full documentation set. The examples use a single file.

```sh
mise run --quiet --raw eng -- translate plan README.md
```

Use two terminals. In the first, create a fresh private directory outside
the checkout. Set `work` to the printed path in the second terminal too.

```sh
work=$(mktemp -d)
printf '%s\n' "$work"
```

The examples assume WSL and a CUDA build
of [llama.cpp b13759](https://github.com/ggml-org/llama.cpp/releases/tag/b13759)
with `llama-server` on the search path. Place the following GGUF files
in `$HOME/models` or adjust the paths. Verify the downloads against the
listed SHA-256 values.

| Model | SHA-256 |
| --- | --- |
| [HY-MT1.5-7B-Q8_0.gguf](https://huggingface.co/tencent/HY-MT1.5-7B-GGUF/tree/126325496bc8e3575f1d8615b8ca951d8483f206) | `d79ab0f3479abe17a716aef8b08edde2208feb3bf363ba3b4ec8e3e8d25bbd68` |
| [Qwen3.5-9B-Q6_K.gguf](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/tree/3885219b6810b007914f3a7950a8d1b469d598a5) | `91898433cf5ce0a8f45516a4cc3e9343b6e01d052d01f684309098c66a326c59` |

In the first terminal start one model at a time. Stop the server with
Ctrl+C before switching models on a single GPU. Keep the socket private.
Wait for the server to finish loading before running its client. Use
`suggest.sock` instead of `editor.sock` for the optional suggestion
pass. Use a fresh socket name on each launch because a stopped server
can leave its socket behind.

```sh
llama-server --model "$HOME/models/Qwen3.5-9B-Q6_K.gguf" --alias editor --host "$work/editor.sock" --no-webui --no-mmproj --reasoning off --parallel 12 --ctx-size 65536 --kv-unified --kv-unified-per-slot 8192 --n-gpu-layers 99 --flash-attn on
```

```sh
llama-server --model "$HOME/models/HY-MT1.5-7B-Q8_0.gguf" --alias hy-mt --host "$work/en-zh.sock" --no-webui --parallel 16 --ctx-size 32768 --kv-unified --kv-unified-per-slot 8192 --n-gpu-layers 99 --flash-attn on
```

## Terminology

In the second terminal, optionally start with Qwen to propose additions.
Inspect suggestions against the original passages. They never update the
glossary automatically. Use the existing terms to skip this step.

```sh
mise run --quiet --raw eng -- translate suggest "$work/suggest.sock" README.md
```

Maintain [terms.tsv](../../../../repo/docs/07-operations/translation/terms.tsv)
with the [reader's glossary](../../../../repo/docs/01-governance/zh-Hans/glossary.md).
Keep one default per English key. Prefer the longest matching phrase.
The [sense rules](../../../../repo/docs/07-operations/translation/senses.tsv)
match the marked occurrence (`⟦word⟧`) in its paragraph or cell followed
by the heading. For each term the first matching regular expression
wins. A dash suppresses the hint. Distinguish execution instructions,
execution order and the Orders project. Check the offline plan before
drafting. Edit [instructions](../../../../repo/docs/07-operations/translation/instructions.json)
when the local model needs different guidance.

## Draft and review

In the second terminal, keep the JSON files local. They can contain
original conversation text. Check each command's exit code before
proceeding. Run the draft with HY-MT, switch to Qwen to
review, then render without a server.

```sh
mise run --quiet --raw eng -- translate draft "$work/en-zh.sock" README.md > "$work/draft.json"
```

```sh
mise run --quiet --raw eng -- translate review "$work/editor.sock" README.md < "$work/draft.json" > "$work/review.json"
mise run --quiet --raw eng -- translate render "$work/pages" README.md < "$work/review.json"
```

Inspect `translation.pages[].units[].text` in the review. Correct
mistranslations and broken Markdown there and render again to a new
directory. Compare staged pages with their checked-in counterparts,
check their links and adopt only the reviewed changes. Maintain the
[Chinese index](../../../../repo/docs/01-governance/zh-Hans/index.md)
when adding or renaming pages. Rebuild the [site](../../../../repo/docs/04-contracts/documentation-site.md#local-use)
and run the [acceptance cases](../06-acceptance/translation.md#eng-018).

## Mapping

[ENG-018](../03-requirements/translation.md#eng-018) treats each invocation
as a transformation of fixed inputs. The plan binds the source bytes,
path mapping, parsed units, terminology and instructions to a digest.
The draft supplies one text per unit. Review reconstructs the plan and
checks that binding. Render checks the reviewed payload, restores link
destinations and compares Markdown structure before writing files.
Use only output accompanied by a successful JSON result and process exit.
Discard partial files after an I/O failure.

The published pages preserve prior edits, including corrections made
during the original translation run. This workflow produces new candidates.
It cannot guarantee identical wording or establish semantic correctness.
