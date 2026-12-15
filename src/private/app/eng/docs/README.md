# Engineering CLI

Which project owns [this installation test](../../../../../tests/review-adr/install.sh)?
The package source lives elsewhere, the workspace has its own manifest and
installing the package creates additional copies. A contributor needs to
find the owner and check whether the repository respects that ownership.

## Intent and constraints

- Items 1–2 of [Initial idea, Wave 1](../../../../../docs/00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
  require a governed, installable project and traceable requirements.
  The [classification guide](../../../../../docs/01-governance/project-classification.md#delivery-contract)
  places `eng` under `private/app`.
- In the [CLI review](../../../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#cli-review)
  the maintainer agreed to C# on .NET 11, .NET tool packaging and installation,
  and two initial commands, `eng context` and `eng verify projects`.
  The review also raised a question about local updates.
- Earlier in the [workflow discussion](../../../../../docs/00-human-input/2026-12-14_01_tla-to-csharp-workflow.json),
  user message `04177807-d15f-4750-838d-92e44720bd23` asked how to divide
  responsibilities. Final assistant response `9a09e9e8-9c75-5ff8-b220-8851a753db17`,
  sections 6 and 14, proposed several commands and a build order.

## Current work

The [development workflow](../../../../../docs/01-governance/traceability.md#from-intent-to-acceptance)
applies to the tool itself. The [first-version requirements](03-requirements/first-version.md)
and [acceptance scenarios](06-acceptance/first-version.md) are L1 drafts.
The [L2 ownership model](../specs/ProjectOwnership.tla) covers the
relationship between project lookup and verification on a stable checkout.
See the [model checks](../verification/README.md) for the properties,
counterexamples and limits. CLI implementation and acceptance are pending.
