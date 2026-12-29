# Static site acceptance

## SITE-001

Refines [SITE-001](../03-requirements/documentation-site.md#site-001) via [AddPage](../07-operations/site/content/_content.gotmpl): for each mounted document produce one reading page, resolve [links](../07-operations/site/layouts/_markup/render-link.html) and index the resulting text.
Predicate: for one fixed checkout compare the complete source set with page identities, local link targets and search records. The correspondence depends on the files and their paths, independent of enumeration order.

Build into a fresh directory. Follow a translated acceptance link to
the right section and return to the original. Remove that target ID in
a disposable output copy. Merely producing the same page count must
not satisfy the link check. In the browser, search for an ID and Chinese
prose, open a result, switch languages and try a narrow screen.

Count Mermaid fences in the conversation export and its translation.
Each must have a diagram with accessible source and a local renderer.
Open the built pages offline and verify that every flowchart and sequence
diagram has visible nodes or participants and connecting arrows. A page
showing only highlighted Mermaid code fails this check.
