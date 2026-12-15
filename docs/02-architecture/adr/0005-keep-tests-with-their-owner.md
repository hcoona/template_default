# ADR-0005 — Keep tests with their owner

## Status

Accepted

The maintainer adopted option B in the [2026-12-15 layout review](../../03-requirements/project-groups.md#intent-and-constraints).

## Scope

Where a project or group keeps the tests for its own requirements.
[ADR-0007](0007-register-governed-projects-in-pkl.md) considers how to
identify the owners in a checkout.

## Sources

### Human inputs

[Directory Structure and Project Group](../../00-human-input/2026-12-14_04_directory-structure-project-group.md),
paragraphs 2–4, describes cross-category groups, overlapping test coverage
and shared specifications. The [chat review summary](../../03-requirements/project-groups.md#intent-and-constraints)
records the maintainer's preference for a single direct group and for
option B in the test layout discussion.

### Prior decisions and constraints

[ADR-0001](0001-locate-tests-by-project-id.md#decision) locates suites
by their source owner. [ADR-0002](0002-group-source-by-visibility-and-kind.md#decision)
defines the categories under `src/`. [ADR-0003](0003-use-native-project-identities.md#decision)
requires repository-wide uniqueness of native Project IDs.

### Agent proposals and research

The agent proposed A and B below. The [group model](../../../specs/ProjectGroups.tla)
describes ownership independently of paths. The [native tool probes](../../../verification/project-layout.md)
check the effects of placing tests alongside a native project.

## Context

Two tests can exercise Orders and Billing while checking different
guarantees. One belongs to Orders and the other to Checkout. Giving the
second suite to either application would hide the shared requirement.

The [earlier layout](0001-locate-tests-by-project-id.md) also let a project contain other projects. Putting the parent's own
tests in its existing `tests/` would put suites and child Project IDs
in the same namespace. A directory named `Rules` could mean either.

## Decision drivers

Find the owner without guessing from a suite's name or dependencies.
Keep tests out of implicit build and package inputs. Compare the effect
of moving a project.

## Options considered

| Test placement | How to find the owner | What moves |
| --- | --- | --- |
| Earlier draft with `tests/<project-id>/` and `group-tests/` | Match a source under the same layout root or identify the group by its separate directory. | Project test paths survive reclassification. A transfer moves source and tests separately. |
| A. Project-local `tests/` and `group-tests/` | Use the enclosing project or group, with a different directory name for each. | One project subtree moves in either case. |
| B. Owner-local `tests/` | Use the project or group immediately containing the test root. | The same moves as A. One relative path works at either scope. |

## Decision

Use B. Give each group and project the same local paths for
`docs/`, `specs/`, `verification/` and `tests/` as needed. A suite can
exercise several projects. Its owner is the scope promising the behavior.
The names below `tests/` are local to the suite owner.

For example, using the flat layout, the group and
two applications could have these paths. Both integration and end-to-end
tests exercise Orders and Billing.

```text
Checkout/
    docs/06-acceptance/
    specs/
    verification/
    tests/Checkout.EndToEndTests/
    Orders/
        src/Orders.csproj
        tests/Orders.UnitTests/
        tests/Orders.IntegrationTests/
    Billing/
```

Identify the owner before interpreting `tests/`. The suite belongs to
the scope whose local test root contains it. A fixture inside a test
does not start a project. An unresolved child cannot pass its tests to
its parent.

## Consequences

A transfer moves the project and its tests together. Links relative to
the owner remain stable. Moving a suite alone to another owner's
`tests/` changes the owner inferred from its path. Check the referenced
requirement during review. The list of exercised projects cannot detect
this error.

Check native build and package inputs after moving tests. For example,
a .NET project file can live in `src/` beside a separate `tests/` tree.
The [probes](../../../verification/project-layout.md) show why the
appropriate boundary depends on the ecosystem.

The [review suite](../../../review-adr/tests/README.md) now lives with
its owner. The [eng requirements](../../../eng/docs/03-requirements/first-version.md)
cover project and group lookups.

Nested groups and placement of one native test project containing suites
with different owners remain open.

## Confirmation

Check the [two suites with identical participants](../../06-acceptance/project-groups.md#group-003)
against the example. For the [nested scenario](../../06-acceptance/project-groups.md#group-004),
add `Rules` under `Orders`. Verify that `Rules.Tests` belongs to `Rules`
and that copying its project tree into a test fixture adds no owner.

The [model checks](../../../verification/README.md) cover ownership
assuming the boundaries have been identified. The native probes cover
selected build and package inputs. Automated discovery is pending.

## Related artifacts

- [Group requirements](../../03-requirements/project-groups.md)
- [Documentation layout](../documentation-layout.md#projects-and-tests)
- [Engineering CLI scope](../../../eng/docs/03-requirements/first-version.md)

## Supersession

This supersedes [ADR-0001](0001-locate-tests-by-project-id.md).
[ADR-0007](0007-register-governed-projects-in-pkl.md) addresses source
registration and the removal of category directories.
