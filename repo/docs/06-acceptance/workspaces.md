# Workspace acceptance

## WORKSPACE-001

Refines [WORKSPACE-001](../03-requirements/workspaces.md#workspace-001) via [members](../../verification/catalog/Workspaces.pkl): [the checkout comparison](../../tests/test_workspaces.py) must project the typed declarations, then reconcile the result with verified project paths and native membership.
Predicate: for one fixed checkout the members of each ecosystem equal the parent directories of its registered manifests, excluding the tooling root. Rendered path lists must match the committed fields. Neither relation depends on event order.

Use a component inside a group, a nested member, a standalone component,
helpers, and test projects owned directly by a group and a joint contract.
Compare literal expected paths. A removed member must disappear from
all its derived lists. Remove just one type-check path while leaving uv
valid and require a failure. Check the root-only case too. Registration
and a correct lock cannot establish which files or cases actually ran.

## WORKSPACE-002

Refines [WORKSPACE-002](../03-requirements/workspaces.md#workspace-002) via [pytest_project](../../scripts/ci.py): the driver and [PytestExecution](../../../scopes/eng/src/PytestExecution.cs) bind the isolated selection and worker to the same workspace member before applying [ENG-010](../../../scopes/eng/docs/06-acceptance/pytest.md#eng-010).
Predicate: on a stable checkout with a root workspace, uv must resolve the declared package from the checkout to the exact test directory, using the root lock alone. This input relation is static. Worker ordering and closure retain the existing batch model.

Nest an isolated suite below a product with its own manifest. Observe
a fresh environment, native case and successful completion. Remove
the member while retaining the project and a valid root lock. Require
a selection gap even if another package or a local lock is available.

In [test_workspace_bootstrap_failure](../../tests/test_workspaces.py),
break a registered test manifest after locking the whole workspace.
Exercise the real sync failure and [diagnostic launch](../05-design/ci.md).
Keep the unresolved path and the failed shared case, observe the other
suite's attendance and require an incomplete result. The damaged
project must never run. This applies the existing
[CI failure boundary](ci.md#ci-002) before collection.

## WORKSPACE-003

Refines [WORKSPACE-003](../03-requirements/workspaces.md#workspace-003) via [Dependency changes](../02-architecture/workspaces.md): compare the effective graph for every affected consumer with the intended update.
Predicate: at a fixed candidate each supported resolution must meet the requested constraint or have an explicit unresolved finding. The result depends on the graphs and target matrix, not review order.

For a security fix, trace both arms of a diamond in the before and
after locks. Check transitive versions for every supported target.
If one branch still resolves the affected version, report the remaining
consumer even when the direct dependency changed and all tests pass.
For a compatibility constraint that prevents the fix, record the
conflict and review the consumer contract before widening its range.
Use native consumer tests and the advisory's actual affected ranges.
This judgment is manual because the applicability of a fix and supported
targets cannot be inferred from matching package names.
