# ADR-0016 — Coordinate native workspaces through the catalog

## Status

Accepted

The maintainer chose the repository-wide direction and division of
responsibility in [the monorepo input](#human-inputs), submitted in
[PR #4](https://github.com/hcoona/template_default/pull/4). The generation
and execution details below are engineering deductions.

## Scope

Repository project registration, dependency maintenance and verification
across all groups, components and joint contracts.

## Sources

### Human inputs

The [December 28 note](../../00-human-input/2026-12-28_01_monorepo.md)
specifies one root workspace for Python and one for JavaScript. Its last
three paragraphs explain the maintenance cost of dependency updates and
the role of Pkl in sharing project structure. [Tool choices, Wave 2](../../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2)
calls for generation from one configuration.

### Prior decisions and constraints

Keep [native tooling](0006-select-the-initial-ecosystem-toolchains.md),
[explicit registration](0009-distinguish-groups-components-and-projects.md),
[typed catalog evaluation](0010-evolve-the-catalog-and-eng-together.md)
and [independent discovery](0014-engineering-authority.md).
[Owner-local suites](0005-keep-tests-with-their-owner.md) still require
their own selection and evidence.

### Agent proposals and research

The agent proposed generating only repeated path settings, comparing them
with the verified inventory, and selecting nested test packages explicitly.
The [workspace cases](../../06-acceptance/workspaces.md) distinguish these
choices from maintaining parallel lists or using the nearest lock.

## Context

A package can be present in the lock and absent from type checking.
A common dependency can also remain vulnerable in a second resolution.
Both mistakes increase the cost of maintaining multiple products.

## Decision drivers

Keep one declaration of shared structure, make upgrades reviewable across
consumers and preserve native package semantics and test isolation.

## Options considered

- A workspace per group makes unrelated upgrades independent but repeats
  dependency resolution across groups. Moving a component can change its graph.
- Manually listing projects in each root tool shares resolution but requires
  synchronized edits even for a directory rename.
- Deriving paths from registration costs a generation step and a drift
  check. It preserves native dependency declarations while allowing each
  consumer to select the relevant paths.

## Decision

Use one repository-wide arrangement per ecosystem. Generate repeated
project structure from Pkl, resolve dependencies with native tools and
check membership against the verified checkout. Apply the
[workspace rules](../workspaces.md) independently of scope membership
and release decisions.

## Consequences

Python members must admit a common workspace resolution. Isolated suites
retain private environments. A nested product manifest can interrupt
upward discovery, so bind the root and package explicitly. A dependency
conflict now requires coordination across the affected projects.
Native project locks in other ecosystems can still require several updates.

## Confirmation

On registration changes, [WORKSPACE-001](../../06-acceptance/workspaces.md#workspace-001)
checks generated selections and membership, including a stale type list.
For an isolated suite, [WORKSPACE-002](../../06-acceptance/workspaces.md#workspace-002)
checks the nested project and rejects the wrong package or lock.
On upgrades, the maintainer [reviews all affected resolutions](../../06-acceptance/workspaces.md#workspace-003)
for remaining incompatible or affected versions. Generated paths cannot
prove that a package is safe, shipped or tested.

## Related artifacts

[Registration](../repository-layout.md#registration) and
[verification procedures](../../../tests/README.md).

## Supersession

No earlier decision is superseded.
