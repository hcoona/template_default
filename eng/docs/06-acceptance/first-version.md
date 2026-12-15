# First-version acceptance scenarios

**Draft.** These outcomes await an implementation. Start with a checkout
containing the [catalog](../../../projects.pkl), [authored package](../../../review-adr/src/review-adr/apm.yml),
[test suite](../../../review-adr/tests/README.md) and [workspace manifest](../../../apm.yml).
Vary one fact at a time.

## ENG-001

Compare `eng context review-adr/src/review-adr/apm.yml` with
`eng context review-adr/tests/install.sh` for [project lookup](../03-requirements/first-version.md#eng-001).

| Case | Expected observation |
| --- | --- |
| Source and test | Both identify project `review-adr` and `review-adr/tests/`. The test lookup points to the suite's `README.md`. |
| Remove the suite | The package still has an owner and no existing suite. |
| Install the skill in the workspace | Both lookups still identify the authored package. |
| Change the outer directory name, catalog key and workspace path | The test lookup follows the move. The native ID stays `review-adr`. |
| Delete the package entry but keep the suite | No attribution to a missing project or the workspace. |
| Add another project claiming `review-adr` | Neither project is a unique owner for the test. |

In the [group example](../../../docs/06-acceptance/project-groups.md#group-003),
both projects under `Checkout/Orders/tests/` belong to Orders. The
end-to-end suite under `Checkout/tests/` belongs to the group even if a
member's native ID is also `Checkout`. Breaking a child entry must never
attribute its suite to the group.

## ENG-002

Run `eng verify projects` for [repository verification](../03-requirements/first-version.md#eng-002).

| Case | Expected observation |
| --- | --- |
| Original example with or without installation or tests | Verification succeeds. The workspace and deployed skill add no source owners. |
| Change the package name to an unused native ID | The new ID resolves. Keeping the directory name is valid. |
| Register the same root independently and under a group | Report the competing registrations. |
| Declare the same native ID in two groups | Report both owners, even when each has a distinct test directory. |
| Add two project roots that differ only in case | Report the potential filesystem collision. |
| Remove the registered file, leaving a helper project | Report the missing entry. The helper cannot replace it. |
| Add `Unowned/tests/test.sh` outside registered scopes | Report the unowned suite. |

Check that two native test projects under Orders create no new source
IDs. Compare the [catalog cases](../../../docs/06-acceptance/project-groups.md#group-005)
including scoped names and Python normalization.

## ENG-003

For [tool delivery](../03-requirements/first-version.md#eng-003),
start with a compatible .NET SDK, the tool package, the original example
and no existing `eng` installation. Install the package as a .NET tool.
Run the source and test lookups and repository verification using the
installed executable. Expect the original results above.

For the proposed local development case, make an observable edit to
the tool and rebuild it without committing, changing the package version
or publishing it. After installing that build, the executable must show
the edited behavior. An unchanged version string alone cannot establish
which build ran.
