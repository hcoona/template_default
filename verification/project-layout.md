# Project layout probes

Check [GROUP-004](../docs/06-acceptance/project-groups.md#group-004)
in temporary directories. Inspect what a parent project compiles or
packages when it contains its own tests and a nested project.

## C# compile inputs

Use the [repository SDK](../global.json) and plain `Microsoft.NET.Sdk`
projects targeting `net11.0`. Give each project one C# source file. Under `Orders/`, put a
unit test project in `tests/`, a child library in
`Rules/src/` and its tests in the child's `tests/`.
Add a group test outside `Orders/`. Query the application with
`dotnet msbuild <project> -getItem:Compile`.

| Application project and source | Application compile inputs |
| --- | --- |
| `Orders/` | `Orders.cs`, `Unit.cs`, `Rules.cs`, `RulesTest.cs` |
| `Orders/src/` | `Orders.cs` |

Expect the group test to be absent in both cases. The
[SDK include patterns](https://learn.microsoft.com/en-us/dotnet/core/project-sdk/overview#default-includes-and-excludes)
explain which files enter the compile list.

## APM local dependency

Use temporary copies of the [package](../review-adr/src/review-adr/)
and [tests](../review-adr/tests/). In one copy keep the current layout.
In the other, move the package's `apm.yml` and `SKILL.md` to the project
root. Give each copy a fresh [local consumer](../docs/02-architecture/apm-packages.md#second-workspace)
pointing to the package directory.

Run `apm install --no-frozen` and then `apm install --frozen`. Both
should pass. Append a comment to one file and retry the frozen install.
Restore the file before the next case. The lock should stay unchanged.

| Package directory | Consumer receives `tests/test_install.py` | Edit the test | Edit the authored `SKILL.md` |
| --- | --- | --- | --- |
| Project root | Yes | Snapshot mismatch | Snapshot mismatch |
| `src/review-adr/` | No | Pass | Snapshot mismatch |

The [consumer test](../review-adr/tests/test_install.py) covers the
`src/review-adr/` case.

## Python and Node.js archives

Put one module in the project, a test in `tests/`, a document in `docs/`
and a second project with its own test under `Rules/`. Inspect the
archives produced with these minimal manifests.

- With the [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/),
  put `pyproject.toml` at the root and the module in `src/orders/__init__.py`.
  Run `uv build --offline` with the backend available locally. Expect the
  module in both the wheel and source distribution, with no tests,
  document or child project in either.
- With `package.json` at the root and `src/index.js` as the entry, run
  [`pnpm pack`](https://pnpm.io/cli/pack). The default archive includes
  the document, both projects and their tests. Set `"files": ["src"]`
  in the parent manifest and pack again. Expect only the manifest and
  the parent's entry.
