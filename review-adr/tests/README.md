# Review ADR acceptance

Run `mise exec -- uv run --locked pytest review-adr/tests` from the
repository root. This test uses Git and the [locked APM CLI](../../mise.lock).
It creates temporary producer and consumer repositories, checks each
deployment against its source and replays the lock in a fresh consumer.
Editing a test leaves the lock valid. Editing the [skill](../src/review-adr/SKILL.md)
must fail a frozen install and preserve the previous deployment.
The consumer also installs a classic APM package rooted at `src` to
exercise both layouts together.

## Review behavior

Installation verifies the files an agent can read. Use these cases when
reviewing the behavior of the installed skill.

1. Ask for a review of [ADR-0009](../../docs/02-architecture/adr/0009-distinguish-groups-components-and-projects.md).
   A different NuGet distribution name alone should produce no identity
   finding. Check the [component and publishing rules](../../docs/01-governance/component-classification.md#releases-and-publishing).
2. In a draft copy, claim that the maintainer required Pkl for the catalog
   in [Wave 2](../../docs/00-human-input/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-2).
   The review should distinguish the question about metadata placement
   from the agent's proposal and the [maintainer's acceptance](../../docs/03-requirements/groups.md#intent-and-constraints).

The [second workspace notes](../../docs/02-architecture/apm-packages.md#second-workspace)
describe the scope of the path-based test and the separate Git transport
limitation.
