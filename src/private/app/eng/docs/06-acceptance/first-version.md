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

## ENG-002

For [repository verification](../03-requirements/first-version.md#eng-002),
run `eng verify projects` on each example.

| Case | Expected observation |
| --- | --- |
| Original example, with or without an installed skill | Verification succeeds. The workspace and deployed skill add no owners. |
| Remove the entire suite | Verification still succeeds. |
| Change only the package's declared name | Verification identifies the mismatch between declaration and source path. |
| Add a second source project claiming `review-adr` | Verification identifies the duplicate ID and conflicting projects. |
| Add two otherwise valid projects whose IDs differ only in case, neither with tests | Verification flags the potential collision of their test paths on case-insensitive file systems. |
| Add `tests/missing/test.sh` with no corresponding project | Verification identifies the unowned suite. |
| Move the suite into a nested collection while the source stays in the parent | Verification identifies the unowned suite in the nested collection. |

## ENG-003

For [tool delivery](../03-requirements/first-version.md#eng-003),
start with a compatible .NET SDK, the tool package, the original example
and no existing `eng` installation. Install the package as a .NET tool.
Run the source and test lookups and repository verification using the
installed executable. Expect the original results above.
