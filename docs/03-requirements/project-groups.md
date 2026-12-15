# Project groups

**Requirements draft for review.** A Project Group gives related projects
a scope in which to state and verify shared behavior. A useful question
for a reviewer is which scope promises the behavior if the implementation
moves between projects.

The [behavior model](../../specs/ProjectGroups.tla) and its
[verification cases](../../verification/README.md#project-groups) exercise
the draft independently of the directory layout.

## Intent and constraints

- [Directory Structure and Project Group](../00-human-input/2026-12-14_04_directory-structure-project-group.md)
  raises grouping across source categories in paragraph 2, multiple test
  projects and overlapping coverage in paragraph 3, and shared requirements,
  documentation, acceptance criteria and TLA+ specifications in paragraph 4.
- Agent summary of the 2026-12-15 chat review. The maintainer expects a
  project normally to belong to at most one group and asked for distinct
  terms for ownership and directory layout. In the follow-up they preferred
  the agent's option B, with tests local to each owner, and asked to explore
  a recursive layout. They then proposed a flat tree, questioned encoding
  classifications in paths and allowed explicit metadata where needed.
  They named JSON as an example and also welcomed Pkl. No file format or
  registration scheme was prescribed.
- A **Project Group** answers which projects share responsibility for
  a guarantee. A [layout root](../02-architecture/repository-layout.md#project-paths)
  answers where to resolve source and test paths today. Standalone
  projects need no group.

## GROUP-001

A project may stand alone or have one direct group. A reviewer can find
the group from the project and its members from the group, even across
different kinds and visibility levels. Competing direct memberships need
resolution. A dependency, shared test or joint release confers no membership.

Changing membership alone preserves [native Project IDs](../02-architecture/adr/0003-use-native-project-identities.md#decision)
and leaves [release and publishing](../01-governance/project-classification.md#releases-and-publishing)
decisions independent. Check the [membership scenarios](../06-acceptance/project-groups.md#group-001)
in both directions.

## GROUP-002

A group can own a shared requirement, its acceptance criteria and a
combined TLA+ specification. A reader can follow the requirement to the
participating projects, the property being checked and its evidence.
Each participant can refer back to the same requirement. The group
needs no executable or package of its own.

The participants in a particular interaction can be a subset of the group
and can include external dependencies. Review the [shared guarantee](../06-acceptance/project-groups.md#group-002)
by tracing one scenario across the participating projects.

## GROUP-003

For each test suite, distinguish who owns the requirement under test
from which projects the suite exercises. One owner can have several
native test projects. Each can exercise several source projects, and
several tests can exercise the same source project.

The proposed extension allows a group to own a suite for a shared
requirement. A project's own integration test can still involve other
projects. Compare [tests with identical participants](../06-acceptance/project-groups.md#group-003)
to check that ownership follows the guarantee.

## GROUP-004

**Proposed for nested projects.** Given a stable checkout, a reviewer can
find the owner of a requirement, model, verification input or test at any
supported depth. Asking for a scope's own artifacts excludes those of its
children. An invalid child declaration must never cause its tests to be
attributed to an ancestor.

A nested project keeps its own identity and classification. It shares its
parent's direct group, if any. Reclassifying the project preserves these
ownership relationships even when paths change. A build or package must
not pick up tests or child implementations solely because of nesting.
Check [nested ownership and isolation](../06-acceptance/project-groups.md#group-004)
by varying one boundary at a time.

## GROUP-005

**Proposed for project discovery.** In a stable checkout, a reviewer can
distinguish the projects governed independently from a workspace, build
helpers, test projects and installed copies. Identify the native source
of each Project ID. Competing claims, missing entries and collisions must
be visible. A review comparing two revisions can identify a project that
left governance even if its files still exist.

A change to one support commitment should leave the project's identity,
membership, paths and unrelated commitments intact. A tool selecting a
policy must distinguish an unknown commitment from an explicit private
one. Check the [discovery and policy cases](../06-acceptance/project-groups.md#group-005).

## Decisions still open

- Is a hierarchy of groups needed? If so, an ancestor would be reachable
  through the direct group. The current scenarios need only one level.
- [ADR-0005](../02-architecture/adr/0005-keep-tests-with-their-owner.md)
  explores local tests. [ADR-0007](../02-architecture/adr/0007-register-governed-projects-in-pkl.md)
  explores how to recognize owners and select policy without category
  directories. The [current paths](../02-architecture/repository-layout.md#project-paths)
  still apply.
- If one test project contains suites for different owners, what determines
  its placement? The draft addresses separate test projects and leaves
  that case open.
