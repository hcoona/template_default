# Translation checks

## ENG-018

Refines [ENG-018](../03-requirements/translation.md#eng-018) via [RunAsync](../../src/Translation.cs): match the declared inputs and draft to the selected documents before accepting rendered pages.
Predicate: for fixed checkout bytes, term rules and local replies, each source has one destination and each source unit has one corresponding result. Reparse the output and compare its Markdown structure, code, identifiers and link destinations to the localized source. Ordering of independent model responses cannot change their source positions.

Run [the command test](../../tests/test_translation.py) on a checkout with
a relative link, a table, a requirement ID and a Mermaid block. Compare
the generated file with the expected translation. Keep the draft and
change only the glossary. The same review must now fail. Restore the
glossary and make the reviewer omit a protected span. Reject that result
even when the server reports normal completion. Check source and target
bytes after both cases.

For real models use [the local workflow](../04-contracts/translation.md#local-use).
Compare the proposed wording with the source and its surrounding section.
Check references and diagram rendering in the [site](../../../../repo/docs/06-acceptance/documentation-site.md#site-001)
after adopting a candidate. A fixture server checks protocol behavior,
not language quality.
