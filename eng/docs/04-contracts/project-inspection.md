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

For APM bundles, check the sibling `SKILL.md`, [skill collections](https://microsoft.github.io/apm/reference/package-types/)
and [typed primitives](https://microsoft.github.io/apm/producer/write-primitives/)
under `.apm/` for skills, instructions, agents, prompts and hooks.
An empty directory alone supplies no evidence of an authored bundle.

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
