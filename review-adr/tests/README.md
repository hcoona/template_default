# Review ADR acceptance

From the repository root, run `mise exec -- sh review-adr/tests/install.sh`.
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

1. Ask for a review of [ADR-0003](../../docs/02-architecture/adr/0003-use-native-project-identities.md).
   A different NuGet distribution name alone should produce no identity
   finding. Check the [project and publishing rules](../../docs/01-governance/project-classification.md#releases-and-publishing).
2. In a draft copy, attribute the proposed directory-based ID to the
   maintainer as an accepted decision. The review should identify the
   conflicting attribution, cite the identity review and distinguish the
   proposal from the accepted native identity rule.

The [second workspace notes](../../docs/02-architecture/apm-packages.md#second-workspace)
describe the scope of the path-based test and the separate Git transport
limitation.
