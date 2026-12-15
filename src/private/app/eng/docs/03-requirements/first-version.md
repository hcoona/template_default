# First-version requirements

**Draft for review.** The [agreed scope](../README.md#intent-and-constraints)
sets the two commands and the delivery format. The proposed guarantees
below translate existing repository rules into observable outcomes.
For the ownership cases, assume a readable checkout with supported
declarations and no concurrent edits during a command.

## ENG-001

A contributor can use `eng context <path>` on a project's source or tests
to identify the same owner, locate its source and existing tests, and
find the relevant guidance. A lookup must never attribute a suite to a
project when the suite has no owner or several competing owners.

Derived from the [test ownership decision](../../../../../../docs/02-architecture/adr/0001-locate-tests-by-project-id.md#decision)
and the [source and consumer distinction](../../../../../../docs/02-architecture/apm-packages.md#source-and-consumer).
Check [paired lookups](../06-acceptance/first-version.md#eng-001) against
known owners and vary visibility, installed copies and competing claims.

## ENG-002

A reviewer can use `eng verify projects` to tell whether the checkout
meets the [identity](../../../../../../docs/01-governance/project-classification.md#reviewing-an-identity),
[placement](../../../../../../docs/02-architecture/repository-layout.md#project-placement)
and [collection](../../../../../../docs/02-architecture/repository-layout.md#nested-projects)
rules. A violation must be distinguishable from success and identify
the affected project or suite. On a conforming checkout, every test
suite must resolve through ENG-001 to its unique owner.

Check the [ownership cases](../06-acceptance/first-version.md#eng-002)
by varying one fact at a time. Compare results with the repository
rules independently of agreement between the commands.

## ENG-003

A contributor can install the packaged [.NET tool](../../../../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#decision)
and use both commands without running the CLI from its source project.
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
- Should ENG-003 also guarantee that a locally rebuilt package with the
  same version runs the edited code? The [prototype observations](../../../../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#confirmation)
  show why that needs a separate check.
