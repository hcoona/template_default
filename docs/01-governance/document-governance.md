# Document governance

Use the [documentation layout](../02-architecture/documentation-layout.md)
to find the owner of a document. Use [traceability](traceability.md) to
record the basis for a claim and the evidence that supports it.

## Authority

| Material | What a reader can rely on |
| --- | --- |
| Original input | What a particular author said, in the context in which they said it. A question records an open issue. |
| Proposal or research | Options, analysis and supporting evidence to consider during review. |
| Decision record | The choice, its scope, the reasons for it and its disposition. An accepted decision governs within that scope. |
| Current specification or rule | The requirements, contracts and constraints that apply to work today, including business, repository, engineering and operating rules. |
| Verification evidence | The result of a particular check for the inputs and assumptions it covered. |

### Original input

Preserve source material in `00-human-input/` with its authorship intact.
A conversation export can contain requests, suggestions, progress messages
and decisions. Attribute each claim to its message. A human endorsement
applies to the points it covers. Keep qualifications and later corrections
with the claim when deriving a rule. When a human adopts an agent proposal,
preserve the proposal's authorship and cite the human decision separately.

Treat the collection as append-only. Limit in-place corrections to wording
and typos that preserve meaning. Record a changed requirement as new input
and update the documents that depend on it. Agents write their interpretations
in derived documents. Planned safeguards include hooks that restrict agent
edits and an additional AI agent reviewing input changes in the pull request.

### Scope and inheritance

Repository rules apply to all projects. Nested projects inherit their
parents' rules and document local additions or permitted variations beside
the affected project. Link a variation to the parent rule and the decision
that permits it. When two applicable sources conflict, preserve both
references and identify the unresolved choice for the owner to decide.

## Maintaining decisions and current rules

1. Identify the human requirement or existing constraint, its owner and the
   affected scope. Label any interpretation or proposed change.
2. For a consequential choice, record the alternatives, tradeoffs and how to
   check the outcome. Use the [ADR process](../02-architecture/adr/README.md)
   for architectural choices.
3. Record the disposition and its basis. On acceptance, reflect the outcome
   in the current rules, contracts or design and link them to the decision.
4. When behavior changes, revisit the related checks and evidence. Keep the
   historical rationale available to readers of older revisions.

| Decision status | Meaning | Next status |
| --- | --- | --- |
| Proposed | Under discussion | Accepted or Rejected |
| Accepted | Adopted for the recorded scope | Deprecated or Superseded |
| Rejected | Considered and declined, with reasons | Final |
| Deprecated | Retired without a replacement | Final |
| Superseded | Replaced by a linked, accepted decision | Final |

Keep the original choice and rationale in a decided record. Correct typos
and maintain links and status in place. Write a new record for a material
change. When replacing a decision, link both records and update the current
rule and index together. A proposal leaves the existing decision in force.

Track adoption, implementation and verification separately. A team can
accept a rule before tooling exists to enforce it. When evidence expires,
the decision retains its status while the affected check needs a new run.

## Templates and automation

The repository owns the shared template for each record type. Projects
inherit it by reference and can document additional local requirements.
Keep authoring instructions with the template and task-specific guidance in
the relevant skill. Keep agent instructions short and point to the applicable
rules. The [layout guide](../02-architecture/documentation-layout.md#template-ownership)
identifies where each template belongs.

For future automation, put deterministic checks in `eng` and use the same
checks from local hooks and CI. Reviewers judge whether a proposal preserves
the intent of the source. Changes to acceptance criteria, assumptions or
verification strength should call out their effect on existing guarantees.

## Sources

- **Derived from** [Initial idea, Wave 1](../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1), items 2–4 on formal documents, mappings and protection of human inputs.
- **Derived from** [Tool choices, Wave 1](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) on shared local and CI checks and [Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on managed skills.
- **Informed by** the [workflow discussion](../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json), final assistant response `9a09e9e8-9c75-5ff8-b220-8851a753db17`, sections 1, 2 and 9 on rule placement and independent review.

### Documentation review

Agent summary of the maintainer's 2026-12-15 review in chat. The maintainer
explicitly distinguished human messages from agent output in the earlier
export and agreed to proceed with governance, traceability and layout
guidance, using ADRs as the first record type. The detailed conventions
here implement that direction.
