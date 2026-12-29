# ADR-0017 — Separate engineering observations from agent coordination

## Status

Accepted

The maintainer accepted the [boundary and single migration](#human-inputs)
on 2026-12-29.

## Scope

Repository feedback, local status and inspection of a CI publication.
This decision covers the internal CLI and its callers in this monorepo.

## Sources

### Human inputs

Agent summary of the 2026-12-29 discussion following
[PR #6](https://github.com/hcoona/template_default/pull/6). The maintainer
asked whether a parent agent can coordinate delegated work and agreed
that the caller should choose the organization. They endorsed updating
the controlled consumers together and retiring the four-file protocol.

### Prior decisions and constraints

[ADR-0014](0014-engineering-authority.md) puts engineering policy in
`eng`. [ADR-0012](0012-review-verification-changes-independently.md)
requires independent judgment on changes to criteria and checks.
[CI-002](../../03-requirements/ci.md#ci-002) binds evidence to the
selected attempt.

### Agent proposals and research

The agent proposed separate local and report operations. At the time
of the decision, the PR workflow published a CI report. Only test
fixtures assembled the additional local coordination records in this
repository.

## Context

For PR #6 the caller inspected the hosted result and obtained independent
review. A local query still returned incomplete because it expected
separate records of both. A review reference alone could never establish
what a reviewer examined.

## Decision drivers

Make local feedback useful without a scheduler, preserve detection of
stale evidence and keep responsibility for review explicit.

## Options considered

- Requiring a coordinator binds a review reference to an exact report,
  but every caller must produce and maintain the records.
- Keeping only local status simplifies setup but loses the ability to
  reject a stale report at the point of use.
- Separate operations keep both checks usable. Callers must choose the
  appropriate operation and independently account for review.

## Decision

Follow the [agent feedback boundary](../engineering-platform.md#agent-feedback-boundary).
Use local status for work, explicit report verification for automated
evidence and a bounded reminder for session changes. Leave delegation,
review coordination and completion decisions to the caller. Replace the
internal contract and its controlled consumers together.

## Consequences

Local success cannot serve as a CI gate. A caller relying on review must
check the exact revisions, report and unresolved findings directly.
The CLI no longer validates review references or suppresses reminders
based on them. A reminder can arrive after successful verification.

## Confirmation

On CLI changes, [ENG-015](../../../../scopes/eng/docs/06-acceptance/completion.md#eng-015)
requires pending work to be visible without a report and rejects a
missing or superseded report when verification is requested. On host
changes, [PLATFORM-011](../../06-acceptance/engineering-platform.md#platform-011)
checks for repeated or misleading reminders. Reviewers compare the
previous guarantees with the full diff and the final run under the
[review procedure](../../01-governance/repository-checks.md#reviewing-changes-to-checks).

## Related artifacts

[Command contract](../../../../scopes/eng/docs/04-contracts/completion.md)
and [session feedback](../../05-design/agent-feedback.md).

## Supersession

No earlier decision is superseded.
