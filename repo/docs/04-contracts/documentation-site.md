# Building the documentation site

## Request and scope

**Agent summary of the maintainer's request, 2026-12-28.** Generate a
static site from the documentation after translating it into Simplified
Chinese. Hugo, Chinese as the default, full-text search and local preview
are implementation choices. This request does not authorize publishing.

The maintainer subsequently reported that Mermaid diagrams appeared
as code in the generated pages.

## Local use

From a trusted checkout with mise configured, run the following commands.

```sh
mise install --locked hugo
mise run docs
mise run docs server --renderToMemory --disableFastRender --bind 127.0.0.1 --port 1313
```

Open [the local preview](http://127.0.0.1:1313/) or the generated
`.site/index.html`. The preview command builds its own copy. For a portable
snapshot, build into an empty destination and keep the HTML, styles,
scripts and search data together. The build includes original notes and
conversation text. Review the contents before sharing a snapshot.
The site includes offline copies of the machine-readable glossary, sense
rules and prompts. Links to code and other repository assets open GitHub
on the configured branch.

The first build with an empty Hugo cache downloads the pinned Mermaid
browser bundle from jsDelivr and checks its SHA-256 against the npm
release. The built site contains the renderer. Reading diagrams offline
works directly from the files with JavaScript enabled. Click a diagram
to enlarge it or restore its size. Expand **Mermaid source** to copy it.

## Rendering

For [SITE-001](../03-requirements/documentation-site.md#site-001), Hugo
mounts the documentation as read-only build inputs. Its content adapter
maps each source path to a page and pairs translations using their
original links. The link hook resolves paths relative to the **source**
document. A translated heading can retain the original fragment via
an explicit anchor. Browser search reads a generated local index.
No translation service or application backend is required at read time.
The [code block hook](../07-operations/site/layouts/_markup/render-codeblock-mermaid.html)
marks pages that need the [local renderer](../07-operations/site/static/diagrams.js).
To update Mermaid, change the version and digest in the
[bundle template](../07-operations/site/layouts/_partials/mermaid.html)
and refresh its license from the same release.
See the [acceptance cases](../06-acceptance/documentation-site.md#site-001).
