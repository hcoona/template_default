# Project classification

Use the [catalog](../../repoCatalog.pkl) to find the governing scope
and the native projects that implement or test its guarantees.

| Term | What it identifies | Example |
| --- | --- | --- |
| Project Group | Related Projects with shared requirements and tests | `Checkout` |
| Project | An independent owner of requirements, source and support commitments | `Orders` |
| Native project | A build, package or test project declared in its own ecosystem | `Orders.csproj`, `Orders.Rules.csproj` or `Orders.UnitTests.csproj` |

Each native project has one [registered owner](../02-architecture/repository-layout.md#project-placement).
The Project's audience and delivery contract describe what it promises
its consumers.

Check what the manifest declares. Here the root [apm.yml](../../apm.yml)
consumes skills and [pyproject.toml](../../pyproject.toml) configures the
shared script environment. Neither defines a product, build helper or
native test project. The two [skill manifests](../02-architecture/apm-packages.md#source-and-consumer)
each define an installable bundle. A name or publishing flag alone cannot
distinguish these cases.

## Project identity

Each Project has one stable, repository-wide Project ID connecting its
requirements, source and tests. Resolve the ID from the primary entry.
Helpers and tests keep their own native names. They add no Project IDs.
Use the [owner and relative path](traceability.md#identifiers-and-references)
to locate a particular native project at a revision.

| Ecosystem | Source of the Project ID | Example |
| --- | --- | --- |
| C# / .NET | [`MSBuildProjectName`](https://learn.microsoft.com/en-us/visualstudio/msbuild/msbuild-reserved-and-well-known-properties) of the owning project, derived from the project filename without its extension | `Clock.Core.csproj` → `Clock.Core` |
| Python | [`[project].name`](https://packaging.python.org/en/latest/specifications/pyproject-toml/) in `pyproject.toml`, using the [normalized distribution name](https://packaging.python.org/en/latest/specifications/name-normalization/) | `Clock_Parser` → `clock-parser` |
| Node.js | [`name`](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#name) in `package.json`, including the scope | `@example/clock` |
| Microsoft APM | Top-level [`name`](https://microsoft.github.io/apm/specs/openapm-v01/) in the authored package's `apm.yml` | `contract-review` |

### Reviewing an identity

1. Read the [primary entry](../02-architecture/repository-layout.md#project-placement).
   Require a native name even for unpublished Node.js projects.
2. Resolve the ID using the ecosystem's rules. Check uniqueness across the
   whole repository. Python's `Clock_Parser` and `clock.parser` both resolve
   to `clock-parser`. Check case-insensitive root and identity collisions.
3. On a native rename, update [references](traceability.md#identifiers-and-references)
   and the catalog entry if its path changed. A move alone preserves the
   Project ID. A directory can have a different name from its project.

## Audience

Each supported use can have its own audience.

- **Public** means a support commitment to consumers outside this
  repository. Document entry points and compatibility guarantees.
- **Private** means a commitment to the repository or its internal
  workflows. An internal tool can have installable artifacts.

## Delivery contract

| Kind | How consumers use it | What to verify |
| --- | --- | --- |
| `app` | Install and run a CLI or deploy a service. | Installation, execution and applicable upgrade or deployment paths. |
| `lib` | Depend on and integrate a supported API or module. | API compatibility, versioning, package contents and use from a consumer project. |
| `apm` | Install a Microsoft APM bundle for its agent instructions, skills or other resources. | Bundle contents, installation and the behavior of the resources it exposes. |

A package can expose both a public library and a private command.
Record these uses separately under `contracts`. A check requiring an
undeclared commitment should report the missing information. A publishing
flag cannot determine the audience.

A helper becomes a separate Project when it gains an independent
contract, even if all consumers are internal. The [review skills](../02-architecture/apm-packages.md)
are private APM packages. The planned `eng` CLI is a private application.

## Tests

[Keep suites with their owner](../02-architecture/adr/0005-keep-tests-with-their-owner.md).
One project or group can have several test projects. Identify other
participants in the suite's documentation or configuration. Two suites
can [exercise the same projects](../06-acceptance/project-groups.md#group-003)
while checking guarantees owned by different scopes.

Use the suite configuration and native test tooling to identify what
runs. A library such as [Orders.TestUtilities](../06-acceptance/project-groups.md#native-project-registrations)
can share the suites' owner and test directory without defining any tests.
During review, compare the guarantee under test with the directory's
owner. A filename or test runner selection alone cannot establish that
the suite belongs there.

## Releases and publishing

Plan releases and distribution separately from project ownership. The
release workflow and its configuration format remain open.

| Scope | Question | What to record |
| --- | --- | --- |
| Project | Who owns the behavior? | Project ID, source and tests. |
| Release | What ships together? | Contributing Project IDs and source revisions, selected artifacts and their versions. |
| Publishing | Where does each artifact go? | The exact artifact, its distribution name, destination and channel. |

A project can have no releases or contribute several artifacts. One
artifact can combine multiple projects, and a release can group independently
versioned artifacts. Publishing policy determines where each may be distributed.
Visibility and kind alone grant no publishing rights.

For example, the `Clock.Core` project can publish under the NuGet
[`PackageId`](https://learn.microsoft.com/en-us/nuget/reference/msbuild-targets#pack-target)
`Example.Clock`. Changing that package ID preserves the Project ID. When a
Node.js project uses a single `package.json` for source and distribution,
changing `name` changes both identities.

## Sources

- **Derived from** [Initial idea, Wave 1](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1), item 1 on governing and installing `eng` as a software project, and [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on locally and externally consumed APM projects.
- **Derived from** [ADR-0007](../02-architecture/adr/0007-register-governed-projects-in-pkl.md) on native names and commitments and [ADR-0008](../02-architecture/adr/0008-register-native-projects-with-their-owners.md) on ownership. [Initial idea, Wave 2](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-2) raised the dimensions for consideration.
- **Informed by** the [identity review](../02-architecture/adr/0003-use-native-project-identities.md#human-inputs) for the distinction between projects and publishing. The native specifications linked above describe the available names and their semantics.
