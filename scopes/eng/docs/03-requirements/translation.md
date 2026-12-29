# Local documentation translation

Basis: [Maintainer request for a versioned translation workflow](../04-contracts/translation.md#request).

## ENG-018

A contributor with a trusted checkout and local models can inspect the
terms for an English document, draft a Simplified Chinese translation
and check it against the source. Keep the glossary, context rules and
model instructions in the checkout. Use only the selected local model
socket. Do not require a GPU to inspect the plan or read the built site.

A translation must preserve code, links, identifiers and diagram sources.
Reject an incomplete draft, changed inputs or a broken rendering. Keep the
originals and published translations intact. A structurally valid candidate
still needs language review. See the [acceptance cases](../06-acceptance/translation.md#eng-018).
