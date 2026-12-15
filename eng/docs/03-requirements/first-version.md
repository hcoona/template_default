# First-version requirements

**Draft for review.** The [agreed scope](../README.md#intent-and-constraints)
sets the two commands and the delivery format. The proposed guarantees
below translate existing repository rules into observable outcomes.
Evaluate each command on one stable checkout. A complete catalog can
have zero projects. If it cannot be evaluated in full, the command
cannot establish global uniqueness. Do not report a verified checkout
or a positive owner from partial results. A known registration with
a missing entry is a separate, local defect.

Use the [registered owners](../../../docs/02-architecture/repository-layout.md#project-placement)
and their [local suites](../../../docs/01-governance/project-classification.md#tests).
[Policy selection and comparisons](../../../docs/03-requirements/project-groups.md#group-005)
use these facts elsewhere. Neither requires another first-version command.

## ENG-001

A contributor can use `eng context <path>` on source or a test to locate
its governing project or group, the owner's local test root when present
and relevant guidance. A project lookup identifies the native ID and
entry. A group lookup requires no native entry. Keep project and group
answers distinct even when their names match. A project with no tests
remains discoverable. The entry determines the native ID even when the
directory name differs. A test lookup identifies the same owner as its
owning source or group.

A lookup must never name a missing or ambiguous owner. An unresolved
child cannot pass its tests to a parent. Exercising another project
does not change test ownership. Check [paired lookups](../06-acceptance/first-version.md#eng-001)
against known owners, including [installed copies](../../../docs/02-architecture/apm-packages.md#source-and-consumer).

## ENG-002

A reviewer can use `eng verify projects` to identify missing entries,
roots or entries outside their declared scope, conflicting roots, duplicate
[native identities](../../../docs/01-governance/project-classification.md#reviewing-an-identity)
and ownerless test roots. Report the affected declarations or directories
and distinguish an unusable catalog from individual defects. Verification
must not succeed in either case.

Surface unexplained native candidates for review without promoting them
to project owners. A valid owner can have no tests. On a conforming
checkout each existing suite must resolve through ENG-001 to its unique
owner.

Check the [verification cases](../06-acceptance/first-version.md#eng-002)
independently of agreement between commands.

## ENG-003

A contributor can install the packaged [.NET tool](../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#decision)
and use both commands without running the CLI from its source project.
For local development, the proposed guarantee is that a contributor can
install and run an uncommitted edit without changing the package version
or publishing it. The [installation experiments](../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#confirmation)
show why the check needs to observe which build actually runs.
Check the [installed command](../06-acceptance/first-version.md#eng-003)
in a clean environment.

## Open questions

- With a complete catalog and an unrelated ownerless suite, should ENG-001
  return a valid local answer, include a warning, or fail? ENG-002 must
  still report the orphan.
- What context belongs to a shared path such as the root `apm.yml`?
  Beyond a suite's own instructions, which guidance applies to a lookup?
- Which native formats should the first implementation support? How
  should it distinguish a helper from a candidate needing review, and
  how should it find orphan test roots outside known scopes?
- What diagnostic detail should distinguish unsupported or unreadable
  inputs from invalid declarations? What happens if the checkout changes
  during a command?
