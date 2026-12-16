# First-version acceptance scenarios

**Draft.** These outcomes await an implementation. Start with a checkout
containing the [catalog](../../../repoCatalog.pkl), [authored package](../../../review-adr/src/review-adr/apm.yml),
[test suite](../../../review-adr/tests/README.md) and [workspace manifest](../../../apm.yml).
Vary one fact at a time.

## ENG-001

Compare `eng context review-adr/src/review-adr/apm.yml` with
`eng context review-adr/tests/test_install.py` for [project lookup](../03-requirements/first-version.md#eng-001).

| Case | Expected observation |
| --- | --- |
| Source and test | Both identify project `review-adr` and `review-adr/tests/`. The test lookup points to the suite's `README.md`. |
| Add `AGENTS.md` in `review-adr/`, its `tests/` and `review-docs/` | Both queries list the root and `review-adr/` instructions in order. Only the test query adds the suite instructions. Neither lists the sibling's instructions. |
| Query the workspace `apm.yml` directly | Identify the workspace manifest and root guidance. Return no project or group owner. |
| Query `.agents/skills/review-adr/apm.yml` after installation | Identify a deployed copy. Return no source owner. Exclude any instructions bundled in that copy. |
| Remove the suite | The package still has an owner and no existing suite. |
| Fail to evaluate the catalog after reading an apparently valid entry | Do not name an owner. A later declaration could invalidate uniqueness. |
| Change the native name without moving any files | The source and suite both follow the new ID. |
| Add a native project inside a suite as a fixture | The fixture creates no independent owner. |
| Install the skill in the workspace | Both lookups still identify the authored package. The copy at `.agents/skills/review-adr/apm.yml` adds no owner. |
| Change the outer directory name, catalog key and workspace path | The test lookup follows the move. The native ID stays `review-adr`. |
| Delete the package entry but keep the suite | No attribution to a missing project or the workspace. |
| Add another project claiming `review-adr` | Neither project is a unique owner for the test. |

In the [group example](../../../docs/06-acceptance/project-groups.md#group-003),
both projects under `Checkout/Orders/tests/` belong to Orders. The
end-to-end suite under `Checkout/tests/` belongs to the group even if a
member's native ID is also `Checkout`. Breaking a child entry must never
attribute its suite to the group.

### Local answer and checkout verdict

Run both lookups above and `eng verify projects` on the same checkout.
Start each row from the original example. Check the warning separately
from the lookup result and the verification verdict.

| Variation | Both `review-adr` lookups | Project verification |
| --- | --- | --- |
| No changes | Return the owner and test root without a warning. | Pass. |
| Remove the registered `review-docs` manifest, keeping its registration | Return the same answer and warn about the missing entry. | Fail and identify the missing entry. |
| Keep the `review-docs` manifest readable but remove its required name | Return the same answer and warn about the invalid declaration. | Fail and identify the missing name. |
| Add `Unowned/tests/test_example.py` | Return the same answer and warn about the orphan. Querying the orphan itself must fail. | Fail and identify the test root. |
| Add an unexplained `review-adr/Client/package.json` | Retain the known owner with a warning. A direct lookup of the new manifest reports the gap without naming an owner. | Fail and identify the nested manifest. |
| Give `review-docs` the native ID `review-adr` | Fail without an owner because the ID is ambiguous. | Fail and identify both claims. |
| A read error leaves the second project's ID unknown | Fail without an owner because the second claim cannot be ruled out. | Fail and identify the unreadable input. |

## ENG-002

Run `eng verify projects` for [repository verification](../03-requirements/first-version.md#eng-002).

| Case | Expected observation |
| --- | --- |
| Evaluate an explicit empty catalog in an otherwise empty checkout | No missing entry or owner is reported. |
| Fail to evaluate the catalog in that same checkout | Verification cannot succeed. Identify the catalog failure. |
| Resolve an entry outside the registered project or a root outside the checkout | Report the invalid declaration. |
| Original example with or without installation or tests | Verification succeeds. The workspace and deployed skill add no source owners. |
| Change the package name to an unused native ID | The new ID resolves. Keeping the directory name is valid. |
| Register the same root independently and under a group | Report the competing registrations. |
| Declare the same native ID in two groups | Report both owners, even when each has a distinct test directory. |
| Add two project roots that differ only in case | Report the potential filesystem collision. |
| Remove the registered file, leaving a helper project | Report the missing entry. The helper cannot replace it. |
| Add `Unowned/tests/test_example.py` outside registered scopes | Report the unowned suite. |

Compare the [catalog cases](../../../docs/06-acceptance/project-groups.md#group-005)
including scoped names and Python normalization.

### Native project ownership

Use the [Orders and Checkout declarations](../../../docs/06-acceptance/project-groups.md#native-project-registrations)
under `Checkout`. Run `eng context` on each file and `eng verify projects`
on the same checkout. Reset the example between variations.

| Variation | Expected observation |
| --- | --- |
| Register each declaration once | Each lookup identifies the file and owner shown. Only the primary supplies a Project ID. Verification passes. |
| Change which tests run in `Orders.TestUtilities` while keeping the declaration and owner | Both commands return the same results without a catalog edit. Neither command selects tests to run. |
| Remove just the helper registration while keeping the build reference | Identify the unregistered helper. Its lookup fails and verification fails. The primary lookup still succeeds with a warning. |
| Remove a test registration, retaining the suite under `tests/` | The directory alone cannot register the test project. Fail its lookup and verification for both project and group cases. |
| Register a file under two owners | Report the competing claims. Withhold the affected owner and fail verification. |
| List the primary entry again as an additional project | Catalog evaluation fails. Neither command can establish a unique owner. |
| Assign the group suite to one participant or a nested child's helper to its parent | Report the scope mismatch even if there is only one registration. Fail that lookup and verification. |
| Delete only the helper file | Report its stale registration. The primary lookup retains its ID with a warning. |
| Add another test file to an existing suite without introducing a native project | Its lookup returns the suite owner. No new registration is needed. |

### Discovery

Compare [authored declarations](../03-requirements/first-version.md#discovery)
with registered entries on disk. Keep both review skills registered
unless a row says otherwise.

| Variation | Expected observation |
| --- | --- |
| Check the [workspace manifest](../../../apm.yml), [automation environment](../../../pyproject.toml) and both skill manifests | Four files to inspect, two native projects and two Project IDs. The workspace and environment need no registrations. |
| Add a `pyproject.toml` containing only tool settings | No native project or missing registration is reported. |
| Install both skills and repeat | The installed manifests introduce no new candidates or duplicate IDs. |
| Add `Client/package.json` with a unique name and `"private": true`, then repeat inside a registered project | Both placements fail until the declaration is accounted for. Check before staging and again after committing. |
| Give `Client/package.json` a unique name and register it as the entry for `Client` | Verification succeeds and the native name supplies the ID. |
| Use the registered entry to configure a workspace too | The project keeps its ID. Configuring a workspace adds no owner. |
| Use an identical manifest as a documented fixture in an owned test | The fixture contributes no ID. Its explanation does not cover a copy outside the fixture. |
| Register a known configuration-only manifest as an additional project | Verification fails. The file exists but declares no native project. |
| Keep an installed copy after deleting its registered source manifest | Report the missing source. The copy cannot satisfy the registration. |
| Fail to enumerate part of the checkout | Report the affected scope and fail. Do not infer that an unobserved file was deleted. |

## ENG-003

For [tool delivery](../03-requirements/first-version.md#eng-003),
start with a compatible .NET SDK, the tool package, the original example
and no existing `eng` installation. Install the package as a .NET tool.
Run the source and test lookups and repository verification using the
installed executable. Expect the original results above.

For the proposed local development case, package two distinguishable
builds at the same version. Build B contains an uncommitted edit.
Use a local package source with no publication. Observe the running
command independently of what the installer printed.

| Observation | Verdict for the local update |
| --- | --- |
| Run build A, then request B and observe B | The edit is visible. Repeat both command checks. |
| Request B but still observe A | Stale installation, even if the installer reported success. |
| Observe only the shared version or fail to launch | The update has not been demonstrated. |

The [installation probe](../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md#confirmation)
exercises the distinction with a prototype. The actual package and
choice of local update procedure remain open.
