# template_default

Repository template for multi-project setups (including projects with multiple subprojects), built around a workflow from human requirements to code, verification, and maintenance.

## Overview

Start from human requirements and constraints, refine them layer by layer (such as with TLA+ specs), and carry through to implementation, testing, acceptance, and maintenance.

## Key Ideas

- **Human input traceability**: Break human inputs down into formal documents (business decisions, architectural decisions, repository rules, engineering rules, operations rules) with explicit links back to the original input.
- **Layered modeling and refinement**: Define external behavior and protocols before writing implementation code, backed by deterministic checks and CI gates.
- **Managed engineering CLI (`eng`)**: Build and maintain `eng` as a normal software project under the same governance rules, rather than ad-hoc scripts.
- **Protected human inputs**: Keep [docs/00-human-input/](./docs/00-human-input/) append-only in principle (wording and typo fixes only). Use hooks to prevent agents from diluting or bypassing constraints, plus PR review.

## Status

Early bootstrap.

- Initial notes: [2026-12-14_01_initial-idea.md](./docs/00-human-input/2026-12-14_01_initial-idea.md)
- Reference discussion: [2026-12-14_01_tla-to-csharp-workflow.json](./docs/00-human-input/2026-12-14_01_tla-to-csharp-workflow.json)
