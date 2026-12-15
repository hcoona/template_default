# Engineering CLI

Which project owns [this installation test](../../review-adr/tests/install.sh)?
The [catalog](../../projects.pkl) selects an authored package. The
workspace has its own manifest and installing the package creates
additional copies. A contributor needs to distinguish the owner from
these consumers.

## Intent and constraints

- Items 1–2 of [Initial idea, Wave 1](../../docs/00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
  require a governed, installable software project and traceable requirements.
- In the [CLI review](../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#cli-review)
  the maintainer agreed to C# on .NET 11, .NET tool packaging and installation,
  and two commands, `eng context` and `eng verify projects`. The review
  also raised a question about local updates.
- [ADR-0005](../../docs/02-architecture/adr/0005-keep-tests-with-their-owner.md)
  and [ADR-0007](../../docs/02-architecture/adr/0007-register-governed-projects-in-pkl.md)
  determine the owner of a test and the entry supplying a Project ID.
- Earlier in the [workflow discussion](../../docs/00-human-input/2026-12-14_01_tla-to-csharp-workflow.json),
  user message `04177807-d15f-4750-838d-92e44720bd23` asked how to divide
  responsibilities. Final assistant response `9a09e9e8-9c75-5ff8-b220-8851a753db17`,
  sections 6 and 14, proposed several commands and a build order.

## Current work

The [development workflow](../../docs/01-governance/traceability.md#from-intent-to-acceptance)
applies to the tool itself. See the [first-version requirements](03-requirements/first-version.md),
[acceptance scenarios](06-acceptance/first-version.md) and
[model checks](../verification/README.md). Implementation and CLI
acceptance are pending. Add the private application to the catalog
when its native project exists.
