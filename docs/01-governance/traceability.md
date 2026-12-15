# Traceability

Record enough information for a reader to follow a rule back to its basis
and forward to the implementation and checks that depend on it.

## Identifiers and references

Use the owning system's stable identifier when one exists. Link to the file
and relevant heading for navigation. Choose the narrowest useful locator.

| Target | Locator |
| --- | --- |
| Human note | Relative link to the file and Wave, plus the item or specific statement |
| Conversation | File, message `id`, `role` and relevant section or passage. Include `channel` when it distinguishes progress from a final response. |
| Decision | Owning scope and local record number, with a link to the record |
| Project | [Native Project ID](project-classification.md#project-identity) |
| Requirement, interface, model or test | Owning scope, stable requirement ID, operation, model action, property or test name as applicable |
| Verification run | Check identifier, run or artifact reference and the inputs covered |

Qualify a local ID with its scope when crossing boundaries. For example, the
repository and a project may each have an `ADR-0001`. Link to the intended
record and name its owner. Keep identifiers stable across title changes.
Update incoming links when moving a document.

## Recording the basis for a decision

Use ordinary Markdown links with the relationship made explicit in the text.

| Relationship | What it establishes |
| --- | --- |
| Derived from | The source requirement or constraint and the part that applies. |
| Informed by | An idea, alternative, analysis or external reference considered. |
| Accepted by | Who adopted which choice, when, and where the decision was recorded. |
| Supersedes | The earlier decision replaced by this one under the [decision lifecycle](document-governance.md#maintaining-decisions-and-current-rules). |

For a decision made outside the repository, link the review when available.
Otherwise provide a dated, attributed summary with the scope of the decision
and identify it as a summary. Keep a request to explore an option open
until the owner records a decision.

### A mixed conversation

The [workflow export](../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json)
illustrates why message-level attribution matters.

| Message ID | Role and channel | What it supports |
| --- | --- | --- |
| `7b5e3696-310a-4b7a-a526-459c86504b36` | `user` | Goal of following requirements and constraints through modeling, implementation and tests. |
| `c703d10f-a3e2-52d2-9c2f-6390b17f9144` | `assistant`, `final` | Section 13 proposes connecting requirements, behavior, code and verification by stable references. |
| `04177807-d15f-4750-838d-92e44720bd23` | `user` | Question about allocating responsibilities among directories, agent instructions, skills, tools, hooks and CI. |
| `9a09e9e8-9c75-5ff8-b220-8851a753db17` | `assistant`, `final` | Sections 3 and 12 propose component-oriented organization and invalidating stale evidence. |

The [subsequent human note](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
endorses the general direction and gives specific instructions. Cite item 2
for the obligation to map formal documents to human inputs. Cite the first
assistant response as a design influence on how to implement that mapping.
The remaining three messages are progress updates.

## From intent to acceptance

The [initial idea](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
calls for end-to-end development, including for `eng`. The following
working sequence draws on sections 3–5 and 19 of the first assistant
response identified [above](#a-mixed-conversation). The layer names
describe work on one change. They do not prescribe a document per layer
or a repository-wide sequence of milestones.

| Layer | Question to answer for this change |
| --- | --- |
| L0 · Intent and constraints | What did the owner ask for or decide? Which suggestions and questions remain open? |
| L1 · Requirements | What can a user observe? Give each guarantee an ID, assumptions, acceptance cases and a verification method. Include failures and prohibited outcomes. |
| L2 · System behavior | Treat the system as a black box. Which outcomes and transitions are allowed? Check the properties against examples and counterexamples before choosing internals. |
| L3–L5 · Architecture and refinement | Which components own each guarantee? How do their contracts and interactions preserve it, including under failure? |
| L6–L8 · Design, implementation and verification | How does the code realize the verified behavior? Which checks relate the running implementation back to the requirements? |
| L9 · Operation and feedback | What happened in use? Which assumptions, requirements and checks need another pass? |

Choose verification to fit the guarantee. For example, use TLA+ to check
the ordering of concurrent events and retries, and properties over input
and output pairs for a deterministic mapping. A counterexample can change
an earlier requirement. Keep unresolved choices visible when checking
the parts that are already understood.

## Following a change

Start from the requirement or decision. Follow links to the current rule,
engineering contract, behavioral property, implementation design, code and
checks that apply. A change can span several projects or models. Reuse
links discoverable from native tools and maintain explicit mappings for
relationships that require judgment.

For each important guarantee, identify how a reviewer can determine whether
it holds. Record assumptions and observable acceptance criteria. Keep the
verification method in the specification or decision and the result with
the run. For a manual review, identify the reviewed revision and observations.
For automated checks, capture the relevant source, configuration, dependencies,
model inputs and toolchain versions or their digests.

When an input changes, reassess dependent evidence. Preserve earlier results
for the revisions they covered and rerun the affected checks before claiming
current coverage. Distinguish failures, skips and inconclusive results.
Store reproducible cases and durable counterexamples with the project.
Keep large generated reports with the run.

## Sources

- **Derived from** [Initial idea, Wave 1](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1), item 2, and the attribution requirement in the [documentation review](document-governance.md#documentation-review).
- **Informed by** the two assistant proposals identified in [A mixed conversation](#a-mixed-conversation).
