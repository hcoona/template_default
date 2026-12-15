# Project classification

For each independently governed project, determine its identity, audience
and supported use. These three choices determine its
[source and test paths](../02-architecture/repository-layout.md#project-paths).

## Project identity

Each project has one stable, repository-wide Project ID. Read it from the
native source project and use it to connect the project's requirements,
source and tests. [ADR-0003](../02-architecture/adr/0003-use-native-project-identities.md)
records the choice of identity. The table gives this template's mapping
for each ecosystem.

| Ecosystem | Source of the Project ID | Example |
| --- | --- | --- |
| C# / .NET | [`MSBuildProjectName`](https://learn.microsoft.com/en-us/visualstudio/msbuild/msbuild-reserved-and-well-known-properties) of the owning project, derived from the project filename without its extension | `Clock.Core.csproj` → `Clock.Core` |
| Python | [`[project].name`](https://packaging.python.org/en/latest/specifications/pyproject-toml/) in `pyproject.toml`, using the [normalized distribution name](https://packaging.python.org/en/latest/specifications/name-normalization/) | `Clock_Parser` → `clock-parser` |
| Node.js | [`name`](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#name) in `package.json`, including the scope | `@example/clock` |
| Microsoft APM | Top-level [`name`](https://microsoft.github.io/apm/specs/openapm-v01/) in the authored package's `apm.yml` | `contract-review` |

Identify the owning source project before applying a mapping. For example,
a C# application can build helper libraries in the same workspace. Its
application project file supplies the ID. Give a helper its own repository
identity when it has its own governance boundary.

### Reviewing an identity

1. Confirm there is one unambiguous native source project with a name.
   This template requires a name even for unpublished Node.js projects
   where the native tool permits omission.
2. Resolve the ID using the ecosystem's rules. Check uniqueness across
   all project collections, ecosystems, visibility levels and kinds.
   Python's `Clock_Parser` and `clock.parser` both resolve to `clock-parser`.
3. Compare the ID with the source and test paths. Check for collisions on
   case-insensitive file systems, including paths for future test suites.
4. When the ID changes, migrate the paths and update [references](traceability.md#identifiers-and-references)
   together. Changing visibility or kind alone preserves the ID.

## Audience

- **Public** projects make a support commitment to consumers outside this
  repository. Document the supported entry points and any compatibility
  commitments those consumers can rely on.
- **Private** projects serve this repository or its internal workflows. They
  can still have installable artifacts and internal users with defined support
  needs.

## Delivery contract

| Kind | How consumers use it | What to verify |
| --- | --- | --- |
| `app` | Install and run a CLI or deploy a service. | Installation, execution and applicable upgrade or deployment paths. |
| `lib` | Depend on and integrate a supported API or module. | API compatibility, versioning, package contents and use from a consumer project. |
| `apm` | Install a Microsoft APM bundle for its agent instructions, skills or other resources. | Bundle contents, installation and the behavior of the resources it exposes. |

A CLI distributed through a package registry stays in `app` when execution
is its supported use. An application with internal helper modules stays in
`app`. Give a library its own project when consumers depend on it through an
independently supported contract. This also applies to an application and an
APM bundle with separate support commitments, even if they ship together.

The repository engineering CLI `eng` has an internal audience and an
installation and execution contract, so it belongs in `private/app`. A
maintained APM bundle belongs in `apm` whether this repository installs it
for its own use, supports installation by other repositories, or both. Use
`public` when the project takes on that external support commitment.

## Tests

Group suites by the ID of the project that owns the behavior. For example,
`Clock.Core.Tests.csproj` keeps its native name while exercising the
`Clock.Core` library under `tests/Clock.Core/`. The library's support
commitments determine which consumer scenarios to verify.

For a suite spanning multiple projects, identify the other projects it
exercises in the suite's documentation or configuration. See
[ADR-0001](../02-architecture/adr/0001-locate-tests-by-project-id.md)
for the ownership decision.

## Releases and publishing

Plan releases and distribution separately from project ownership. The
release workflow and its configuration format remain open.

| Scope | Question | What to record |
| --- | --- | --- |
| Project | Who owns the behavior? | Project ID, source and tests. |
| Release | What ships together? | Contributing Project IDs and source revisions, selected artifacts and their versions. |
| Publishing | Where does each artifact go? | The exact artifact, its distribution name, destination and channel. |

A project can have no releases or contribute to several. One project can
produce several artifacts, and one artifact can combine multiple projects.
A release can group independently versioned artifacts. Publishing policy
determines which of them to distribute, to which destinations and with what
permissions. Project visibility and kind alone grant no publishing rights.

For example, `Clock.Core.csproj` has Project ID `Clock.Core`. Its NuGet
[`PackageId`](https://learn.microsoft.com/en-us/nuget/reference/msbuild-targets#pack-target)
could be `Example.Clock`. A release could include that package and a CLI
from a second project, with the package going to a NuGet feed and the CLI
archives going to a download page. Changing the feed or the package version
leaves `tests/Clock.Core/` in place.

A single native declaration can serve both purposes. For example, a Node.js
project can use the same `package.json` for development and distribution.
Changing its `name` then changes both identities. When a separate packaging
manifest supplies the distribution name, only the source project's manifest
determines the Project ID.

## Sources

- **Derived from** [Initial idea, Wave 1](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1), item 1 on governing and installing `eng` as a software project, and [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on locally and externally consumed APM projects.
- **Derived from** the source categories adopted in [ADR-0002](../02-architecture/adr/0002-group-source-by-visibility-and-kind.md). [Initial idea, Wave 2](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-2) raised the dimensions for consideration.
- **Informed by** the [identity review](../02-architecture/adr/0003-use-native-project-identities.md#human-inputs) for the distinction between projects and publishing. The native specifications linked above describe the available names and their semantics.
