# Project ownership checks

[ProjectOwnership](../specs/ProjectOwnership.tla) describes discovery,
verification and lookups on one stable checkout. Each check varies
the inputs between calls.

## Candidate evidence

[CheckEvidence](CheckEvidence.tla) starts with a file that exists.
The [configuration](CheckEvidence.cfg) varies registration and five
observations for `2⁶ = 64` snapshots. The inputs describe whether the
manifest is usable, whether it contains a project declaration, whether
independent evidence shows project use, whether it configures tools or
a workspace, and whether provenance identifies a copy or test input.
Here `declaration` means the [native criteria](../docs/03-requirements/first-version.md#native-declarations)
identify a project. A name for a shared environment alone leaves it
false. A package with its own exports in a workspace root can have both
`declaration` and `configuration` set.

| Property | Deliberate error the check must catch |
| --- | --- |
| `FindingsMatchEvidence` classifies the file independently of registration and checks the verdict in both directions. | [TrustConfiguration](TrustConfiguration.cfg) hides a project that also configures tools. [TrustCopiedName](TrustCopiedName.cfg) counts a declaration in a copy. [GuessFromCatalog](GuessFromCatalog.cfg) accepts uncertain evidence when a registration exists. |
| `LookupNeedsEvidence` withholds the owner for an unresolved file. | [ReturnUnresolved](ReturnUnresolved.cfg) returns the registration despite uncertainty. |
| `SeparateAbsence` distinguishes a present file from a second, missing one on a complete scan. | [SuppressMissing](SuppressMissing.cfg) hides the missing file when the first file is unresolved. |

These checks exercise the [proposed outcomes](../docs/03-requirements/first-version.md#discovery)
given the observations. The [native probes](native-discovery.md) and
[acceptance cases](../docs/06-acceptance/first-version.md#candidate-evidence)
cover how real files can supply or contradict the evidence. TLC does
not parse manifests or establish provenance.

## Declaration discovery

[CheckDiscovery](CheckDiscovery.tla) fixes the primary entry for Orders.
It varies the presence of a nested declaration, a standalone package,
a project test and a group test. The nested file can be a helper or
the primary entry of an independent child. The group suite can also
be claimed by a participant.

| Property | Deliberate error the check must catch |
| --- | --- |
| [ENG-002](../docs/03-requirements/first-version.md#discovery) · `ExactFindings` identifies unregistered, conflicting, misplaced and missing files. | [AssumeMissing](AssumeMissing.cfg) treats unseen files as deleted after a partial scan. |
| `AllDeclarationsAccountedFor` checks both directions. Each native project needs exactly one registration with the right owner. Every registration needs a native project. | [TrustParent](TrustParent.cfg) hides an unregistered child. [TreatTestsAsFixtures](TreatTestsAsFixtures.cfg) exempts tests. [RequireRegistrationForAll](RequireRegistrationForAll.cfg) requires registration for configuration or fixtures. |
| [ENG-001](../docs/06-acceptance/first-version.md#native-project-ownership) · `ExactRegistration` selects the file, its owner and whether it supplies a Project ID. | [TrustParticipant](TrustParticipant.cfg) accepts the group's suite under a member. |
| `OnlyPrimaryEntries` selects candidates for Project ID resolution. | [AllFilesAsEntries](AllFilesAsEntries.cfg) gives every additional project an independent ID. |

The [configuration](CheckDiscovery.cfg) varies four observed files,
six possible claims, two independent observations that a file serves
only as a fixture or configuration, and scan completeness. TLC checks
`2⁴ × 2⁶ × 2² × 2 = 8,192` snapshots. The model assumes the local
boundaries and which files declare native projects. It needs no input
about which projects run tests. The [checkout probes](../../verification/project-catalog/README.md#probe-for-missed-registrations)
and [CLI scenarios](../docs/06-acceptance/first-version.md#discovery)
address the gap between these inputs and real files.

## Ownership and verification

[CheckOwnership](CheckOwnership.tla) varies registrations with typed IDs,
test roots and two independent facts. `covered` represents the discovery
verdict above. `complete` means all potential registered claims are known.
A failed read that might hide a claim makes the latter false. A known
missing or invalid entry contributes an empty ID. These distinctions
determine the proposed [lookup outcomes](../docs/03-requirements/first-version.md#lookup-outcomes).

| Requirement | Invariant | Deliberate error the check must catch |
| --- | --- | --- |
| [ENG-001 · Incomplete catalog](../docs/03-requirements/first-version.md#eng-001) | `NoFalseOwner` forbids a positive answer on partial input. | [TrustPartialCatalog](TrustPartialCatalog.cfg) assumes observed owners are globally unique. |
| [ENG-002 · Incomplete catalog](../docs/03-requirements/first-version.md#eng-002) | `VerificationMatchesRules` rejects unverifiable checkouts. | [AcceptUnreadableCatalog](AcceptUnreadableCatalog.cfg) accepts an empty set of observations after a read failure. |
| [ENG-002 · Discovery](../docs/03-requirements/first-version.md#discovery) | `VerificationMatchesRules` requires the discovery check to pass. | [IgnoreDiscovery](IgnoreDiscovery.cfg) accepts the registered claims despite a failed discovery check. |
| [ENG-001](../docs/03-requirements/first-version.md#eng-001) | `NoFalseOwner` requires a unique root, a resolved identity and a single claim on that identity. | [MatchPathAsId](MatchPathAsId.cfg) lets a project named Checkout claim a group test based on the directory name. |
| [ENG-002](../docs/03-requirements/first-version.md#eng-002) | `VerificationMatchesRules` compares the verdict with the registration and test facts. | [PerRootConflicts](PerRootConflicts.cfg) misses IDs shared across roots. [IgnoreMissingEntry](IgnoreMissingEntry.cfg) accepts an unresolved entry. [RequireTests](RequireTests.cfg) rejects an owner with no suite. |
| [Paired lookups](../docs/06-acceptance/first-version.md#eng-001) | `PairedLookups` requires each unambiguous owner to remain discoverable, with or without tests, even when verification fails elsewhere. | [HideTestRoots](HideTestRoots.cfg) omits a suite. [RejectOnMissingEntry](RejectOnMissingEntry.cfg) hides a valid owner when another entry is missing. |
| [Local answer and checkout verdict](../docs/06-acceptance/first-version.md#local-answer-and-checkout-verdict) | `WarningsMatch` requires a warning exactly when a valid owner can be returned and the checkout fails verification. | [OmitOrphanWarning](OmitOrphanWarning.cfg) ignores a test root with no owner. |

### Coverage

Each of two project registrations can be absent or take one of three
roots and one of three ID results. The IDs are `Checkout`, `@example/client`
and an unresolved entry. The group `Checkout` is optional. A group and
a project can share a name, but two registrations cannot share a root.
Three test directories can appear independently. Checking both values
of `complete` and `covered` gives `10 × 10 × 2 × 8 × 2 × 2 = 6,400` states.

A test root represents every suite immediately under an owner's `tests/`.
The [group model](../../verification/README.md#project-groups) covers
direct membership and participants. The model starts at recognized
ownership boundaries and checks the presence of a warning. Mapping
actual paths and read failures to those inputs, finding shared files,
deployed copies and guidance, and identifying the problem in a diagnostic
still need [acceptance checks](../docs/06-acceptance/first-version.md).
These include path containment, case handling and native name resolution.
The [revision comparison](../../verification/README.md#project-discovery)
checks a separate review activity. [ENG-003](../docs/06-acceptance/first-version.md#eng-003)
requires observations of the real installed tool outside this model.

## Run from the repository root

Run the [ownership checks](../../verification/README.md#run-from-the-repository-root).
To inspect one counterexample, run this command from `eng/verification/`.

```sh
mise exec -- java -XX:+UseParallelGC -DTLA-Library=../specs \
    -cp "$(mise where github:tlaplus/tlaplus)/tla2tools.jar" tlc2.TLC \
    -config MatchPathAsId.cfg CheckOwnership.tla
```
