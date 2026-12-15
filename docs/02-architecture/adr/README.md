# Architecture decision records

Use an ADR for a choice whose rationale is likely to matter later. Good
candidates include costly reversals, a tradeoff between viable designs or
a change to a shared boundary. Keep routine fixes and local implementation
details with the code or the relevant design.

## Index

| Record | Decision | Status |
| --- | --- | --- |
| [ADR-0001](0001-locate-tests-by-project-id.md) | Locate tests by native Project ID | Accepted |
| [ADR-0002](0002-group-source-by-visibility-and-kind.md) | Group source projects by visibility and kind | Accepted |
| [ADR-0003](0003-use-native-project-identities.md) | Use native project identities | Accepted |

## Writing a record

1. Choose the scope that owns the decision using the
   [documentation layout](../documentation-layout.md). Record a shared
   decision once and link to it from the affected projects.
2. Copy the [shared template](0000-template.md) into that scope's ADR
   directory as `NNNN-short-title.md`. Use the next unused local number,
   starting at `0001`. Reserve `0000` for the template. Resolve concurrent
   numbering collisions before merging and keep published numbers stable.
3. Start with `Proposed`. Replace the prompts, explain the real alternatives
   and tradeoffs, and identify the checks or observations that could expose
   a violation. Follow the [source attribution rules](../../01-governance/traceability.md#recording-the-basis-for-a-decision).
4. Add the link, title and status to the local index. On review, record the
   disposition in the ADR and update the index and any affected current
   rules in the same change. The ADR owns its status.

## Revisiting a choice

Follow the [decision lifecycle](../../01-governance/document-governance.md#maintaining-decisions-and-current-rules).
For a replacement, keep the earlier decision in effect until the new one
is accepted. Then mark the earlier record `Superseded` and link the pair
in both directions. Use `Deprecated` when retiring a choice without a
replacement. Preserve declined proposals as `Rejected` with the rationale.

## Design references

The [documentation review](../../01-governance/document-governance.md#documentation-review)
selected ADRs as the first record type. The index and workflow draw on
[Helix's ADR guide](https://github.com/jm424/helix/blob/82600879ce026c967eada162b9380021270009f5/docs/adr/README.md)
and [template](https://github.com/jm424/helix/blob/82600879ce026c967eada162b9380021270009f5/docs/adr/0000-template.md).
The [MADR template](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md)
informed the decision drivers and confirmation sections.
