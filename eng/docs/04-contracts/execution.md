# Running the engineering CLI

**Draft for review.** Keep using an installed `eng` across branch
switches when its build inputs still match. A [disposable reader](../../verification/README.md#execution-probe)
demonstrates reuse. The CLI remains to be implemented.

## Repository checks

[ADR-0010](../../../docs/02-architecture/adr/0010-evolve-the-catalog-and-eng-together.md#decision)
uses the selected checkout to determine which rules and data apply.

| Question | Inputs | When to act |
| --- | --- | --- |
| Which executable can run? | The CLI's source, effective build configuration and dependencies, including shared inputs outside its directory | Reuse a matching installation or direct build. Select another artifact or build only when a match is unavailable. |
| Which files does the command read? | The caller's current catalog, schema, export, project files and guidance | Evaluate the [typed export](catalog-evaluation.md) and inspect the relevant files on every invocation. |

For [ENG-004](../03-requirements/first-version.md#eng-004), the caller
selects the tool. For example, a known installation still matches after
a change limited to project registrations. A change to the meaning of
a catalog field must include any necessary reader changes. A local
edit to a compiled validation rule alone can make the installation stale.

A commit ID and a clean or dirty flag can conceal different local
edits. A shared package version and successful decoding can conceal
different validation logic.
If the caller cannot establish a match, report that uncertainty or
explicitly obtain a matching build before relying on the result.
The [model](../../verification/README.md#checkout-execution) assumes
this evidence. Automatic detection and cache management remain open.

Run the selected executable from the original working directory with
the original arguments. Keep the checkout stable during the command.
Switching checkouts triggers no build or installation. Report launch
failures without retrying a different executable on the search path.

## Building on demand

When developing `eng` or preparing a check without a matching artifact,
build the explicit CLI project from the root with the [selected SDK](../../../global.json).
The project path must be available even when catalog evaluation fails.

Give [`dotnet build`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-build)
a fresh private directory outside the checkout for `--artifacts-path`
and a new subdirectory for `--output` to isolate this build from stale
intermediates. Require a successful exit and the expected assembly.
Run `dotnet` with its absolute path. Keep build logs separate and stop
on failure. Reuse the output for matching checks before removing it.
The installed tool stays intact.

In CI, validate the exact candidate, including a merge revision when
applicable. Use a known matching artifact or build once for the job.
Record the revision under test, launch path and digests of the tool
files used, including the entry assembly, runtime configuration and
dependencies. [Two installations](../../verification/README.md#execution-probe)
can have identical launchers and run different assemblies.
Keep changes to the checks themselves subject to the [trusted baseline](../../../docs/01-governance/repository-checks.md#where-a-rule-belongs).

## Installation

To test [ENG-003](../03-requirements/first-version.md#eng-003) explicitly, use
[`dotnet pack`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-pack)
with fresh artifacts and a local feed containing only the requested
package. [Install](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install)
from that source into a fresh `--tool-path` and run its explicit executable.
Repeat in separate directories for a second build at the same version.
Observe the change on a fixed example and confirm the original installation
still runs its own build. This procedure needs no publication or in-place
update. It exercises package delivery separately from repository checks.
