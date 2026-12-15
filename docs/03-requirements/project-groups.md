# Project groups

A Project Group gives related projects a scope in which to state and
verify shared behavior. A reviewer should be able to identify whose
promise is under test even if the implementation moves between projects.

The [acceptance scenarios](../06-acceptance/project-groups.md) describe
observable outcomes. The [verification guide](../../verification/README.md)
distinguishes model coverage, tool experiments and remaining checks.

## Intent and constraints

[Directory structure, Wave 1](../00-human-input/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-1),
paragraphs 2–4, describes groups spanning project categories, overlapping
test coverage and shared specifications. [Wave 2](../00-human-input/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-2)
asks whether metadata can change independently of paths.

Agent summary of the 2026-12-15 review. The maintainer expects at most
one direct group per project, proposed a flat tree and accepted the
agent's proposals for [owner-local tests](../02-architecture/adr/0005-keep-tests-with-their-owner.md)
and a [Pkl catalog](../02-architecture/adr/0007-register-governed-projects-in-pkl.md)
with native IDs and separate support commitments.

## GROUP-001

A project may stand alone or have one direct group. A reviewer can find
the group from the project and its members from the group, even across
different uses and audiences. Competing direct memberships need
resolution. A dependency, shared test or joint release confers no membership.

Changing membership alone preserves [native Project IDs](../01-governance/project-classification.md#project-identity)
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

A group can own a suite for a shared requirement. A project's own
integration test can still involve other projects. Compare
[tests with identical participants](../06-acceptance/project-groups.md#group-003)
to check that ownership follows the guarantee.

## GROUP-004

Given a stable checkout, a reviewer can find the owner of a requirement,
model, verification input or test at any supported depth. Asking for a
scope's own artifacts excludes those of its children. An invalid child
declaration must never cause its tests to be attributed to an ancestor.

A nested project keeps its own identity and support commitments. It shares its
parent's direct group, if any. Changing a support commitment leaves
ownership and paths intact. A build or package must not pick up tests
or child implementations solely because of nesting.
Check [nested ownership and isolation](../06-acceptance/project-groups.md#group-004)
by varying one boundary at a time.

## GROUP-005

### Discovery

Use [project registration](../02-architecture/repository-layout.md#project-placement)
to determine which source projects are independent. A group needs no product.
A missing entry, competing root or duplicate ID prevents a clean result.

Look for native declarations independently of the catalog, including inside
registered projects. Each declaration needs one ownership classification.
It supplies a registered project's identity or serves only a supporting
role, such as a workspace manifest, helper, test project or fixture.
A registered entry can also configure a workspace. Installed copies add
no owners. A candidate's location under an existing owner alone cannot
explain it.

The maintainer decides whether an ambiguous candidate has an independent
contract. The [CLI proposal](../../eng/docs/03-requirements/first-version.md#discovery)
defines the result while that question is open.

### Support commitments

Identify the audience separately for each supported use. Changing one
commitment leaves the project's identity, membership, paths and other
commitments intact. A check requiring an undeclared audience must expose
the gap. A missing value grants no private or public classification.
Project selection alone cannot identify individual build inputs.

### Comparing revisions

Compare two complete, valid inventories of registered owners by native
Project ID. An unexplained file can require review even when both sets
of registered IDs are known. Changing only the path, group or audience
must not report a removal. Surface IDs that disappear, including those
of children whose files remain under a parent. Report an inconclusive
comparison if either inventory cannot be established. A single checkout
cannot prove that a registration was removed.

Check the [three sets of cases](../06-acceptance/project-groups.md#group-005).
The [catalog model](../../verification/README.md#project-discovery)
covers commitments and comparisons after discovery.

## Decisions still open

- Is a hierarchy of groups needed? If so, an ancestor would be reachable
  through the direct group. The current scenarios need only one level.
- If one test project contains suites for different owners, what determines
  its placement? The current examples use one owner per test project.
