# Project ownership checks

This baseline covers the earlier [ID-based test layout](../../docs/02-architecture/adr/0001-locate-tests-by-project-id.md).
Its results do not cover the new catalog requirements.

The [TLA+ model](../specs/ProjectOwnership.tla) describes answers to
ownership questions on a single readable checkout. Edits in
[CheckOwnership](CheckOwnership.tla) generate different inputs between
calls. The model leaves lookup behavior on an unrelated error open.
It limits which owners a lookup can name even on an invalid checkout.

| Requirement | Invariant | Deliberate error the check must catch |
| --- | --- | --- |
| [ENG-001](../docs/03-requirements/first-version.md#eng-001) | `NoFalseOwner` rules out false or ambiguous ownership. | [IgnoreLayoutRoot](IgnoreLayoutRoot.cfg) matches a nested test root to a project under the parent layout root. |
| [ENG-002](../docs/03-requirements/first-version.md#eng-002) | `VerificationMatchesRules` compares the verdict with native ID uniqueness, placement and test root ownership. | [PerRootConflicts](PerRootConflicts.cfg) misses a duplicate ID across layout roots. [RequireTests](RequireTests.cfg) rejects a valid project with no suite. |
| [Paired lookups](../docs/06-acceptance/first-version.md#eng-001) on valid inputs | `PairedLookups` requires a unique answer for every test root and the inverse relationship for source lookups. | [HideTestRoots](HideTestRoots.cfg) omits the test root from its owner's source lookup. |

## Run from the repository root

Use the [repository ownership checks](../../verification/README.md#run-from-the-repository-root)
to run [CheckOwnership](CheckOwnership.cfg) and its negative cases.
To inspect an individual counterexample, run the following command
from this directory.

```sh
mise exec -- java -XX:+UseParallelGC -DTLA-Library=../specs \
    -cp "$(mise where github:tlaplus/tlaplus)/tla2tools.jar" tlc2.TLC \
    -config IgnoreLayoutRoot.cfg CheckOwnership.tla
```

## Coverage

Two [layout roots](../../docs/02-architecture/adr/0001-locate-tests-by-project-id.md#decision),
two visibility levels and two path IDs give eight
possible source locations. Each can declare either ID. With at most
two occupied locations there are `1 + 8 × 2 + 28 × 4 = 129` source
configurations. Each of the four test roots can be present or absent,
giving `129 × 16 = 2,064` distinct checkouts.

Each element of `testRoots` represents a `tests/<project-id>/` directory.
Adding a second native test project under that directory leaves the
model state unchanged. The model cannot establish which projects a test
exercises or validate [group ownership](../../docs/03-requirements/project-groups.md#group-003).

The checks assume two distinct normalized IDs that stay distinct on
case-insensitive file systems. Native manifest parsing, case collisions,
installed copies, documentation selection, diagnostics and tool delivery
still need [acceptance checks](../docs/06-acceptance/first-version.md).
Concurrent edits during a command are outside this model.
