# Project layout probes

On 2026-12-15, temporary Linux x64 checkouts tested the
[isolation case](../docs/06-acceptance/project-groups.md#group-004) for
[ADR-0005](../docs/02-architecture/adr/0005-keep-tests-with-their-owner.md).
Each comparison used the same local tests. The question was whether the
parent consumed files belonging to its tests or children implicitly.

## C# compile inputs

Use .NET SDK 11.0.101 and plain `Microsoft.NET.Sdk` projects targeting
`net11.0`. Give each project one C# source file. Under `Orders/`, put a
unit test project in `tests/`, a child library in
`projects/public/lib/Rules/src/` and its tests in the child's `tests/`.
Add a group test outside `Orders/`. Query the application with
`dotnet msbuild <project> -getItem:Compile`.

| Application project and source | Application compile inputs |
| --- | --- |
| `Orders/` | `Orders.cs`, `Unit.cs`, `Rules.cs`, `RulesTest.cs` |
| `Orders/src/` | `Orders.cs` |

The group test was absent in both cases. The
[SDK include patterns](https://learn.microsoft.com/en-us/dotnet/core/project-sdk/overview#default-includes-and-excludes)
explain the result. The probe inspected evaluated items only.

## APM local dependency

Copy the `review-adr` source package and installation suite from revision
`2ec58f2` to a temporary project. Put the suite in `tests/`. Point a
fresh consumer at the directory containing `apm.yml` and `.apm/`.
Use APM 0.40.3 to create a lock with `apm install --no-frozen` and check
the unchanged copy with [`apm install --frozen`](https://microsoft.github.io/apm/reference/cli/install/).
Append a comment to one file, retry the frozen install and restore the file
before the next case.

| Package directory | Edit `tests/install.sh` | Edit the authored `SKILL.md` |
| --- | --- | --- |
| Project root | Snapshot mismatch | Snapshot mismatch |
| Project's `src/` | Pass | Snapshot mismatch |

Both unchanged installs passed. The lock stayed unchanged across the
frozen runs. The probe checked the package snapshot only.

## Python and Node.js archives

Put one module in the project, a test in `tests/`, a document in `docs/`
and a second project with its own test under `projects/private/lib/rules/`.
Run the following commands in temporary copies and inspect archive members.

- Python 3.14.10 and uv 0.13.13. Use the [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/)
  with `src/orders/__init__.py`. With `pyproject.toml` at the project root,
  `uv build --offline` included the intended module in the wheel and source
  distribution. Neither included the tests, document or child project.
- Node.js 26.13.1 and pnpm 12.29.0. Use [`pnpm pack`](https://pnpm.io/cli/pack)
  with `package.json` at the project root and an entry in `src/index.js`.
  The default archive included both projects, their tests and the document.
  Adding `"files": ["src"]` to the parent manifest left just the manifest
  and the intended entry. Moving the entire package under its own `src/`
  also isolated it.

These results cover the sample manifests. Workspace discovery, installed
consumers of the archives and repository-wide policy selection need
separate checks.
