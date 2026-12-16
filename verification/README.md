# Ownership checks

## Run from the repository root

```sh
mise install --locked python uv java github:tlaplus/tlaplus
mise exec -- uv run --locked pytest -m tlc
```

The [TLC tests](test_ownership.py) cover the finite models below.
They require TLC to exhaust each ordinary configuration's state space
and each deliberately faulty configuration to violate the expected
invariant, action property or temporal property. The [command protocol](../eng/verification/README.md#command-protocol)
checks both the result and eventual completion.

## Groups

The [group model](../specs/GroupOwnership.tla) separates direct membership,
the owner of a requirement and the components exercised by a test. It
assumes that each test project in the example has one governing scope.

| Requirement | Property | Error exposed by the negative case |
| --- | --- | --- |
| [GROUP-001](../docs/03-requirements/groups.md#group-001) | `DirectMembership` checks both lookup directions and flags competing claims. | [AllowTwoGroups](AllowTwoGroups.cfg) silently accepts two direct groups. |
| [GROUP-002](../docs/03-requirements/groups.md#group-002) | `SharedRequirement` links participants to a shared requirement and distinguishes the checks for each guarantee. | [MatchParticipants](MatchParticipants.cfg) assigns the same checks to distinct requirements with identical participants. |
| [GROUP-003](../docs/03-requirements/groups.md#group-003) | `OwnershipAndCoverage` compares tests owned by a scope with tests exercising a component. | [OwnershipAsCoverage](OwnershipAsCoverage.cfg) misses checks of Billing owned by Orders and Checkout. |
| [GROUP-004](../docs/03-requirements/groups.md#group-004) | `NestedScopes` checks local ownership and group membership across nested component boundaries. | [FallBackToParent](FallBackToParent.cfg) attributes an unresolved child's tests to its parent. |

[CheckGroupOwnership](CheckGroupOwnership.tla) varies the ten possible direct
membership claims for five components and two groups, plus the presence of
each of the [three example test projects](../docs/06-acceptance/groups.md#group-003).
The [ordinary configuration](CheckGroupOwnership.cfg) covers
`2^10 × 2^3 = 8,192` states, including invalid membership claims.

For each unambiguous placement of `Orders`, `NestedScopes` checks a
hypothetical child named `Rules` and, when grouped, a child with the
group's name. It tries each with and without a resolved child declaration.
These are assertions on the same states. They assume the boundaries have
already been identified. The [catalog checks](../eng/verification/README.md#catalog-boundaries)
vary the membership claim independently of the parent chain. See the [native tool probes](component-layout.md)
for separate observations about build and package inputs.

The model checks the links to the paid-order requirement. Payment
processing, nested groups, arbitrary nesting depth, path discovery and
mixed ownership within one test project are outside its scope.

## Catalog review

[GROUP-005](../docs/03-requirements/groups.md#group-005) has
three separate checks.

| Question | Check | Counterexample or limit |
| --- | --- | --- |
| Which projects belong to each owner? | [Native probes](../eng/verification/native-discovery.md), [candidate evidence](../eng/verification/README.md#candidate-evidence) and [declaration discovery](../eng/verification/README.md#declaration-discovery) | The models assume observations about the file and its local boundary. The [catalog hook](catalog/README.md#probe-for-missed-registrations) cannot establish those facts. |
| Which audience applies to a use? | `PerUseAudience` compares each requested audience with its own declaration. | [DefaultPrivate](DefaultPrivate.cfg) silently fills an undeclared audience. |
| Which Component IDs changed between revisions? | `RevisionComparison` compares ID sets or reports an inconclusive comparison. | [CompareByPath](CompareByPath.cfg) mistakes a move for a removal. [AssumeEmpty](AssumeEmpty.cfg) treats a failed read as a valid inventory. |

[CheckCatalogReview](CheckCatalogReview.tla) exercises the
[review model](../specs/CatalogReview.tla) on pairs of six snapshots.
The client can be nested, moved or renamed. The parent can remain alone.
The inventory can also be empty or invalid. The base client exposes a
public library and a private command. The candidate varies each audience
independently across public, private and missing, and toggles publication.
A change to these fields alone must leave the ID sets unchanged.
The [configuration](CheckCatalogReview.cfg) covers `6 × 6 × 3 × 3 × 2 = 648` combinations.

These are abstract inputs. The model assumes an inventory verdict and
resolved IDs. It checks neither a Git diff nor generated tool settings.
Run the Pkl example separately for declaration shape.

## Owner locations

The [path queries](../eng/verification/README.md#path-queries) check
nested boundaries and inherited guidance against observed paths.
The [filesystem probes](../eng/verification/README.md#filesystem-observations)
exercise directory links in WSL and on Windows.

The [ownership checks](../eng/verification/README.md#ownership-and-verification)
use the discovery verdict, registered roots, Component IDs and owner-local
test paths. They check which lookups remain valid when discovery fails
or a primary project is missing, ambiguous or unreadable.
