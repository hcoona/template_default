# Repository checks

See [the ecosystem defaults](../02-architecture/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)
when adding a project. The checks active today are listed below.

For tools declared in [mise.toml](../../mise.toml), use the major
version for a stable SemVer release and the major and minor for a 0.x
release. Keep resolved versions and available checksums in [mise.lock](../../mise.lock).
Use `mise lock --bump` to refresh the lock within the declared ranges.

To upgrade the .NET SDK, change `sdk.version` in [global.json](../../global.json)
and run `mise lock`. Review both files together.

## Before a commit

[hk.pkl](../../hk.pkl) shares read-only checks between `pre-commit` and
`hk check --all`. They report conflict markers, trailing whitespace and
missing or extra final newlines in text files. Authors make any corrections,
including changes to
[original inputs](document-governance.md#original-input).

The [index check](../../verification/adr-index.pkl) compares the
[repository ADR index](../02-architecture/adr/README.md#index) with the
number, filename, title and status of each record. It skips the template.

The `project-catalog` check renders [repoCatalog.pkl](../../repoCatalog.pkl)
in full so [Pkl constraints](../../verification/project-catalog/Catalog.pkl)
apply to each entry. It covers the declaration shape, including required
entry paths and declared contract values. The [catalog probes](../../verification/project-catalog/README.md)
distinguish these checks from planned native identity and filesystem checks.

## Commit messages

Write [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
Apply [APA title case](https://apastyle.apa.org/style-grammar-guidelines/capitalization/title-case)
to the English description after the prefix. For example,
`docs(adr): Link Decisions From the Index` capitalizes `From` and keeps
`the` lowercase. Preserve the spelling of identifiers and tool names.

`commit-msg` uses hk's default commit types and exemptions for Git-generated
subjects and autosquash. The [title check](../../verification/commit-title.pkl)
checks the first word, common short function words and words of four or
more letters. Put literal code in backticks. Reviewers resolve parts of
speech, proper names and compounds. Run this hook separately for each
message under review. The full file check has no commit message to inspect.

## Sources

- **Derived from** [Tool choices, Wave 1](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-1) on shared hooks and commit messages and [Wave 2](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2) on Pkl and file attributes.
- **Derived from** [Dependency version management](../00-human-input/2026-12-14_03_dependency-version-management.md) on declaring stable version ranges and locking exact versions.
- **Informed by** the [editor settings](../../.editorconfig) and [ADR maintenance rules](../02-architecture/adr/README.md#revisiting-a-choice) when selecting the first checks.
