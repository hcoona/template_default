# First-version requirements

**Draft for review.** The [agreed scope](../README.md#intent-and-constraints)
sets the two commands and the delivery format. The proposed guarantees
below translate existing repository rules into observable outcomes.
Evaluate each command on one stable checkout. A complete catalog can
have zero projects. If catalog evaluation fails or a read failure could
hide a competing claim, neither command can establish uniqueness.
Distinguish this from a registered entry that is known to be missing
or invalid and supplies no usable ID.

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

For a native declaration, identify the exact registered file, its owner
and whether it supplies the Project ID. A group test returns the group,
even if it exercises several members. A suite without a separate native
project still resolves through its local test root. A file under
`tests/` can support a suite without containing runnable tests.

### Lookup outcomes

For an ownership query, distinguish the answer for the path from the
[checkout verdict](#eng-002).

| Condition | Expected result |
| --- | --- |
| A competing claim could be hidden, or the requested owner is missing or ambiguous | Fail the lookup, give the reason and withhold the owner. |
| The owner is unique, but a defect elsewhere fails project verification | Return the owner and its test root if present. The lookup succeeds with a warning identifying the unrelated defect. |
| The owner is unique and the checkout passes project verification | Return the same local answer without a warning. |

An unresolved child cannot pass its tests to a parent. Exercising another
project does not change test ownership. A workspace manifest and a known
[deployed copy](../../../docs/02-architecture/apm-packages.md#source-and-consumer)
have identifiable roles without a project or group owner. Report that
role for a direct query. An orphaned test is a lookup failure. Withhold
the owner for a missing, unregistered, multiply claimed or misplaced
native project. A lookup of its declaration must identify the error
even when the enclosing directory has an unambiguous owner.

### Guidance

List authored `AGENTS.md` paths from the repository root down to the
queried directory or file's parent. Include the suite's `README.md` for
a test when present. Exclude sibling instructions and those inside
installed copies. Report the locations without running skills, hooks
or review tasks. Check the
[paired lookups and guidance cases](../06-acceptance/first-version.md#eng-001).

## ENG-002

A reviewer can use `eng verify projects` to identify missing entries,
roots or entries outside their declared scope, conflicting roots, duplicate
[native identities](../../../docs/01-governance/project-classification.md#reviewing-an-identity)
and ownerless test roots. Report the affected declarations or directories
and distinguish an unusable catalog from individual defects. Verification
must not succeed in either case.

A valid owner can have no tests. On a conforming checkout each existing
suite must resolve through ENG-001 to its unique owner.

### Discovery

Compare the [registered native projects](../../../docs/03-requirements/project-groups.md#discovery)
with native projects observed independently in the checkout. Inspect
authored `*.csproj`, `pyproject.toml`, `package.json` and `apm.yml`
files, including nested declarations, tracked files and non-ignored local
additions. Check the whole snapshot so an omission stays visible after
the introducing change.

- Require one registration for every native project.
  Verify each registration against the file and its owner. A valid
  primary entry cannot cover another project in the same directory.
  A project's private flag or use as a dependency changes none of these
  checks.
- A tool configuration, workspace consumer, fixture used only as input
  or installed or generated copy needs no registration. A project that
  also configures a workspace still needs one. A directory name alone
  cannot establish that a file is a fixture.
- Report omitted, missing or conflicting registrations by path. Check
  each owner against the local boundary, including a group's own tests.
  Reject a claim by a parent across a nested Project boundary. Only
  a primary entry supplies a Project ID. Verification requires no
  classification of additional projects by purpose.
- If a candidate cannot be classified or a scan cannot finish, report
  the file or unreadable scope and fail verification as incomplete.
  An incomplete scan cannot establish that an unseen file was deleted.

A discovery defect elsewhere leaves an established local answer
available with a warning, unless it could hide a competing claim.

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

- Which other shared paths and guidance sources should ENG-001 recognize
  beyond the [initial cases](#guidance)?
- Which observations distinguish a native project from a configuration
  or fixture in each ecosystem? How should orphan test roots outside
  known scopes be recognized?
- What diagnostic detail should distinguish unsupported or unreadable
  inputs from invalid declarations? What happens if the checkout changes
  during a command?
