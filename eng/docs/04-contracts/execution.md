# Running the engineering CLI

**Draft for review.** [ADR-0010](../../../docs/02-architecture/adr/0010-evolve-the-catalog-and-eng-together.md#decision)
determines which source to run for repository checks. The build and
installation steps below are proposals tested with a
[disposable tool](../../verification/README.md#execution-probe).
The repository has no `eng` executable or launcher yet.

## Repository checks

For [ENG-004](../03-requirements/first-version.md#eng-004), use one stable
checkout from build through command completion. Select the worktree
containing the caller and preserve the original working directory.
In CI, start from a clean checkout of the exact revision under test.
If the job validates a merge, use that merge revision.

1. Build the CLI from its explicit project path relative to the checkout
   root. Starting the build must work even when the catalog is broken.
   Use the root [SDK selection](../../../global.json). Do not discover
   the CLI by evaluating the catalog or building arbitrary projects.
2. Give [`dotnet build`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-build)
   a fresh private directory outside the checkout for `--artifacts-path`
   and a new subdirectory for `--output`. Require a successful exit and
   the expected assembly. This trades incremental build time for
   isolation from previous outputs, including intermediate files.
3. Run `dotnet` with the absolute path of that assembly and the original
   argument list from the caller's directory. Keep build logs separate
   from command output. Both commands use the selected checkout for
   [catalog evaluation](catalog-evaluation.md) and file observations.
4. Propagate failures at each step. Identify a failed build, missing
   assembly or launch failure before reporting any command result.
   Never retry with an installed `eng`. Remove temporary outputs after
   the process exits, including on failure.

A CI job can build once and run both commands against the same unchanged
inputs. Record the checked-out revision, successful build and exact
assembly invoked in the job log. Retain a digest to identify the assembly
after cleanup. Local edits can differ even when both the revision and
Git's dirty flag agree. The proposal avoids a shared binary cache.

Building the candidate executes its code. Keep validation of changes to
the checks themselves under the [trusted baseline](../../../docs/01-governance/repository-checks.md#where-a-rule-belongs).
The [selection model](../../verification/README.md#checkout-execution)
assumes accurate origins. It cannot establish the integrity of a build.

## Installation

For [ENG-003](../03-requirements/first-version.md#eng-003), use
[`dotnet pack`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-pack)
with fresh artifacts and a local feed containing only the requested
package. [Install](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install)
from that source into a fresh `--tool-path` and run its explicit executable.
Repeat in separate directories for a second build at the same version.
Observe the change on a fixed example and confirm the original installation
still runs its own build. This procedure needs no publication or in-place
update. It exercises package delivery separately from repository checks.
