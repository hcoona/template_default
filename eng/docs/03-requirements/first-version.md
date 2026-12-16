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

### Path boundaries

Accept an existing file or directory in the current checkout. Resolve
relative arguments from the caller's working directory. An absolute
path to the same location yields the same answer. Use the spelling on
disk. A name that the filesystem cannot resolve is a failed lookup.

For this first version, use paths that stay inside the checkout without
crossing a symbolic link or Windows junction below its root. Check the
whole route, including the last component. A later `..` cannot cancel a
missing component, a link or an excursion outside the checkout. Report
the failing component and withhold the owner and guidance. An ordinary
path to the target can still succeed. This keeps one location for both
ownership and inherited instructions. The [filesystem probes](../../verification/README.md#filesystem-observations)
show how these can diverge through an alias.

For ordinary files and directories, take the deepest registered root
enclosing the location, comparing whole path components. Include the
queried directory itself. Establish that boundary before checking the
owner's identity. A broken or disputed child still separates its files
from the parent. A root with a [case collision](../../../docs/01-governance/project-classification.md#reviewing-an-identity)
cannot supply a unique owner even on a case-sensitive filesystem.
Only the owner's direct `tests/` is its local test root.

### Lookup outcomes

For an ownership query, distinguish the answer for the path from the
[checkout verdict](#eng-002).

| Condition | Expected result |
| --- | --- |
| A competing claim could be hidden, or the requested owner is missing or ambiguous | Fail the lookup, give the reason and withhold the owner. |
| The path and owner are unambiguous, but another check fails project verification | Return the owner and its usable test root if present. The lookup succeeds with a warning identifying the defect. |
| The owner is unique and the checkout passes project verification | Return the same local answer without a warning. |

Exercising another project does not change test ownership. A workspace
manifest and a known [deployed copy](../../../docs/02-architecture/apm-packages.md#source-and-consumer)
have identifiable roles without a project or group owner. Report that
role for a direct query. A lookup of an [orphaned or unresolved test
location](#test-locations) or a missing, unregistered, multiply claimed
or misplaced native project must identify the problem and withhold the
owner even when the enclosing directory has an unambiguous owner.

### Guidance

List authored `AGENTS.md` paths in order from the repository root down to
the queried directory or file's parent. Crossing into a child keeps
enclosing instructions. For a query at or below the owner's local test
root, also list its `tests/README.md` if present. Exclude sibling
instructions and those inside installed copies. If a guidance file is
linked or unreadable, identify the gap without following it or claiming
complete guidance. A guidance gap alone has no effect on project
verification. Report locations without running skills, hooks or review
tasks. Check the [path scenarios](../06-acceptance/first-version.md#path-boundaries)
and [paired lookups](../06-acceptance/first-version.md#eng-001).

## ENG-002

A reviewer can use `eng verify projects` to identify missing entries,
roots or entries outside their declared scope, conflicting roots, duplicate
[native identities](../../../docs/01-governance/project-classification.md#reviewing-an-identity)
and ownerless test roots. Report the affected declarations or directories
and distinguish an unusable catalog from individual defects. Verification
must not succeed in either case.

A valid owner can have no tests. On a conforming checkout each existing
suite must resolve through ENG-001 to its unique owner.

Check [nested boundaries](../../../docs/03-requirements/project-groups.md#group-004)
across the complete catalog. Reject a root at another owner's immediate
`tests/` and a Project whose declared direct group disagrees with its
enclosing group or parent Project. Keep the offending boundary visible
but withhold its owner. Omit a conflicting test root from the enclosing
owner's answer and identify the conflict. Check the
[catalog boundary cases](../06-acceptance/first-version.md#catalog-boundaries).

Apply the [path boundary check](#path-boundaries) to registered roots,
native declarations and local test roots. A link in any of those paths
fails verification. A linked primary entry cannot supply an ID. A linked
test root cannot supply a suite. Do not descend into directory links
during discovery or treat an unrelated link as a project defect.

### Test locations

Apply [owner-local placement](../../../docs/02-architecture/adr/0005-keep-tests-with-their-owner.md#decision)
before interpreting test names. An owner's direct `tests/` counts even
when it contains only manual cases. A second `tests/` within that suite
adds no test root. A separately registered child starts its own boundary,
even if its entry is invalid. Inspect native files independently in all
of these locations.

For an authored `tests/` elsewhere, use the strongest available evidence
after accounting for [copies and fixtures](#copies-and-fixtures).

| Evidence in the first version | Result |
| --- | --- |
| A literal pytest `testpaths` entry names this directory, or it contains a project explicitly declaring `MSTest.Sdk` or unconditional `IsTestProject=true` | Report a suite with no direct owner. The selecting project cannot claim it by reference. |
| Only a possible test is visible, such as `test_example.py` | Report the location as unresolved. Give the reviewer the path and the signal that needs checking. |
| Only the directory name suggests testing | Infer no suite. Ordinary data can live in a directory named `tests`. |

The proposed filename signals are `test_*.py`, `*_test.py` and files
ending in `.test.js`, `.spec.js`, `.test.ts` or `.spec.ts`. Keep evidence
within the same boundary. A confirmed orphan and an unresolved location
both fail verification and block ownership lookups there. The dispute
stops at a separately registered boundary. Other valid owners remain
discoverable with a warning.

Leave test selection to the native tools. Never execute a runner,
import a test module or evaluate build logic to decide ownership.
Review manual suites outside known scopes, dynamic selection and other
naming conventions against the requirement under test. See the
[placement scenarios](../06-acceptance/first-version.md#test-locations).

### Discovery

Compare the [registered native projects](../../../docs/03-requirements/project-groups.md#discovery)
with native projects observed independently in the checkout. Inspect
authored `*.csproj`, `pyproject.toml`, `package.json` and `apm.yml`
files, including nested declarations, tracked files and non-ignored local
additions. Check the whole snapshot so an omission stays visible after
the introducing change.

Establish what each file represents independently of its registration.
Report the path and the evidence behind any failure.

| Finding | Effect on verification |
| --- | --- |
| Native project | Require exactly one registration at its owner. Report a missing registration even inside a registered parent. |
| Configuration, copy or input only | No registration is needed. Reject a registration that points here, even if the file contains a usable name. |
| Unresolved | Fail verification as incomplete. Identify unreadable, malformed, unsupported or conflicting evidence. Neither adding a registration nor ignoring the file resolves the uncertainty. |

If enumeration fails, identify the affected scope and fail verification
as incomplete. Only a complete scan can establish that a registered path
is missing. An observed but unresolved file is present. Its direct lookup
withholds the owner. A defect elsewhere preserves a known local answer
with a warning unless it could hide a competing claim.

### Native declarations

Apply these criteria to authored files after accounting for
[copies and fixtures](#copies-and-fixtures). Discovery covers these four
formats. A successful check makes no claim about projects declared by
other means. The [native tool probes](../../verification/native-discovery.md)
show why a name, a private flag or a dependency reference alone cannot
settle ownership.

| File | Evidence for a native project | Cases to distinguish |
| --- | --- | --- |
| `*.csproj` | An MSBuild `Project` document, even without an SDK attribute or an incoming reference. | A malformed document or unexpected root is unresolved. |
| `pyproject.toml` | A `[project]` table unless it describes only a shared tool environment. An application or build target counts even when uv skips installation. | Tool settings or dependency groups alone are configuration. A build backend alone leaves the project's purpose unresolved. |
| `package.json` | A named package, including a private one, unless it only manages workspace members. An entry point such as `exports`, `main` or `bin` also identifies a package. | A `type` setting alone is configuration. A workspace root can also ship its own package. |
| `apm.yml` | The manifest belongs to an authored bundle with a sibling `SKILL.md` or authored APM primitives. | A workspace that only selects dependencies and deployment targets is a consumer. A bundle can have dependencies too. |

Check the owner against the local boundary, including a group's own
tests. Reject a claim by a parent across a nested Project boundary.
Only a primary entry must supply a [Project ID](../../../docs/01-governance/project-classification.md#project-identity).
Verification requires no distinction between helpers and test projects
and selects no tests to run. Discovery must leave the checkout unchanged
and must not execute candidate project code.

### Shared configuration

Treat tool settings alone as configuration. For a named environment,
require positive evidence of shared use.

| Shared use | Observable evidence |
| --- | --- |
| [Repository scripts](../../../docs/01-governance/repository-checks.md#repository-scripts) | The [environment](../../../pyproject.toml) supplies development groups and shared tool settings, disables packaging and limits project metadata to name, version and interpreter constraint. |
| Node.js workspace | A private workspace explicitly selects members and supplies only workspace configuration and development tooling. |
| [APM consumer](../../../docs/02-architecture/apm-packages.md#source-and-consumer) | The manifest selects dependencies and deployment targets. The authored bundles live elsewhere. |

Check for independent project use first. A package export, application
entry point or authored bundle keeps its registration obligation.
Location, `private` and `package = false` alone grant no exemption.
Report unresolved evidence when the role cannot be established.

The maintainer reviews uses that the checkout cannot distinguish, such
as running an application from a shared environment through an external
command. An unchanged manifest can acquire a new purpose. Express that
use in the native project and update its registration together. A
successful scan cannot establish exclusive use outside its observations.

### Copies and fixtures

Exclude one file when its origin accounts for that exact path, its
current contents and a single active source or established input role.
For instance, compare a deployed skill file with its project-relative
path, active owner and digest in the [APM lock](../../../apm.lock.yaml).
An unrelated record, a matching filename or identical bytes at another
path leave the file subject to ordinary discovery.

If a record for that path is stale, incomplete or disputed, report the
file as unresolved. Do the same when independent evidence shows an
authored project at a claimed copy or input. Never extend an exclusion
to an entire directory. An ignored deployment need not exist for
verification. A direct lookup still needs current evidence to call it a
copy. Check installation integrity separately with [APM](../../../docs/02-architecture/apm-packages.md#install-and-update).

Test data can intentionally be malformed. Excluding a fixture requires
reproducible evidence of its data-only role. A test reading the file or
[embedding it as a resource](../../verification/native-discovery.md#msbuild)
proves one use. Review other uses, including build references. A review
comment cannot change what a fresh checkout establishes. Without a
checkable record the ordinary discovery rules apply. A suite can keep a
template such as `Orders.csproj.in` and materialize the native filename
in a temporary test directory.

Check the [discovery cases](../06-acceptance/first-version.md#discovery)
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
- What diagnostic detail should distinguish unsupported or unreadable
  inputs from invalid declarations? What happens if the checkout changes
  during a command?
