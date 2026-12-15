# APM packages

## Source and consumer

An authored package owns its [Project ID](../01-governance/project-classification.md#project-identity)
and its skills. A consuming workspace chooses the dependencies and deployment
targets in its own `apm.yml`. The root manifest configures this workspace.
Its required name and version describe the consumer.

The first package is [review-adr](../../src/private/apm/review-adr/apm.yml).
It serves internal ADR reviews. The [skill](../../src/private/apm/review-adr/.apm/skills/review-adr/SKILL.md)
uses the consuming repository's conventions and evidence. This lets us
exercise a second consumer without making an external support commitment.

| Input | Owner | What to change |
| --- | --- | --- |
| [mise.toml](../../mise.toml) and [mise.lock](../../mise.lock) | Toolchain | APM CLI version |
| [apm.yml](../../apm.yml) and [apm.lock.yaml](../../apm.lock.yaml) | Workspace | Package selection, targets and locked contents |
| Package `apm.yml` and `.apm/skills/` | Source project | Package metadata and skill behavior |

## Install and update

After [installing the tools](../../README.md#local-checks), run
`mise exec -- apm install --frozen` from the repository root. The
`agent-skills` target deploys this skill to `.agents/skills/review-adr/`.
Keep the deployment and `apm_modules/` out of Git.

Edit the source package. Run `mise exec -- apm install --no-frozen` to
refresh the local snapshot, review the lockfile diff and run
`mise exec -- apm audit --ci`. Commit the source and lockfile together.
Run the [installation tests](../../tests/review-adr/README.md) when
changing the package or upgrading APM.

## Second workspace

Check out the desired producer revision alongside the consumer. Use a
[local dependency](https://microsoft.github.io/apm/producer/test-packages/)
such as `../producer/src/private/apm/review-adr` in the consumer. APM
locks the package contents. Replaying that lock still needs the checkout
at the declared path.

APM 0.40.3 failed to resolve a Git subdirectory dependency from a SHA-256
repository in a local mirror test. The same test passed with SHA-1.
On upgrade, rerun the [upstream reproducer](https://github.com/microsoft/apm/issues/6503)
before relying on direct Git installation from this repository.

## Sources

- **Derived from** [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on authored skills and their consumers, and [ADR-0002](adr/0002-group-source-by-visibility-and-kind.md) on project placement.
- **Informed by** the APM [manifest schema](https://microsoft.github.io/apm/reference/manifest-schema/) and [install behavior](https://microsoft.github.io/apm/reference/cli/install/). The example skill and initial target are implementation choices.
