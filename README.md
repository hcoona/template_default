# template_default

A template for repositories with multiple projects and nested subprojects.

## Overview

Start from human requirements and constraints. Refine them into contracts,
behavioral models such as TLA+ specifications, and implementation designs.
Trace each guarantee through testing, acceptance and maintenance.

## Key Ideas

For any rule, a reviewer should be able to find [who proposed it](docs/01-governance/traceability.md#a-mixed-conversation),
[why it was adopted](docs/02-architecture/adr/README.md) and
[which revision was verified](docs/01-governance/traceability.md#following-a-change).

## Repository design

Register each native project under its owner in [repoCatalog.pkl](repoCatalog.pkl).
Use the [layout guide](docs/02-architecture/repository-layout.md) for
project groups and tests, and [project classification](docs/01-governance/project-classification.md)
for native identities and support commitments.
Use the [documentation guide](docs/README.md) to find the original inputs,
current rules and decisions behind the design.

## Local checks

From the repository root, review the configuration and run these commands
with [mise](https://mise.jdx.dev/) installed.

```sh
mise trust mise.toml
mise install --locked apm dotnet hk pkl python uv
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
catalog, [project layout](verification/project-layout.md) and APM tests.
Install the [TLC tools](verification/README.md) to run
the full suite with `mise exec -- uv run --locked pytest`.

## Agent skills

Run `mise exec -- apm install --frozen` to install the [review skills](docs/02-architecture/apm-packages.md).
Use `$review-docs` to check whether readers can follow the current guidance
and `$review-adr` to examine an architectural decision and its tradeoffs.

## Status

The template provides the directory structure, document conventions and
decision records. The engineering CLI (`eng`) and CI integration are
[planned work](docs/02-architecture/repository-layout.md#planned-automation).
