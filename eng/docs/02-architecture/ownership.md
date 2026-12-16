# Ownership across the two commands

**L3 proposal for review.** Add a named, unregistered package at
`review-adr/Client/package.json` to a checkout that passes verification.
Verification and a direct query of that manifest should now fail.
A query of `review-adr/tests/test_install.py` should still return its owner.
The [local lookup scenarios](../06-acceptance/first-version.md#local-answer-and-checkout-verdict)
exercise all three observations.

The commands share ownership decisions. Each command chooses the scope
of observation it needs. Building a complete inventory for every lookup
would make the test query depend on an unrelated directory. Giving each
command its own interpretation of manifests would let them disagree
about the same file.

## Shared responsibilities

Each invocation uses observations from one stable checkout. These
responsibilities can live within the same [installed tool](#delivery).

| Responsibility | Inputs and result | Failure boundary |
| --- | --- | --- |
| Checkout access | Resolve a requested path and read files within the [checkout boundary](../03-requirements/first-version.md#path-boundaries). When asked to enumerate, identify the paths in scope and whether enumeration finished. | Keep failed reads distinct from known absences. Preserve the failing path segment. |
| Catalog evaluation | Evaluate [the catalog](../../../repoCatalog.pkl) as a whole. Supply the declared roots, memberships and project registrations, including each component's primary project. | A partial result cannot establish unique claims. Retain declared boundaries when a project file on disk turns out to be invalid. |
| Project inspection | Use checkout observations to interpret [project declarations](../03-requirements/first-version.md#project-declarations), including identity evidence and explicit test declarations. Consult the [deployment lock](../03-requirements/first-version.md#copies-and-fixtures) for file matches. | Report unresolved evidence at the file. Catalog membership cannot resolve an uncertain declaration. |
| Ownership resolution | Combine declarations and observations to resolve [unique identities](../../verification/README.md#case-collisions), [scope boundaries](../../verification/README.md#catalog-boundaries) and the exact registration for a project file. | A broken child still bounds its subtree. A read failure that could hide a competing ID prevents a positive ownership answer anywhere. |

Catalog evaluation and project inspection supply independent facts to
ownership resolution. For example, the catalog chooses the primary
file, project inspection supplies its name, and only ownership resolution
can say whether that name identifies a unique component.

## Where the commands diverge

Both commands need the complete set of registered identity claims.
Reading the primary declarations needed for uniqueness can cross
component boundaries. Discovering every unregistered file is separate work.

### ENG-001 · Context

Resolve the requested path and its deepest declared boundary. For an
ordinary path, combine the resolved owner with its local test root and
[inherited guidance](../../verification/README.md#path-queries). For a
candidate manifest, inspect the file and its applicable evidence and check
the claims at that exact path before returning an owner.

The context command owns the local answer and guidance diagnostics.
It can report a missing piece of guidance alongside a known owner.
[`LocalAnswer`](../../verification/README.md#ownership-and-verification)
checks independence from the checkout verdict.
[`LocalRegistration`](../../verification/README.md#declaration-discovery)
compares a single manifest with the same file in a wider scan.
The [installed command scenarios](../06-acceptance/first-version.md#deployment-records)
still need to establish that no APM audit is required.

### ENG-002 · Catalog verification

Enumerate candidates independently of the catalog. Apply project
inspection and ownership resolution to the observed files. Reconcile
the results with registrations in both directions. This catches the
unregistered client in the opening example even when no registered
project references it.

The verification command owns the checkout verdict. An incomplete scan
can still establish findings at observed paths. It cannot establish
that an unobserved file is missing. Check these cases with
[`ExactFindings` and `ExactRegistration`](../../verification/README.md#declaration-discovery).

## Delivery

[ENG-003](../03-requirements/first-version.md#eng-003) covers both commands in
one [.NET tool](../../../docs/02-architecture/adr/0004-package-eng-as-a-dotnet-tool.md).
Delivery owns selection of the executable. The checkout supplies the
catalog, project files and guidance at invocation time. Run the
[same-version update check](../06-acceptance/first-version.md#eng-003)
against a fixed checkout to isolate changes in the installed build.

The next contracts need to specify how the installed tool obtains a
complete Pkl evaluation, what evidence distinguishes an invalid project file
from an unreadable one and how callers can identify the build they ran.
