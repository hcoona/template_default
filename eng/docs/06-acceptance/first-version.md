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
| Query a template at `review-adr/tests/fixtures/apm.yml.in` | The ordinary file belongs to `review-adr` and adds no native project. |
| Install the skill in the workspace | Both lookups still identify the authored package. The copy at `.agents/skills/review-adr/apm.yml` adds no owner. |
| Change the outer directory name, catalog key and workspace path | The test lookup follows the move. The native ID stays `review-adr`. |
| Delete the package entry but keep the suite | No attribution to a missing project or the workspace. |
| Add another project claiming `review-adr` | Neither project is a unique owner for the test. |

In the [group example](../../../docs/06-acceptance/project-groups.md#group-003),
both projects under `Checkout/Orders/tests/` belong to Orders. The
end-to-end suite under `Checkout/tests/` belongs to the group even if a
member's native ID is also `Checkout`. Breaking a child entry must never
attribute its suite to the group.

### Path boundaries

Use the [nested example](../../../docs/06-acceptance/project-groups.md#group-004)
with independent registrations for `Checkout/Orders` and
`Checkout/Orders/Rules`. Give the group and each project an `AGENTS.md`,
a local `tests/README.md` and a file named `tests/case`. Keep the root
`AGENTS.md`. Run [context lookups](../03-requirements/first-version.md#path-boundaries)
from `Checkout/` unless specified. Create ordinary files before each
query and reset the example between variations.

| Query or variation | Expected observation |
| --- | --- |
| Query `Orders/Rules`, then `Orders/Rules/src/Rule.cs` | Both yield the child and its local test root. List instructions at the repository, group, parent and child in that order. Neither includes a suite README. |
| Add `Orders/Rules/docs/AGENTS.md` and query `Orders/Rules/docs/../src/Rule.cs` | The answer matches the direct source query. The instructions in `docs/` do not apply. Remove `docs/` and repeat. Only the indirect query fails. |
| Query `Orders/Rules/tests/case`, its absolute path and `./tests/case` from the child directory | All three answers agree. Include only the child's suite README. Repeat for the parent and group suites and compare owners. |
| Add `Orders/tests/AGENTS.md` and query that directory | Include its instructions last and the parent's suite README. The child queries stay unchanged. |
| Query `OrdersExtra/note.md`, `Orders/tests-old/note.md` and `Orders/src/tests/data` | The first belongs to the group, the others to the parent. None is in a local suite. |
| Remove the parent's suite | Parent source has no test root. The child retains its own. Looking up the removed path fails. |
| Remove the child's primary file or create competing registrations at its root | Child source and tests have no resolved owner. The parent's own answer stays unchanged. |
| Query `orders` with only `Orders` present | If the filesystem resolves it, report the actual spelling. Otherwise fail. With both roots registered, reject the collision on either host. |

For the following cases check an ordinary parent source path as a
control. Repeat directory links with a junction on Windows. Check both
commands and ensure no lookup borrows the target's instructions.

| Variation | Expected observation |
| --- | --- |
| Point `Orders/alias` at `Rules`, then at an outside directory. Put `note.md` in each target. Query `Orders/alias/note.md` and `Orders/alias/../src/Order.cs`. | Reject both at the alias. Verification still passes. The real child path remains usable. |
| Query a dangling link, a link cycle, a missing file or a path leaving the checkout and returning | Terminate without an owner or guidance. Identify the failing component. |
| Replace the child's registered root, an intermediate directory of its entry or the entry itself with a link to a valid copy outside the checkout | Verification fails at the affected registration. Neither the target nor the parent can supply the child's identity. |
| Replace `Orders/tests` with a link to the child's suite | Verification fails. No lookup through the link succeeds. Parent source retains its owner and reports the unusable test root. |
| Replace only the child's `AGENTS.md` or `tests/README.md` with a link | Identify the unavailable guidance on an affected query. Project verification and the parent's lookup stay unchanged. |

### Local answer and checkout verdict

Compare both `review-adr` lookups with `eng verify projects` on the same
checkout. Start each row from the original example. Repeat the lookups
without a prior verification result or access to an unrelated subtree
containing no registered claims. The local answers must agree.

| Variation | Both `review-adr` lookups | Project verification |
| --- | --- | --- |
| No changes | Return the owner and test root. | Pass. |
| Remove the registered `review-docs` manifest, keeping its registration | Unchanged. | Fail and identify the missing entry. |
| Keep the `review-docs` manifest readable but remove its required name | Unchanged. | Fail and identify the missing name. |
| Add `Unowned/tests/test_example.py` | Unchanged. Querying the file itself finds no registered owner. | Pass. Review any actual suite against its requirement. |
| Add an unregistered named package at `review-adr/Client/package.json` | Unchanged. A direct lookup of the new manifest reports the gap without naming an owner. | Fail and identify the nested manifest. |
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
| Remove the registered file, leaving a helper project | Report the missing entry. The helper cannot replace it. |
| Select `Unowned/tests` explicitly in pytest `testpaths` with `test_example.py` present | The search setting grants no ownership and requires no registration. |

Compare the [catalog cases](../../../docs/06-acceptance/project-groups.md#group-005)
including scoped names and Python normalization.

### Case collisions

Start with a Project at `Orders` with native ID `Orders` and an unrelated
Project at `Tools`. Vary a second registration. Check both commands and
query `Tools` as a control. Its answer must stay unchanged.

| Second registration | Expected observation |
| --- | --- |
| Root `orders`, distinct ID `Rules` | Reject both roots even if the filesystem can store both. Neither lookup supplies an owner. |
| Root `Rules`, native ID `ORDERS` | Report both ID claims and withhold both owners. |
| Root `OrdersExtra`, distinct ID `Rules` | Verification passes. Return the actual path and native ID for each Project. |
| Replace the first Project with a group at `Orders` and add a Project named `Orders` at `Rules` | Both lookups retain their respective owner types. |

### Catalog boundaries

Start with a standalone `Orders` and `Orders/tests/README.md`.
Give each added Project its own unique entry. Run verification, query
the parent's source, then query its test directory and the README.

| Variation | Expected observation |
| --- | --- |
| Register `Orders/Rules`, `Orders/tests-old` or `Orders/src/tests/Nested` | These roots do not collide. Both test lookups return the parent. A query at the new root returns the child. |
| Register `Orders/tests` itself as a Project, then as a group instead | Reject either claim. Parent source retains its owner but reports the conflict without advertising a test root. The directory and README yield no owner. |
| Register a Project or group at `Orders/tests/Nested`, `Orders/tests/Unit/Nested` or `Orders/Tests/Nested` | Reject the registration and withhold the child's owner for a query at or below it. The parent reports the conflict and omits its test root. The existing `Orders/tests/` and its README still belong to the parent and keep their guidance. |
| Give `Orders` a native test project and a helper under `Orders/tests/Unit/` via `additionalProjects` | Verification passes. The directory and both declarations belong to `Orders`. |
| Put `Orders` in `Checkout` and register a member at `Checkout/tests` | Reject the same conflict at the group's local test root. |
| Register `Orders` and `Orders/Rules` as members of `Checkout`. Move only the child registration to standalone `Checkout/Orders/Rules`. | The first catalog passes. The second fails with a membership mismatch. No lookup in the child can fall back to the parent. Restoring membership preserves both IDs. |

### Test locations

Check [placement](../03-requirements/first-version.md#test-locations) on
the [nested checkout](#path-boundaries). Run verification and query both
the affected location and an unrelated valid source file. For each failure
the unrelated answer must remain unchanged. Keep the
checkout unchanged, including any files a runner would create.

| Variation | Expected observation |
| --- | --- |
| Keep only a manual checklist under `Orders/tests/` | The directory remains local. No executable test or native test project is required. |
| Add `Orders/src/tests/data.json` or `Unowned/tests/data.json` | Neither creates a suite. The first file remains ordinary project data. The second acquires no owner. |
| Register a separate child at `Orders/src/tests/Nested`. Add `test_example.py` next to the child directory. | The file belongs to `Orders`. The child keeps its own source. |
| Put a copy of `test_example.py` under `Orders/tests/fixtures/tests/` | No second root. The outer suite keeps its owner. A native project file alongside the copy still needs independent discovery. |
| Put `data.json` under `Orders/Extra/tests/`. Add `test_headers.py` containing only constants, then `price.spec.ts` and a pytest search path. | All three files belong to `Orders`. The extra directory never becomes its local test root. No change to verification. |
| Register `Orders/Extra/tests/Support.csproj` as an additional project. Switch from a helper to an explicit `MSTest.Sdk` project. | The helper passes. The explicit test project fails placement and its direct lookup fails. Sibling data keeps its owner. Move the project to `Orders/tests/Support/` and update its registration to pass. |
| Remove the `Rules` primary file while keeping its registration and tests | Report the invalid child. Its suite is still at a recognized boundary. Do not report a second orphan or fall back to the parent. |
| Give a test module an observable import side effect | Discovery causes no side effect. Compare the [collection experiment](../../verification/native-discovery.md#test-collection) in a separate checkout. |

### Native project ownership

Use the [Orders and Checkout declarations](../../../docs/06-acceptance/project-groups.md#native-project-registrations)
under `Checkout`. Run `eng context` on each file and `eng verify projects`
on the same checkout. Reset the example between variations.

| Variation | Expected observation |
| --- | --- |
| Register each declaration once | Each lookup identifies the file and owner shown. Only the primary supplies a Project ID. Verification passes. |
| Change which tests run in `Orders.TestUtilities` while keeping the declaration and owner | Both commands return the same results without a catalog edit. Neither command selects tests to run. |
| Remove just the helper registration while keeping the build reference | Identify the unregistered helper. Its lookup fails and verification fails. The primary lookup stays unchanged. |
| Remove a test registration, retaining the suite under `tests/` | The directory alone cannot register the test project. Fail its lookup and verification for both project and group cases. |
| Register a file under two owners | Report the competing claims. Withhold the affected owner and fail verification. |
| List the primary entry again as an additional project | Catalog evaluation fails. Neither command can establish a unique owner. |
| Assign the group suite to one participant or a nested child's helper to its parent | Report the scope mismatch even if there is only one registration. Fail that lookup and verification. |
| Delete only the helper file | Verification reports the stale registration. The primary lookup stays unchanged. |
| Add another test file to an existing suite without introducing a native project | Its lookup returns the suite owner. No new registration is needed. |

### Discovery

Compare [authored declarations](../03-requirements/first-version.md#discovery)
with registered entries on disk. Keep both review skills registered
unless a row says otherwise.

| Variation | Expected observation |
| --- | --- |
| Check the [workspace manifest](../../../apm.yml), [automation environment](../../../pyproject.toml) and both skill manifests | Four files to inspect, two native projects and two Project IDs. The workspace and environment need no registrations. |
| Install both skills and repeat | The installed manifests introduce no new native projects or duplicate IDs. |
| Add `Client/package.json` with a unique name and `"private": true`, then repeat inside a registered project | Both placements fail until the declaration is accounted for. Check before staging and again after committing. |
| Give `Client/package.json` a unique name and a library export. Register it as the entry for `Client`. | Verification succeeds and the native name supplies the ID. |
| Add workspace members to the registered `Client/package.json` while keeping its own library export | Verification passes. A direct lookup still returns `Client` and the same Project ID. Removing only the registration fails both checks for this manifest. |
| Copy the named package manifest into a suite as `package.json.in`, then rename it to `package.json` | The template adds no project. The native declaration needs registration even in a suite. |
| Register a known configuration-only manifest as an additional project | Verification fails. The file exists but declares no native project. |
| Keep an installed copy after deleting its registered source manifest | Report the missing source. The copy cannot satisfy the registration. |
| Fail to enumerate part of the checkout | Report the affected scope and fail. Do not infer that an unobserved file was deleted. |

### Candidate evidence

For each [native declaration](../03-requirements/first-version.md#native-declarations)
below, start with no registration for the file. Repeat with exactly one
registration at the right owner. A project must go from an omission to
an accepted registration, assuming its other checks pass. Registering
configuration or a verified deployment must introduce a conflict.
Unresolved inputs fail in both runs. Check that project code never
runs and that the checkout remains unchanged.

| Candidate | Expected finding |
| --- | --- |
| A standalone `<Project />` in `Orders.csproj` with no solution or project reference | Native project. |
| Put the same bytes at `Orders/tests/fixtures/Orders.csproj`. Embed the file as a resource, then add a project reference to it. | Native project in all three cases. Check registration independently of the sibling test project. |
| A `.csproj` with an invalid root or unreadable contents | Unresolved. Distinguish invalid contents from a failed read. |
| A `pyproject.toml` containing only `[tool.ruff]` | Configuration. |
| A named Python application run from source with `tool.uv.package = false` | Native project. The installation setting alone cannot exempt the application. |
| Copy the [shared environment](../../../pyproject.toml) into `Tools/` in an empty checkout. Add `sample.py` and a `[project.scripts]` entry for `sample:main`. | The unchanged name and development groups cannot exempt the application. Register `Tools` with `entry = "pyproject.toml"`. |
| A Python build backend without project metadata or any evidence of a build target | Unresolved. A missing `[project]` table alone cannot establish tool-only use. |
| A nested `package.json` with only `{"type":"module"}` | Configuration. |
| A private workspace root that only lists members, then the same root with its own exported library | The first lookup reports workspace configuration without an owner. The second requires a native registration and returns its owner once registered. Member registrations stay independent. |
| A package with an exported entry point but no name | Native project. A primary registration fails the separate identity check. |
| An APM dependency consumer that also defines an authored skill bundle | Native project. The consumer settings do not hide the package. |
| A deployed APM manifest byte-identical to the source, then an additional authored copy outside the deployment | Only the recorded deployment is a copy. Check the authored bundle independently. |

As a control, put valid and malformed MSBuild documents in separate
`.csproj.in` files in the suite. Neither template enters discovery.
Create the corresponding `.csproj` files outside the checkout during a
test and repeat verification. The result stays unchanged. Move them
into the suite with the native suffix and expect an unregistered
project and an unresolved file respectively.

For an unresolved file, query the file itself and a known unrelated
owner. The first lookup cannot return an owner. The second follows the
[local lookup rules](#local-answer-and-checkout-verdict). A complete
scan still reports any other unregistered project or missing registered
file. An unresolved file must never appear as deleted.

### Deployment records

In a temporary checkout, install the [workspace](../../../docs/02-architecture/apm-packages.md#install-and-update).
Keep the valid lock and deployed files but remove the APM executable
from the command environment. Run both commands without a prior audit.
Check the [file match](../03-requirements/first-version.md#copies-and-fixtures)
and reset the checkout between cases.

| Variation | Expected observation |
| --- | --- |
| Query an ignored, locked manifest, then edit its contents and query again | First identify the deployed copy. Then report the mismatch without returning a source owner. |
| Put a byte-identical bundle at a second tracked path inside the deployment directory | Inspect the new manifest independently. Report the missing registration for an authored bundle even when [APM audit passes](../../verification/native-discovery.md#apm). |
| Track a deployed manifest and change its contents without updating the lock | Verification fails at that path. A direct lookup reports the mismatch and withholds the owner. Adding a registration cannot resolve it. |
| For an in-scope file with a deployment record, try an unavailable lock digest, a failed file read and both together | Each case is unresolved. Neither command can identify a copy, even when both digests are unavailable. |
| Leave the source registered and remove the ignored deployment | Project verification still passes. A checkout needs no local installation to establish its authored projects. |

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
