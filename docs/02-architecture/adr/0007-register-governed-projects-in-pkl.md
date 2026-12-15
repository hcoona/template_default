# ADR-0007 — Register governed projects in Pkl

## Status

Proposed

The [current layout](../repository-layout.md#project-paths) still applies.
The [executable example](../../../verification/project-catalog/projects.pkl)
is a design probe.

## Scope

How a reviewer identifies the independently governed projects in a checkout,
their direct groups and the support commitments used to select shared rules.
[ADR-0005](0005-keep-tests-with-their-owner.md) addresses test placement.

## Sources

### Human inputs

[Initial idea, Wave 2](../../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-2)
raises audience, source versus test and supported use as potential policy
inputs. [Tool choices, Waves 2 and 3](../../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2)
calls for Pkl generation and governed APM skills in source. The
[chat review summary](../../03-requirements/project-groups.md#intent-and-constraints)
records the flat layout example and the latitude to use metadata.

### Prior decisions and constraints

[ADR-0002](0002-group-source-by-visibility-and-kind.md) encodes two
classifications in paths. [ADR-0003](0003-use-native-project-identities.md)
sets the native identity and uniqueness rules. [GROUP-005](../../03-requirements/project-groups.md#group-005)
proposes independent discovery and policy selection.

### Agent proposals and research

The agent proposed a typed catalog after comparing
[the same sample projects](../../../verification/project-catalog/README.md)
with different declarations. [Pkl type constraints](https://pkl-lang.org/main/current/language-reference/index.html#type-constraints)
support checking the input shape during evaluation.

## Context

An application can contain several build projects. A group may own a
workspace manifest and have no product of its own. A single package may
offer a supported library and an internal command. A fixed-depth walk
cannot recover these decisions from the file names.

## Decision drivers

Preserve one authority for each fact. Minimize edits on reclassification,
make governance changes reviewable and keep the package contents stable.

## Options considered

| Approach | How a project is identified | Cost |
| --- | --- | --- |
| Classification directories | Match a path and verify the native name. | One category per location. A policy change can move a project. |
| Native discovery | Inspect build or package declarations. | Requires another signal to separate a supported project from a helper or workspace. |
| Local metadata | Look for one marker per owner. | Moves with the project. Markers need discovery rules and can affect package inputs. |
| Explicit catalog | Register an owning entry relative to a project directory. | Moves require a path edit. New or removed registrations need independent review. |

JSON and Pkl both represented the catalog. Pkl lets the repository share
a typed definition and split a large group into a module. JSON offers
more direct access from other languages at the cost of a separate
validation step. Both need native identity checks.

## Decision

Try one `projects.pkl` at the repository root. Keep a group's member map
inline until it benefits from its own imported file. Each key locates a
directory relative to its containing repository or group. Each project
names the native entry that defines its identity. A group needs no native
entry. Do not maintain a second list of members or repeat Project IDs.

| Fact | Source |
| --- | --- |
| Independent owner and direct membership | Position in the catalog. A project outside a group is standalone. |
| Project ID | [Native declaration](../../01-governance/project-classification.md#project-identity) selected by `entry`. A directory can have a different name. |
| Supported use and audience | An explicit commitment when policy depends on it. The sample maps each use to its own audience. |
| Test owner and participants | [Local test proposal](0005-keep-tests-with-their-owner.md#decision) and the requirement or suite references. |
| Release contents and publication | [Separate release and publishing decisions](../../01-governance/project-classification.md#releases-and-publishing). |

Evaluate the complete catalog. Have `eng` validate roots and resolve native
names once. Pkl can consume that result to select targets for generated
configuration. Selecting a project does not identify individual files
inside it. For a mixed-use project, bind each check to the relevant
native targets and keep tests separate.

A missing commitment needed for a check is a diagnostic.
Neither tools nor reviewers should infer it from a package publication flag.

## Consequences

An audience change edits one commitment. Renaming a directory updates
its locator. Replacing the native project requires a new identity check.
A duplicate root, ambiguous owner or missing entry must fail verification
before generating policy. A helper cannot silently take over a missing entry.

A catalog cannot identify omissions on its own. Compare native candidates
with known owners and report unexplained ones for classification. During
review compare the resolved inventory against the base revision, including
removals inside a remaining parent. A new helper and a new independent
project can have identical native declarations. The maintainer decides
which contract exists.

The registry can describe projects at their existing locations first.
There is no need to combine a change of discovery method with moving
every project. Keep the authored APM skill in its source tree and verify
the consumer's lock separately if its location changes.

## Confirmation

Run the [catalog probes](../../../verification/project-catalog/README.md)
and [acceptance cases](../../06-acceptance/project-groups.md#group-005).
Before migration, verify the proposed `eng` lookups, native workspace
selection, APM frozen installation and generated rule coverage. The current
eng model uses a path ID and cannot establish these properties.

## Related artifacts

- [Current engineering CLI requirements](../../../src/private/app/eng/docs/03-requirements/first-version.md)
- [Project ownership checks](../../../verification/README.md)

## Supersession

On adoption this would replace [ADR-0002](0002-group-source-by-visibility-and-kind.md)
and the path requirement of [ADR-0003](0003-use-native-project-identities.md),
retaining repository-wide uniqueness and native IDs. Coordinate adoption
with [ADR-0005](0005-keep-tests-with-their-owner.md) because today's test
paths also rely on Project IDs. No accepted record changes during review.
