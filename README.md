# template_default

A repository template for multiple projects and nested subprojects.

## Overview

Start from human requirements and constraints. Refine them into contracts,
behavioral models such as TLA+ specifications, and implementation designs.
Trace each guarantee through testing, acceptance and maintenance.

## Key Ideas

- **Traceable decisions.** Link each business decision, architecture decision or rule to the [specific inputs that support it](docs/01-governance/traceability.md).
- **Protected human inputs.** Treat original material as append-only apart from wording and typo corrections. Preserve each speaker's role in a [mixed conversation](docs/01-governance/traceability.md#a-mixed-conversation).
- **Layered verification.** Define behavior and protocols before implementation. Record which inputs each [verification result](docs/01-governance/traceability.md#following-a-change) covers.
- **Managed engineering CLI.** Develop and install `eng` as a software project under the same [governance rules](docs/01-governance/document-governance.md) as other projects.

## Repository design

- [Documentation guide](docs/README.md) explains how to find the applicable rules, trace their sources and record decisions.
- [Repository layout](docs/02-architecture/repository-layout.md) describes where projects and tests belong.
- [Project classification](docs/01-governance/project-classification.md) covers native project IDs, consumer commitments and how projects relate to releases and publishing.
- [Architecture decision records](docs/02-architecture/adr/README.md) explain the choices behind the current design.

## Status

The template currently provides the directory structure, document conventions
and decision records. Project discovery through `eng`, hooks protecting human
inputs, independent agent review of input changes and automated CI checks
are planned work.

The [initial goals](docs/00-human-input/2026-12-14_01_initial-idea.md#2026-12-14-wave-1)
and [tool choices](docs/00-human-input/2026-12-14_02_initial-tools-choices.md)
describe the intended workflow. The [earlier discussion](docs/00-human-input/2026-12-14_01_tla-to-csharp-workflow.json)
includes both human questions and agent proposals.
