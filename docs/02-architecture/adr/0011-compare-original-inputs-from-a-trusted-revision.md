# ADR-0011 — Compare original inputs from a trusted revision

## Status

Proposed

Deferred by the maintainer on 2026-12-16. The [current approach](../../01-governance/repository-checks.md#reviewing-changes-to-checks)
keeps checks with the candidate and protects independent review of the
full diff. The extra environment would need a demonstrated benefit.
The choice of implementation language remains open.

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
call for shared checks and independent review. [ADR-0010](0010-evolve-the-catalog-and-eng-together.md)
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
| Run the candidate's checks and review the full diff independently | Reviewers can see changes omitted by the checker and assess changes to its rules. A reviewer can still miss a weakened guarantee. | Allows one atomic change and uses the same checks locally and in CI. Requires independent access to the diff and a protected review requirement. |
| Add a command to a trusted build of `eng` | Can read both trees independently if it discovers inputs outside the catalog. | Reuses the CLI's diagnostics. Requires selecting a trusted .NET artifact for a repository rule that needs no ownership resolution. |
| Use a PR service's change list alone | Convenient for navigation. Missing pages, collapsed renames or unavailable content would need separate handling. | Couples the check to a provider and requires another local path. |
| Compare the two Git trees with a repository script | A trusted copy can enumerate both sides without evaluating candidate code. The candidate can propose moves as data. | Reuses the Python environment locally and in CI. Requires a trusted means to select and run the script. |

## Decision

The deferred proposal would run a separate copy of the comparison
program, dependencies and rules from a trusted revision during PR
checks. Both trees would be data for that program. The current checkout
would provide local feedback.

## Consequences

A separate copy could detect omissions even when a reviewer misses them.
It would need a trusted initial revision and a way to handle intentional
changes that the older program rejects. Attribution and preservation of
meaning would still require review.

## Confirmation

To reconsider this proposal, try the [omitted input case](../../06-acceptance/original-inputs.md#input-004).
Measure what a separate comparison catches beyond independent review.
Also test an intentional rule change that the previous version rejects.

## Related artifacts

- [Input protection architecture](../input-protection.md)
- [Snapshot and evidence contracts](../../04-contracts/original-inputs.md)

## Supersession

This proposal has no predecessor or replacement.
