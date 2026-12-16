# Catalog evaluation and project inspection

**Draft for review.** Both [commands](../02-architecture/ownership.md#where-the-commands-diverge)
use this boundary on one stable checkout. An ordinary context query
needs all potential identity claims, even when it needs just one file.

## Evaluation result

Evaluate the checkout's [repoCatalog.pkl](../../../repoCatalog.pkl)
against its [schema](../../../verification/catalog/Catalog.pkl). Use
the full typed declaration, including fields outside the requested
subtree. The [evaluation probes](../../../verification/catalog/README.md#evaluation-and-inspection)
show how reading one property can miss a failure in a sibling.

Return either the complete declarations or an evaluation failure.

- On success, preserve every group, component, project registration
  and support commitment, including an explicitly empty catalog.
  Keep the [path bases](../../../docs/02-architecture/repository-layout.md#registration)
  and primary project selection. Preserve competing claims on a root
  or file so resolution can report them.
- On failure, identify the catalog and the failing input when known.
  Discard partial results. A missing catalog, failed evaluation or
  incomplete result cannot supply an empty inventory or a local owner.

With the Pkl CLI, require successful completion and a complete result
matching the schema before consuming any declarations. These conditions
apply even if the evaluator produced output before failing. The choice
of evaluator and how to handle incompatible checkout schemas remain open.

## Identity evidence

Use the declared roots to locate boundaries before assigning identities.
Inspect each primary project under the [path rules](../03-requirements/first-version.md#path-boundaries).
Only these projects supply candidate Component IDs. Additional projects
and a group's own projects still need [registration checks](../03-requirements/first-version.md#discovery).

| Observation | Consequence for resolution |
| --- | --- |
| The primary project supplies a name | Apply the [ecosystem mapping](../../../docs/01-governance/component-classification.md#component-identity) and compare all claims for uniqueness. |
| The file is known to be absent or its contents establish that it has no usable identity | Keep the declared boundary unresolved. An unrelated owner can still resolve. |
| A failed read could hide another claim | Withhold positive ownership answers throughout the checkout. Identify the file that could not be read. |

Preserve the owner type alongside its identifier when matching a
project to its owner. In the [same-name case](../06-acceptance/first-version.md#project-ownership),
group `Checkout` and component `Checkout` own different files with the
same Project Path.

## Relation to the behavioral model

In [CatalogOwnership](../../specs/CatalogOwnership.tla), `complete`
requires both a complete evaluation and knowledge of all possible
registered identity claims. A known absence contributes an unresolved
boundary. An unreadable primary project that might hide an ID makes
`complete` false.

The separate `covered` input includes discovery of unregistered files.
An incomplete scan prevents verification without invalidating known
identity claims. Compare the [paired command scenarios](../06-acceptance/first-version.md#local-answer-and-checkout-verdict)
and the [discovery checks](../../verification/README.md#declaration-discovery).
