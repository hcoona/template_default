# Repository layout

## Project paths

The **layout root** is the directory relative to which both `src/` and
`tests/` paths are resolved. For top-level projects it is the repository
root. Use the [source project's classification](../01-governance/project-classification.md)
to select its path below that directory.

| Role | Path | Decision |
| --- | --- | --- |
| Source | `src/<visibility>/<kind>/<project-id>/` | [ADR-0002](adr/0002-group-source-by-visibility-and-kind.md) |
| Tests | `tests/<project-id>/` | [ADR-0001](adr/0001-locate-tests-by-project-id.md) |

Earlier ADRs call the projects under one layout root a *project
collection*. The [Project Group proposal](../03-requirements/project-groups.md)
addresses who owns shared behavior. A layout root alone implies no group
membership.

The template preserves six source categories and one test root, including
any that are still empty.

```text
src/
    public/
        app/
        lib/
        apm/
    private/
        app/
        lib/
        apm/
tests/
```

## Project placement

Use the [native Project ID](../01-governance/project-classification.md#project-identity)
in both paths ([ADR-0003](adr/0003-use-native-project-identities.md)).
Preserve both components of a scoped Node.js name. Create the test directory
with the first suite for that [owner](../01-governance/project-classification.md#tests).

| Example Project ID | Source | Tests |
| --- | --- | --- |
| `eng` | `src/private/app/eng/` | `tests/eng/` |
| `Clock.Core` | `src/public/lib/Clock.Core/` | `tests/Clock.Core/` |
| `clock-parser` | `src/public/lib/clock-parser/` | `tests/clock-parser/` |
| `@example/clock` | `src/public/lib/@example/clock/` | `tests/@example/clock/` |
| `contract-review` | `src/public/apm/contract-review/` | `tests/contract-review/` |

For APM, see [the source package and consuming workspace](apm-packages.md#source-and-consumer).

## Nested projects

One ecosystem workspace can build multiple projects. For example,
`src/private/app/suite/` can serve as a nested layout root for both paths
below.

```text
src/private/app/suite/src/public/lib/Clock.Format/
src/private/app/suite/tests/Clock.Format/
```

The test root for `Clock.Format` belongs here. A `tests/Clock.Format/`
directory at the repository root would have no matching source there.

Nested projects [inherit the enclosing rules](../01-governance/document-governance.md#scope-and-inheritance).
Place local documents, models and verification inputs according to the
[documentation layout](documentation-layout.md#projects-and-tests).

## Empty directories

Keep one empty `.gitkeep` in each empty source category, such as
`src/private/lib/`, and one in `tests/` while the entire test tree is empty.
These ordinary files preserve the directories in Git checkouts. Exclude them
from project discovery, build selection and package contents.

Remove a placeholder when adding the first tracked content anywhere under
its directory. Restore it if the last tracked content is removed and the
directory is still part of the template.

## Planned automation

The [eng requirements draft](../../src/private/app/eng/docs/03-requirements/first-version.md)
applies the [identity checks](../01-governance/project-classification.md#reviewing-an-identity)
and test ownership rules to project lookup and repository verification.

Native tools own their manifests and lockfiles. The proposed Pkl design
applies the repository baseline, role, visibility, kind, ecosystem and
explicit project overrides in that order. The plan calls for `hk` checks
of generated files locally and in CI.

## Sources

- **Derived from** [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on authored skills in the source tree and the [layout discussion](adr/0002-group-source-by-visibility-and-kind.md#layout-discussion) on preserving empty directories in Git.
- **Informed by** [Tool choices, Wave 1](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) on native toolchains and shared hooks and [Wave 2](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) on Pkl generation and consistency checks. The proposed precedence order comes from the agent's layout design.
