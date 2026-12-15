# Documentation layout

Choose the scope that owns the behavior. Put shared policy and system-wide
decisions at the repository root. Keep project requirements, models and
implementation design near the source project. Put a shared protocol at the
common scope of its participants and link to it from each project.

## Directories by purpose

The following paths are relative to the repository or the owning project.
Create a directory when it has content. The numbers group documents for
browsing and allow a change to touch several layers together.

| Path | Contents |
| --- | --- |
| `docs/README.md` | Entry points for the scope, including links to inherited rules |
| `docs/00-human-input/` | Original notes and source material with [authorship preserved](../01-governance/document-governance.md#original-input) |
| `docs/01-governance/` | Business decisions, repository policies, engineering rules and operational responsibilities |
| `docs/02-architecture/` | Current boundaries, dependencies, assumptions and system design |
| `docs/02-architecture/adr/` | [Architectural choices and their history](adr/README.md) |
| `docs/03-requirements/` | Observable behavior, quality targets, prohibited outcomes and assumptions |
| `docs/04-contracts/` | Interface semantics, compatibility rules and links to native schemas and behavioral specifications |
| `docs/05-design/` | How the implementation represents the model, including atomicity, failure handling and recovery |
| `docs/06-acceptance/` | Acceptance scenarios, expected results and the checks that establish them |
| `docs/07-operations/` | Deployment and recovery procedures, operational observations and incident follow-up |
| `specs/` | Executable behavioral models, properties and refinement relationships |
| `verification/` | Verification mappings, reproducible inputs, counterexamples and baselines |

Keep native API schemas and engineering manifests where their tools consume
them. Link the interface contract to the relevant model actions and properties.
For example, a cancellation contract can name the operation, a model can
describe which concurrent results are allowed, and the implementation
design can identify the transaction that makes the outcome final.

## Projects and tests

Apply the [project placement rules](repository-layout.md#project-placement)
recursively. A project inherits shared conventions and adds local documents
where it has its own decisions or constraints. An illustrative library might
use the following paths.

```text
src/public/lib/Clock.Core/
    docs/03-requirements/
    docs/05-design/
    specs/
    verification/
tests/Clock.Core/
```

The library owns the acceptance criteria. Its tests can refer to those
criteria through [stable references](../01-governance/traceability.md#identifiers-and-references).
For a change spanning several projects, keep one authoritative description
of the shared behavior and link the local responsibilities to it.

## Template ownership

| Template | Authoritative location | How to reuse it |
| --- | --- | --- |
| Formal record | The corresponding repository document collection, such as the [ADR template](adr/0000-template.md) | Start a local record from the shared template. Record local additions in the collection's guide. |
| Task aid | The authored skill's `templates/` directory | Use the skill's workflow to create working files such as a model or configuration. |
| Generated configuration | The owning generator's inputs, including planned Pkl definitions | Change the input and regenerate the output. |

When a collection grows, use its `README.md` to explain when to create a
record, how to update it and where to find existing records. Keep templates
out of record counts and status checks.

## Sources

- **Derived from** [Initial idea, Wave 1](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1), items 2–3, and the [documentation review](../01-governance/document-governance.md#documentation-review).
- **Derived from** [Tool choices, Wave 2](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) on generated configuration and [Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on authored APM skills.
- **Informed by** two final assistant responses in the [workflow export](../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json). Message `c703d10f-a3e2-52d2-9c2f-6390b17f9144` discusses separate specifications and implementation design in sections 2.1, 8 and 18. Message `9a09e9e8-9c75-5ff8-b220-8851a753db17` proposes organizing by component and keeping task aids with skills in sections 3 and 5.2.
