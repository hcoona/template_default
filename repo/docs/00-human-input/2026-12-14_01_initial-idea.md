# 2026-12-14 Initial Idea

## 2026-12-14 Wave 1

My earliest ideas are recorded in [this conversation log](2026-12-14_01_tla-to-csharp-workflow.json).

That is to say, I want end-to-end process management: starting from human-provided requirements and constraints, modeling and refining layer by layer, and ultimately generating the entire project codebase, as well as handling subsequent acceptance and maintenance.

I basically agree with the contents of this conversation log, though there are a few minor discrepancies and additions that need adjustment.

1. The `eng` tool should not be ad-hoc or loosely assembled; it should be managed and installed like a normal software engineering project, and also follow this governance process of ours.
2. Human inputs should be further broken down, understood, and organized into formal documents; the formal documents should have relationship mapping records linking them to the original human inputs.
3. We will likely need to extract at least the following from human inputs (not limited to these; these are just some aspects that came to mind):
    1. Business decisions
    2. Architectural decisions
    3. Repository rules
    4. Engineering rules
    5. Operations rules
4. There should be hooks to restrict Agents from editing human inputs, ensuring that human inputs are not watered down by Agents or used to bypass restrictions. In principle, they are append-only, allowing changes to wording and typos, with an additional AI Agent reviewing changes during the PR process.

## 2026-12-14 Wave 2

We may need to distinguish the dimensions for projects, for the reason they may have different shared governance rules, shared configurations, etc.

1. Private vs Public
2. Source vs Test
3. App vs Library, github.com/microsoft/apm Package, etc.

## 2026-12-14 Wave 3

Note that [the conversation log](2026-12-14_01_tla-to-csharp-workflow.json) contains both input from a human and responses from an AI Agent. Do not assume that all content is human-provided.
