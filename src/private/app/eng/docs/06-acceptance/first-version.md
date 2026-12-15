# First-version acceptance scenarios

**Draft.** These are expected outcomes for review. No scenario has run
against `eng`. Start each ownership case from a small example containing
the [authored package](../../../../apm/review-adr/apm.yml), its
[test suite](../../../../../../tests/review-adr/README.md) and
the [workspace manifest](../../../../../../apm.yml). Vary that example
in isolation.

## ENG-001

For [project lookup](../03-requirements/first-version.md#eng-001),
compare `eng context src/private/apm/review-adr/apm.yml` with
`eng context tests/review-adr/install.sh`.

| Case | Expected observation |
| --- | --- |
| Source and test | Both identify `review-adr`, `src/private/apm/review-adr/` and `tests/review-adr/`. The test lookup points to the suite's `README.md`. |
| Remove the entire suite | The source lookup still identifies the owner and lists no existing suite. |
| Install the skill in the workspace | The same lookups still identify the authored package. |
| Move the package to `src/public/apm/review-adr/` and update the workspace reference | The test lookup identifies the new source location and the same owner. |
| Remove the package but keep the suite | The test lookup cannot attribute the suite to the workspace or a missing project. |
| Add a second source project claiming `review-adr` | The test lookup cannot claim that either project uniquely owns the test. |
| Move the suite alone under a nested layout root | The lookup cannot attribute the nested suite to a project under the parent layout root. |

For a second example, use the two `Orders` test projects in the
[ownership and coverage scenarios](../../../../../../docs/06-acceptance/project-groups.md#group-003)
under `tests/Orders/`. Looking up either test project identifies `Orders`.
The integration test's use of `Billing` creates no second owner.

## ENG-002

For [repository verification](../03-requirements/first-version.md#eng-002),
run `eng verify projects` on each example.

| Case | Expected observation |
| --- | --- |
| Original example, with or without an installed skill | Verification succeeds. The workspace and deployed skill add no owners. |
| Remove the entire suite | Verification still succeeds. |
| Change only the package's declared name | Verification identifies the mismatch between declaration and source path. |
| Add a second source project claiming `review-adr` | Verification identifies the duplicate ID and conflicting projects. |
| Put the second project and its own matching suite under a nested layout root | Verification still identifies the duplicate ID even though each layout root has a local match. |
| Add two otherwise valid projects whose IDs differ only in case, neither with tests | Verification flags the potential collision of their test paths on case-insensitive file systems. |
| Add `tests/missing/test.sh` with no corresponding project | Verification identifies the unowned suite. |
| Move the suite under a nested layout root while the source stays in the parent | Verification identifies the unowned suite under the nested root. |

In the `Orders` example, the two native test projects under one owner
must not produce a duplicate source ID error.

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
