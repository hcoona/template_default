# 2026-12-14 Tool Choices

## 2026-12-14 Wave 1

At present, I am mainly considering the languages and tools that I personally use heavily.

For languages, the primary focus is supporting C#, Python, and TypeScript/JavaScript.

For toolchains, use jdx MISE as the meta-tool manager, while each ecosystem uses its own native toolchain for management, for example:

1. .NET: use `dotnet tool` to manage tools
2. Python: use `uv` to manage tools
3. TypeScript/JavaScript: use `pnpm` to manage tools

MISE, dotnet, uv, and pnpm all support enabling lockfiles.

Upgrades of locked dependencies are handled and automated by self-hosted Renovate (running via the repository's native pipeline, such as GitHub Actions or Azure DevOps Pipeline). The reason for this is that Dependabot has long lacked proper lockfile management and basically does not work properly. Renovate will also require some customized post-processing work for our repository.

Use jdx HK for commit hook management, and run the same hooks in CI as well to ensure consistency between local environments and CI.

Commit messages should also be managed and checked with HK, following the Conventional Commits specification, with titles kept in APA style (not AP style).

## 2026-12-14 Wave 2

We should use apple/pkl to solve the consistency problem of generating multiple files from a single configuration, though HK may be needed for additional checks and guarantees.

.gitattributes should include all of our file extensions to ensure consistency when handling these files across different environments.

## 2026-12-14 Wave 3

We should use github.com/microsoft/apm for agent/skill/... management. If we write new skills, they should be placed into the src directory as a formal project in the repository. Then they can be discovered and managed by apm consistently across the repository or installed by the other repositories as needed.
