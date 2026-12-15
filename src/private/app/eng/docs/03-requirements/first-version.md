# First-version requirements

**Draft for review.** The [agreed scope](../README.md#intent-and-constraints)
sets the two commands and the delivery format. The proposed guarantees
below translate existing repository rules into observable outcomes.
For the ownership cases, assume a readable checkout with supported
declarations and no concurrent edits during a command.
ENG-001 and ENG-002 cover project-owned tests under the current rules.
The [model checks](../../verification/README.md) cover their root directories.
[Group-owned tests](../../../../../../docs/03-requirements/project-groups.md#group-003)
are a separate proposal.

## ENG-001

A contributor can use `eng context <path>` on source or any test project
under its test root to identify the same owner, locate its source and
test root, and find the relevant guidance. Exercising another project
does not change this ownership. A lookup must never assert an owner
for a missing or ambiguous match. An ID must identify a single project
across the repository. The source and its tests must share a
[layout root](../../../../../../docs/02-architecture/repository-layout.md#project-paths).

Derived from the [test ownership decision](../../../../../../docs/02-architecture/adr/0001-locate-tests-by-project-id.md#decision)
and the [source and consumer distinction](../../../../../../docs/02-architecture/apm-packages.md#source-and-consumer).
Check [paired lookups](../06-acceptance/first-version.md#eng-001) against
known owners and vary visibility, installed copies and competing claims.

## ENG-002

A reviewer can use `eng verify projects` to tell whether the checkout
meets the [identity](../../../../../../docs/01-governance/project-classification.md#reviewing-an-identity),
[placement](../../../../../../docs/02-architecture/repository-layout.md#project-placement)
and [nested layout](../../../../../../docs/02-architecture/repository-layout.md#nested-projects)
rules. A violation must be distinguishable from success and identify
the affected project or test root. On a conforming checkout, every
project-owned test root must resolve through ENG-001 to its unique
source owner. A project can exist without tests.

Check the [ownership cases](../06-acceptance/first-version.md#eng-002)
by varying one fact at a time. Compare results with the repository
rules independently of agreement between the commands.

## ENG-003

A contributor can install the packaged [.NET tool](../../../../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#decision)
and use both commands without running the CLI from its source project.
For local development, the proposed guarantee is that a contributor can
install and run an uncommitted edit without changing the package version
or publishing it. The [installation experiments](../../../../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#confirmation)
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
