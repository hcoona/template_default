# template_default

A template for repositories with independent components and shared requirements.

## Overview

Start from human requirements and constraints. Refine them into contracts,
behavioral models such as TLA+ specifications, and implementation designs.
Trace each guarantee through testing, acceptance and maintenance.

## Key Ideas

For any rule, a reviewer should be able to find [who proposed it](docs/01-governance/traceability.md#a-mixed-conversation),
[why it was adopted](docs/02-architecture/adr/README.md) and
[which revision was verified](docs/01-governance/traceability.md#following-a-change).

## Repository design

A [component](docs/01-governance/component-classification.md) owns its
requirements and support commitments. It can use several projects to
build and test them. A group can own tests shared by several components.
[Register each project](docs/02-architecture/repository-layout.md#registration)
with its owner in [repoCatalog.pkl](repoCatalog.pkl).
Use the [documentation guide](docs/README.md) to find the original inputs,
current rules and decisions behind the design.

## Local checks

From the repository root, review the configuration and run these commands
with [mise](https://mise.jdx.dev/) installed.

```sh
mise trust mise.toml
mise install --locked apm dotnet hk pkl python shfmt uv
mise exec -- uv sync --locked
mise exec -- hk install --mise
mise exec -- hk check --all
```

The hooks check staged files and the commit message. To check a saved
message, run `mise exec -- hk run commit-msg <file>`. See
[repository checks](docs/01-governance/repository-checks.md) for coverage
and the parts that still need review.

Use `mise exec -- uv run --locked -m scripts --help` for
[repository commands](docs/01-governance/repository-checks.md#repository-scripts).
Run `mise exec -- uv run --locked pytest -m "not tlc"` for the script,
[catalog and CLI](verification/catalog/README.md#checking-the-current-repository),
[component layout](verification/component-layout.md) and APM tests.
Install the [TLC tools](verification/README.md) to include the model checks
with `mise exec -- uv run --locked pytest`. Run the [native .NET tests](eng/tests/README.md)
separately. The [PR workflow](.github/workflows/ci.yml) runs the
[combined checks](docs/05-design/ci.md) on a Linux merge checkout.

## Agent setup

After [local setup](#local-checks), run `mise exec -- apm install --frozen`
from the repository root. [Review and enable the hooks](docs/02-architecture/apm-packages.md#agent-setup)
for your CLI before relying on [original input protection](docs/01-governance/repository-checks.md#agent-write-checks).
Use `$review-docs` to check whether readers can follow the current guidance
and `$review-adr` to examine an architectural decision and its tradeoffs.

## Engineering CLI

Use [eng](eng/docs/README.md) to look up a path's owner and guidance or
[verify the catalog](docs/02-architecture/repository-layout.md#checking-the-catalog).
Both commands run locally. See [building and installation](eng/docs/04-contracts/execution.md)
and [tests](eng/tests/README.md).
