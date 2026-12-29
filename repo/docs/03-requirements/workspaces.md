# Workspace maintenance

Basis: [Maintainer's monorepo input](../00-human-input/2026-12-28_01_monorepo.md), [tool choices, Wave 2](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) and [version management](../00-human-input/2026-12-14_03_dependency-version-management.md).

The maintainer asks for native management across the whole repository
and central coordination of repeated project structure. The rules below
apply that direction to registration, dependency changes and local checks.

## WORKSPACE-001

After adding, moving or removing a project, a contributor must be able to
derive the root uv and pnpm members from the same registrations used for
ownership. Include helpers, samples and test projects across all owners.
Root tooling and fixture templates do not add members. Keep cross-tool
file selections consistent without making every tool consume every path.

Require a single root lock per active workspace. An omitted project,
extra member, nested workspace or stale generated selection must be visible
even if no test in the affected project runs. Preserve separate verification
of native declarations and actual test coverage.

## WORKSPACE-002

When an owner runs an isolated Python suite, resolve the test project
from the root lock in a fresh environment. A passing root suite or a
local lock cannot stand in for that member. Preserve the suite's working
directory, independent collection and execution evidence.

## WORKSPACE-003

A maintainer updating a shared dependency must be able to identify the
affected consumers and review all effective resolutions together, even
when an ecosystem locks per project. Preserve each component's supported
targets and independent release contract. Report incompatible constraints
and unresolved vulnerable versions rather than treating a successful
restore as evidence of remediation.
