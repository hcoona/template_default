# ADR-0010 — Read a versioned catalog export

## Status

Proposed

The repository hook exercises the producer. Adoption by the installed
engineering CLI remains open for maintainer review.

## Scope

The interface between the checkout's Pkl catalog and both commands of
the separately installed `eng` tool.

## Sources

### Human inputs

[Tool choices, Wave 2](../../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-2)
calls for Pkl to generate consistent outputs from one configuration.
[Initial idea, Wave 1](../../00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
requires an installable engineering tool. Neither specifies the transport.

### Prior decisions and constraints

[ADR-0004](0004-package-eng-as-a-dotnet-tool.md) places the consumer in
a .NET tool. [ADR-0009](0009-distinguish-groups-components-and-projects.md)
gives the catalog ownership and registration semantics. An incompatible
reader could miss a competing claim and return the wrong owner.

### Agent proposals and research

The agent compared the [Pkl CLI](https://pkl-lang.org/main/current/pkl-cli/index.html)
and [binding interfaces](https://pkl-lang.org/main/current/bindings-specification/index.html).
[Producer tests](../../../verification/catalog/README.md#typed-export)
and a [.NET prototype](../../../eng/verification/catalog-inputs.md)
exercised custom output, type mismatches and changes to the payload.

## Context

The installed binary can outlive the checkout that built it. An older
reader must recognize when the checkout expects different semantics,
even when an empty catalog still has exactly the same shape.

## Decision drivers

Preserve every declaration, detect incompatible inputs, reuse the
checkout's Pkl toolchain and keep a single authoritative catalog.

## Options considered

| Option | Completeness and compatibility | Operational cost |
| --- | --- | --- |
| Render `repoCatalog.pkl` directly | Custom module output can omit declarations. An unrelated module can render the same fields. | One process with the existing CLI. |
| Invoke the CLI on a typed, versioned export | Pkl checks the imported type and the consumer checks the format it understands. | One process per invocation plus JSON decoding. Requires the checkout's Pkl CLI. |
| Embed Pkl via the server protocol or `libpkl` | Allows finer control over evaluation. The host still needs a compatibility policy for catalog semantics. | Maintain protocol integration or ship a native binding, including its platform dependencies. |
| Commit generated JSON | Gives a stable reader input if regenerated correctly. Stale JSON can hide a new claim. | Needs a freshness check for every relevant local edit. |

## Decision

Use the checkout's [typed export](../../../verification/catalog/Export.pkl)
once per invocation through `pkl eval`. Bind compatibility to the
[export format](../../../eng/docs/04-contracts/catalog-evaluation.md#format-compatibility).
Keep project inspection in the CLI.

## Consequences

The catalog author supplies no extra version. A format change can
require an updated reader. A compatible schema edit needs no reinstall.
CLI startup cost remains unmeasured. Revisit embedding if repeated
evaluation or custom readers become necessary.

The checkout supplies the schema and generator. A format marker cannot
establish that the generator is honest or that every project is registered.
Review producer edits and verify the checkout independently.

## Confirmation

Run the [producer checks](../../../verification/catalog/README.md#typed-export)
and [input model](../../../eng/verification/README.md#catalog-inputs).
Exercise the [compatibility cases](../../../eng/docs/06-acceptance/first-version.md#catalog-compatibility)
against the installed binary before claiming the integration works.

## Related artifacts

- [Lookup and verification](../../../eng/docs/02-architecture/ownership.md)
- [Repository hook](../../01-governance/repository-checks.md#before-a-commit)

## Supersession

This proposal has no predecessor or replacement.
