# Project ownership checks

[ProjectOwnership](../specs/ProjectOwnership.tla) describes lookups on
one stable checkout. Edits in [CheckOwnership](CheckOwnership.tla)
generate snapshots between calls. Inputs are a catalog completion flag,
observed registrations with typed IDs, and locations of test roots.
A failed read may expose partial rows. A fully evaluated catalog can
still contain a project whose native entry fails to resolve.

| Requirement | Invariant | Deliberate error the check must catch |
| --- | --- | --- |
| [ENG-001 · Incomplete catalog](../docs/03-requirements/first-version.md#eng-001) | `NoFalseOwner` forbids a positive answer on partial input. | [TrustPartialCatalog](TrustPartialCatalog.cfg) assumes observed owners are globally unique. |
| [ENG-002 · Incomplete catalog](../docs/03-requirements/first-version.md#eng-002) | `VerificationMatchesRules` rejects unverifiable checkouts. | [AcceptUnreadableCatalog](AcceptUnreadableCatalog.cfg) accepts an empty set of observations after a read failure. |
| [ENG-001](../docs/03-requirements/first-version.md#eng-001) | `NoFalseOwner` requires a unique root, a resolved identity and a single claim on that identity. | [MatchPathAsId](MatchPathAsId.cfg) lets a project named Checkout claim a group test based on the directory name. |
| [ENG-002](../docs/03-requirements/first-version.md#eng-002) | `VerificationMatchesRules` compares the verdict with the registration and test facts. | [PerRootConflicts](PerRootConflicts.cfg) misses IDs shared across roots. [IgnoreMissingEntry](IgnoreMissingEntry.cfg) accepts an unresolved entry. [RequireTests](RequireTests.cfg) rejects an owner with no suite. |
| [Paired lookups](../docs/06-acceptance/first-version.md#eng-001) | `PairedLookups` requires every valid owner to be discoverable, with or without tests, and checks lookups in both directions. | [HideTestRoots](HideTestRoots.cfg) omits a suite from the owner's lookup. |

## Run from the repository root

Run the [ownership checks](../../verification/README.md#run-from-the-repository-root).
To inspect one counterexample, run this command from `eng/verification/`.

```sh
mise exec -- java -XX:+UseParallelGC -DTLA-Library=../specs \
    -cp "$(mise where github:tlaplus/tlaplus)/tla2tools.jar" tlc2.TLC \
    -config MatchPathAsId.cfg CheckOwnership.tla
```

## Coverage

Each of two project registrations can be absent or take one of three
roots and one of three ID results. The IDs are `Checkout`, `@example/client`
and an unresolved entry. The group `Checkout` is optional. A group and
a project can share a name, but two registrations cannot share a root.
Three test directories can appear independently. Each combination is
checked with a complete catalog and with potentially partial observations.
TLC checks `10 × 10 × 2 × 8 × 2 = 3,200` states.

A test root represents every suite immediately under an owner's `tests/`.
The [group model](../../verification/README.md#project-groups) covers
direct membership and participants. The model leaves behavior on an
unrelated lookup failure open. Catalog parsing, path containment, case
handling, native name resolution, detection of unregistered entries and
the installed command still need [acceptance checks](../docs/06-acceptance/first-version.md).
The [revision comparison](../../verification/README.md#project-discovery)
checks a separate review activity. [ENG-003](../docs/06-acceptance/first-version.md#eng-003)
requires observations of the real installed tool outside this model.
