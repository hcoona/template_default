# Engineering CLI

Which project owns [this installation test](../../review-adr/tests/test_install.py)?
The [catalog](../../repoCatalog.pkl) selects an authored package. The
workspace has its own manifest and installing the package creates
additional copies. A contributor needs to distinguish the owner from
these consumers.

## Intent and constraints

Items 1–2 of [Initial idea, Wave 1](../../docs/00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
require a governed, installable project with traceable
requirements. The [agreed scope](../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#cli-review)
is a C# tool on .NET 11 with two commands, `eng context` and
`eng verify projects`. Both use [registered owners](../../docs/02-architecture/adr/0007-register-governed-projects-in-pkl.md#decision)
and [local tests](../../docs/02-architecture/adr/0005-keep-tests-with-their-owner.md#decision).

## Current work

The [development workflow](../../docs/01-governance/traceability.md#from-intent-to-acceptance)
starts with the intent and constraints above (L0). The [requirements](03-requirements/first-version.md)
are a draft. Implementation and CLI acceptance are pending.

| L1 guarantee | L2 evidence | Remaining acceptance work |
| --- | --- | --- |
| [ENG-001 · Context](03-requirements/first-version.md#eng-001) | [Owner and paired lookup properties](../verification/README.md) for recognized boundaries | [Actual paths, installed copies and guidance](06-acceptance/first-version.md#eng-001) |
| [ENG-002 · Project verification](03-requirements/first-version.md#eng-002) | [Verification verdict](../verification/README.md) on abstract snapshots | [Evaluate the catalog, resolve entries and report problems](06-acceptance/first-version.md#eng-002) |
| [ENG-003 · Installed tool](03-requirements/first-version.md#eng-003) | [Build freshness scenarios](06-acceptance/first-version.md#eng-003) and [prototype observations](../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#confirmation) | Run the packaged CLI and distinguish a stale installation from a local rebuild |
