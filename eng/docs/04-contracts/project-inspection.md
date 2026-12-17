# Project inspection

The two [commands](../02-architecture/ownership.md)
interpret a file the same way. They differ in which files they need to
inspect. This contract assumes one stable checkout.

Start with the [path observation](checkout-access.md#observations-at-a-path).
Keep absence, prohibited access and a failed read separate. Interpret
only complete file contents.

## Classification and identity

Apply the [declaration criteria](../03-requirements/first-version.md#project-declarations)
and [deployment evidence](../03-requirements/first-version.md#copies-and-fixtures)
independently of registration. Distinguish a project, configuration or
verified deployment, and unresolved evidence. Record explicit test
declarations separately. Do not execute project code or use a test
filename as evidence.

For each primary project, supply one of the following observations to
[ownership resolution](../../specs/CatalogInputs.tla). The catalog
determines which declarations need identity evidence.

| Primary project evidence | Effect on the set of Component ID claims |
| --- | --- |
| A confirmed project with a usable name | Apply the [ecosystem mapping](../../../docs/01-governance/component-classification.md#component-identity). Retain all competing claims for comparison. |
| Confirmed absence or a conclusive defect that rules out an ID, such as a missing required name | Keep the owner boundary unresolved. No ID is contributed. Other owners can still resolve. |
| An unreadable or unobserved declaration, or uncertainty that could hide a claim | The claim set is incomplete. Withhold positive ownership answers across the checkout. |

A file can declare a project without supplying a usable name. A
conclusively malformed declaration supplies no ID and still fails
verification. If the format is unsupported or evidence conflicts and
a possible ID cannot be ruled out, record uncertainty. Never borrow a
name from the directory, an additional project or a parent component.

For a private Node.js manifest limited to workspace settings, look for
nonempty member patterns in `workspaces` or `workspaces.packages`. If
absent, check `packages` in the adjacent [pnpm workspace file](https://pnpm.io/workspaces).
Inspect the declaration without expanding globs or loading the members.
An independent package entry point takes precedence.

For APM bundles, check the sibling `SKILL.md`, [skill collections](https://microsoft.github.io/apm/reference/package-types/)
and authored [primitives](https://microsoft.github.io/apm/producer/write-primitives/).
Check the package root for `*.agent.md`, `*.instructions.md` and `*.prompt.md`,
and both [hook directories](https://github.com/microsoft/apm/blob/v0.42.0/src/apm_cli/integration/hook_integrator.py)
for direct JSON files. Under `.apm/`, check direct prompts and descend
through `instructions/` and `agents/` only. Local compilation can use
nested instructions even when installation deploys no copy.
Apply APM's [agent declaration rules](https://github.com/microsoft/apm/blob/v0.42.0/src/apm_cli/install/primitive_classification.py)
to Markdown in the agent tree and root agent files. Empty directories,
document-only front matter and verified deployments supply no bundle evidence.

## Registration and diagnostics

Match the registration by its exact file and typed owner. A component
and group can share a [name and relative Project Path](../06-acceptance/first-version.md#project-ownership).
An additional project can invalidate verification or its own direct
lookup without affecting the identity claims of unrelated components.

Report the path, the failing observation and any competing declaration
needed to explain the result. Keep unresolved files distinct from
missing ones. An incomplete scan can still report defects at observed
paths. See [paired outcomes](../06-acceptance/first-version.md#local-answer-and-checkout-verdict)
and the [candidate evidence model](../../verification/README.md#candidate-evidence).
