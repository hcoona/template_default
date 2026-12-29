# template_default

A template for polyglot monorepos with independent components and shared requirements.

## Overview

Start from human requirements and constraints. Refine them into contracts,
behavioral models such as TLA+ specifications, and implementation designs.
Trace each guarantee through testing, acceptance and maintenance.

## Key Ideas

For any rule, a reviewer should be able to find [who proposed it](repo/docs/01-governance/traceability.md#a-mixed-conversation),
[why it was adopted](repo/docs/02-architecture/adr/README.md) and
[which revision was verified](repo/docs/01-governance/traceability.md#following-a-change).

## Repository design

A [component](repo/docs/01-governance/component-classification.md) owns its
requirements and support commitments. It can use several projects to
build and test them. A group can own tests shared by several components.
[Register each project](repo/docs/02-architecture/repository-layout.md#registration)
with its owner in [repo/repoCatalog.pkl](repo/repoCatalog.pkl).
[Refresh the root workspaces](repo/docs/02-architecture/workspaces.md#membership)
from those registrations. Each ecosystem resolves its own dependencies.
Keep repository assets under `repo/` and independent children
in their parent's [scopes/ slot](repo/docs/02-architecture/repository-layout.md#physical-layout).
Use the [documentation guide](repo/docs/README.md) to find the original inputs,
current rules and decisions behind the design.

## Starting a new repository

Start from a known commit, not a copy of the working directory. For example,
from this template, export committed files to a new archive outside the
checkout:

```sh
git archive -o ../template.tar HEAD -- . ':(exclude,glob)**/docs/00-human-input/**'
```

Extract into an empty checkout. Keep the template's original inputs upstream:
point inherited citations at the exact source commit, retaining file names,
fragments and authorship. Set the repository name in the README and the
consumer name in `apm.yml`. Check the applicable licenses before reuse.
Run the file and commit checks below and commit the reviewed baseline
before adding the first project. Revision-dependent checks, including
the planning tests in the pytest suite, need an existing `HEAD`.

For a new component, [try mutation feedback](repo/tests/README.md#mutation-feedback)
on a changed comparison. The template includes optional Stryker.NET and
mutmut tasks. Run the one for the component you are testing.

## Local checks

From the repository root, review the configuration and run these commands
with [mise](https://mise.jdx.dev/) installed.

```sh
mise trust mise.toml
mise install --locked apm dotnet hk pkl python shfmt uv
mise exec -- uv sync --locked
mise exec -- hk check --all
```

In a dedicated clone, install the commit hooks with `mise exec -- hk install --mise`.
Linked worktrees normally share a hooks directory. Inspect
`git rev-parse --git-path hooks` and any `core.hooksPath` setting first.
Don't replace another checkout's hooks. To run the checks without installing
them, use `mise exec -- hk run pre-commit` on a fully staged selection and
`mise exec -- hk run commit-msg <file>` on the proposed message. See
[repository checks](repo/docs/01-governance/repository-checks.md) for coverage
and the parts that still need review.

To use the [checkout's engineering CLI](repo/docs/04-contracts/bootstrap.md)
without installing a package, run
`mise run --quiet --raw eng -- context scopes/eng/src/Program.cs` or
`mise run --quiet --raw eng -- verify layout`. Use a trusted checkout:
the task can build its CLI even when the catalog is invalid.

Use `mise exec -- uv run --locked -m repo.scripts --help` for
[repository commands](repo/docs/01-governance/repository-checks.md#repository-scripts).
Run `mise exec -- uv run --locked --all-packages pytest -m "not tlc"` for the script,
[catalog and CLI](repo/verification/catalog/README.md#checking-the-current-repository),
[component layout](repo/verification/component-layout.md) and APM tests.
Install the [TLC tools](repo/verification/README.md) to include the model checks
with `mise exec -- uv run --locked --all-packages pytest`. For CI's complete Python
selection, including [isolated suites](repo/tests/README.md#isolated-python-projects),
use `mise exec -- uv run --locked --all-packages -m repo.scripts test-python`. Run the
[native .NET suites](repo/tests/README.md#native-net-suites) separately with
`mise exec -- uv run --locked -m repo.scripts test-dotnet`. The [PR workflow](.github/workflows/ci.yml) runs the
[combined checks](repo/docs/05-design/ci.md) on a Linux merge checkout.

## Agent setup

After [local setup](#local-checks), run `mise exec -- apm install --frozen`
from the repository root. [Review and enable the hooks](repo/docs/02-architecture/apm-packages.md#agent-setup)
for your CLI before relying on [original input protection](repo/docs/01-governance/repository-checks.md#agent-write-checks).
Start a behavior change with [`$develop-behavior`](scopes/develop-behavior/docs/README.md).
Follow the [example from ENG-001 to the C# command](scopes/eng/verification/README.md#guidance-oracle).
For a trusted checkout use the [trace commands](scopes/eng/docs/04-contracts/trace.md)
to follow an obligation. A declared or verified link is not a passed test.

Before claiming completion, run
`mise run --quiet --raw eng -- agent status --base REV` with the agreed
base commit. [Status](scopes/eng/docs/04-contracts/completion.md) shows
local changes and manual obligations. Check [CI evidence](scopes/eng/docs/04-contracts/completion.md#check-a-ci-report)
and independent review separately. The optional [session and stop
events](repo/docs/04-contracts/agent-feedback.md) can build the checkout
CLI and request a follow-up turn. Neither the command nor the hook
approves a change.

Use `$review-docs` to check whether readers can follow the current guidance
and `$review-adr` to examine an architectural decision and its tradeoffs.
Use [`$review-verification`](scopes/review-verification/docs/README.md) for
independent review of a change's guarantees and coverage. Start with
[local review and completion checks](repo/docs/01-governance/repository-checks.md#feedback-during-development).

## Engineering CLI

Use [eng](scopes/eng/docs/README.md) to look up a path's owner and guidance or
[verify the catalog](repo/docs/02-architecture/repository-layout.md#checking-the-catalog).
Use `eng verify layout` to check placement as well as registration.
To find enclosing guides, accepted decisions and obligations referring
to a file, or to check all owners, use:

```sh
mise run --quiet --raw eng -- trace repo/tests/test_apm.py
mise run --quiet --raw eng -- verify trace
```

To review changes from a commit in a trusted checkout:

```sh
mise run --quiet --raw eng -- impact --base HEAD
mise run --quiet --raw eng -- plan --base HEAD
```

[Impact](scopes/eng/docs/04-contracts/planning.md) explains potential
relationships, not proof of consumption. The plan requests **full**
verification even on an empty change. It does not run tests. Without
a compatible base snapshot old ownership remains unknown.

Trace and planning operations run the checkout's Python declaration reader and
require a valid workspace. Use `context` for local repair.
See [building and installation](scopes/eng/docs/04-contracts/execution.md)
and [tests](scopes/eng/tests/README.md).
