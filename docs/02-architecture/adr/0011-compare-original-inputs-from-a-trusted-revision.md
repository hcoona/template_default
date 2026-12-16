# ADR-0011 — Compare original inputs from a trusted revision

## Status

Proposed

## Scope

Comparison of original inputs for local feedback and PR review in this
repository, including inputs in groups and components.

## Sources

### Human inputs

[Initial idea, Wave 1](../../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1),
item 4, requests hooks to constrain agent edits and an additional AI
reviewer on PRs. The [maintainer's decisions](../../03-requirements/original-inputs.md#intent-and-constraints)
cover allowed actions, confirmation and pure moves.

### Prior decisions and constraints

The [repository check rules](../../01-governance/repository-checks.md#where-a-rule-belongs)
call for shared checks and a trusted baseline. [ADR-0010](0010-evolve-the-catalog-and-eng-together.md)
keeps catalog interpretation with the matching checkout. Original inputs
remain protected when a candidate removes a catalog entry.

### Agent proposals and research

In the [workflow export](../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json),
the user asks about distributing constraints in message
`04177807-d15f-4750-838d-92e44720bd23`. Final assistant response
`9a09e9e8-9c75-5ff8-b220-8851a753db17`, sections 7.3, 9.2 and 10.2,
proposes early feedback, independent control of checks and semantic review.

## Context

A PR can move a component, change its registration and edit the check
that identifies originals. The reviewer must still see the old path and
the proposed destination. A human submitting through an agent also needs
the same comparison locally.

## Decision drivers

Find originals on both sides, preserve independent review, reuse one
comparison and avoid an additional tool installation for ordinary commits.

## Options considered

| Option | Coverage and authority | Maintenance and local feedback |
| --- | --- | --- |
| Add a command to a trusted build of `eng` | Can read both trees independently if it discovers inputs outside the catalog. | Reuses the CLI's diagnostics. Requires selecting a trusted .NET artifact for a repository rule that needs no ownership resolution. |
| Use a PR service's change list alone | Convenient for navigation. Missing pages, collapsed renames or unavailable content would need separate handling. | Couples the check to a provider and requires another local path. |
| Compare the two Git trees with a repository script | A trusted copy can enumerate both sides without evaluating candidate code. The candidate can propose moves as data. | Reuses the Python environment locally and in CI. Requires a trusted means to select and run the script. |

## Decision

Use the [repository script entry point](../../01-governance/repository-checks.md#repository-scripts)
for deterministic comparison. Read both trees as data. In PR checks,
select the script, its dependencies and review rules from a trusted
revision outside the candidate's control. Load code and configuration
in that trusted environment. Use the current checkout for local feedback
only.

## Consequences

A change to the comparison can be tested in the same PR. Its result
cannot exempt that PR from the existing check. A new deployment needs
a trusted initial revision. A missing baseline leaves the comparison
incomplete. Human attribution and preservation of meaning still require
review.

## Confirmation

Run the [comparison and evidence cases](../../06-acceptance/original-inputs.md#input-002).
Remove a nested input together with its catalog registration and alter
the candidate's check to ignore the loss. The trusted comparison must
still report the path. The [protocol model](../../../verification/README.md#input-protocol)
assumes that the caller can distinguish trusted results.

## Related artifacts

- [Input protection architecture](../input-protection.md)
- [Snapshot and evidence contracts](../../04-contracts/original-inputs.md)

## Supersession

This proposal has no predecessor or replacement.
