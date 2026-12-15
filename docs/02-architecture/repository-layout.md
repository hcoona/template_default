# Repository layout

Use the [classification rules](../01-governance/project-classification.md)
to determine the project's identity, audience and delivery contract.

## Project paths

Resolve paths from the root of the collection that owns the project.
For top-level projects this is the repository root.

| Role | Path | Decision |
| --- | --- | --- |
| Source | `src/<visibility>/<kind>/<project-id>/` | [ADR-0002](adr/0002-group-source-by-visibility-and-kind.md) |
| Tests | `tests/<project-id>/` | [ADR-0001](adr/0001-locate-tests-by-project-id.md) |

The template preserves six empty source categories and one test root.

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

Choose the [visibility](../01-governance/project-classification.md#audience)
and [kind](../01-governance/project-classification.md#delivery-contract) of
the source project once. Look up those attributes on the owner when applying
the [test rules](../01-governance/project-classification.md#tests).

## Project placement

Use the [native Project ID](../01-governance/project-classification.md#project-identity)
in both paths, as established in [ADR-0003](adr/0003-use-native-project-identities.md).
Most IDs occupy one directory component. Preserve both components of a
scoped Node.js name such as `@example/clock`. The scope is part of the ID
and the project starts at `clock/`. Create the test directory with the first suite.

| Example Project ID | Source | Tests |
| --- | --- | --- |
| `eng` | `src/private/app/eng/` | `tests/eng/` |
| `Clock.Core` | `src/public/lib/Clock.Core/` | `tests/Clock.Core/` |
| `clock-parser` | `src/public/lib/clock-parser/` | `tests/clock-parser/` |
| `@example/clock` | `src/public/lib/@example/clock/` | `tests/@example/clock/` |
| `contract-review` | `src/public/apm/contract-review/` | `tests/contract-review/` |

For example, making `eng` public would move its source to
`src/public/app/eng/` while its tests stay in `tests/eng/`. For APM,
use the authored package in the source tree. Installed copies belong to
the consuming workspace.

Changing a [release or publishing destination](../01-governance/project-classification.md#releases-and-publishing)
preserves both paths as long as the project identity and classification
stay the same.

## Nested projects

One ecosystem workspace can build multiple projects. When a project contains
an embedded collection, place the child projects under that collection's
`src/` and their tests under its sibling `tests/`. Project IDs remain unique
across the entire repository. For example, a collection rooted at
`src/private/app/suite/` could contain both of these paths.

```text
src/private/app/suite/src/public/lib/Clock.Format/
src/private/app/suite/tests/Clock.Format/
```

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

Project discovery in `eng` is intended to automate the
[identity checks](../01-governance/project-classification.md#reviewing-an-identity)
and report test suites without a source owner.

Native tools own their manifests and lockfiles. The proposed Pkl design
applies the repository baseline, role, visibility, kind, ecosystem and
explicit project overrides in that order. The plan calls for `hk` checks
of generated files locally and in CI.

## Sources

- **Derived from** [Initial idea, Wave 1](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1), item 1 on managing `eng` as software, and [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on authored skills in the source tree.
- **Derived from** the [layout discussion](adr/0002-group-source-by-visibility-and-kind.md#layout-discussion) on preserving empty directories in Git. The template uses empty `.gitkeep` files to meet that requirement.
- **Informed by** [Tool choices, Wave 1](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) on native toolchains and shared hooks and [Wave 2](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) on Pkl generation and consistency checks. The proposed precedence order comes from the agent's layout design.
