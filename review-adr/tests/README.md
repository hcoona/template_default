# Review ADR acceptance

The [workspace check](../../verification/check-apm.sh) includes this
consumer test. Run it alone with `mise exec -- sh review-adr/tests/install.sh`.
The test uses Git, a POSIX shell and the [locked APM CLI](../../mise.lock).
It creates temporary producer and consumer repositories, checks each
deployment against the [source skill](../src/review-adr/.apm/skills/review-adr/SKILL.md)
and tests the effect of a source edit on frozen installs. The consumer
loads a second package ending in `src`. Check both skills after installation
and replay because [APM #6544](https://github.com/microsoft/apm/issues/6544)
can leave one missing despite a successful exit.

## Review behavior

Installation verifies the files an agent can read. Use these cases when
reviewing the behavior of the installed skill.

1. Ask for a review of [ADR-0007](../../docs/02-architecture/adr/0007-register-governed-projects-in-pkl.md).
   A different NuGet distribution name alone should produce no identity
   finding. Check the [project and publishing rules](../../docs/01-governance/project-classification.md#releases-and-publishing).
2. In a draft copy, claim that the maintainer required Pkl for the catalog
   in [Wave 2](../../docs/00-human-input/2026-12-14_04_directory-structure-project-group.md#2026-12-14-wave-2).
   The review should distinguish the question about metadata placement
   from the agent's proposal and the [maintainer's acceptance](../../docs/03-requirements/project-groups.md#intent-and-constraints).

The [second workspace notes](../../docs/02-architecture/apm-packages.md#second-workspace)
describe the scope of the path-based test and the separate Git transport
limitation.
