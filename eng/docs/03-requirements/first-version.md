# First-version requirements

**Draft for review.** The [agreed scope](../README.md#intent-and-constraints)
sets the two commands and the delivery format. The proposed guarantees
below translate existing repository rules into observable outcomes.
For the ownership cases, assume a readable checkout with supported
declarations and no concurrent edits during a command.
Use the [registered owners](../../../docs/02-architecture/repository-layout.md#project-placement)
and their [local suites](../../../docs/01-governance/project-classification.md#tests).

## ENG-001

A contributor can use `eng context <path>` on source or a test to locate
its governing project or group, the owner's local test root when present
and relevant guidance. A project lookup identifies the native ID and
entry. A group lookup requires no native entry. Keep project and group
answers distinct even when their names match.

A lookup must never name a missing or ambiguous owner. An unresolved
child cannot pass its tests to a parent. Exercising another project
does not change test ownership. Check [paired lookups](../06-acceptance/first-version.md#eng-001)
against known owners, including [installed copies](../../../docs/02-architecture/apm-packages.md#source-and-consumer).

## ENG-002

A reviewer can use `eng verify projects` to identify missing entries,
conflicting roots, duplicate [native identities](../../../docs/01-governance/project-classification.md#reviewing-an-identity)
and ownerless test roots. A violation must be distinguishable from success
and locate the affected declarations or test directory. A valid owner
can have no tests. An existing suite must resolve through ENG-001 to its
unique owner on a conforming checkout.

Check the [verification cases](../06-acceptance/first-version.md#eng-002)
independently of agreement between commands. Comparing inventories across
revisions is a separate [review concern](../../../docs/03-requirements/project-groups.md#group-005).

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

- If a different suite has no owner, should ENG-001 return a valid local
  answer, include a repository warning, or fail? ENG-002 must still report
  the orphan.
- What context belongs to a shared path such as the root `apm.yml`?
  Beyond a suite's own instructions, which guidance applies to a lookup?
- Which native declarations must the first version understand? What
  should users see for an unsupported or unreadable declaration, or for
  a checkout that changes during a command?
