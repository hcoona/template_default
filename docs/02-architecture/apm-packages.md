# APM packages

## Source and consumer

An authored package owns its [Project ID](../01-governance/project-classification.md#project-identity)
and its skills. A consuming workspace chooses the dependencies and deployment
targets in its own `apm.yml`. The root manifest configures this workspace.
Its required name and version describe the consumer.

Each review skill can be installed independently. Both use the consuming
repository's conventions and evidence.

| Skill | Review focus | Acceptance cases |
| --- | --- | --- |
| [review-docs](../../review-docs/src/review-docs/.apm/skills/review-docs/SKILL.md) | Current guidance, duplicated rules, attribution and evidence | [Documentation review](../../review-docs/tests/README.md) |
| [review-adr](../../review-adr/src/review-adr/.apm/skills/review-adr/SKILL.md) | Decision scope, alternatives, consequences and supersession | [ADR review](../../review-adr/tests/README.md) |

Keep the local package directory's final component distinct among APM
dependencies. Two local paths ending in `src` can collide and leave a
skill missing after a successful install ([APM #6544](https://github.com/microsoft/apm/issues/6544)).
Use a distinct name under each project's `src/`.

| Input | Owner | What to change |
| --- | --- | --- |
| [mise.toml](../../mise.toml) and [mise.lock](../../mise.lock) | Toolchain | APM CLI version |
| [apm.yml](../../apm.yml) and [apm.lock.yaml](../../apm.lock.yaml) | Workspace | Package selection, targets and locked contents |
| Package `apm.yml` and `.apm/skills/` | Source project | Package metadata and skill behavior |

## Install and update

After [installing the tools](../../README.md#local-checks), run
`mise exec -- apm install --frozen` from the repository root. The
`agent-skills` target deploys each skill to `.agents/skills/<name>/`.
Keep deployments and `apm_modules/` out of Git.

Edit the source package. Run `mise exec -- apm install --no-frozen` to
refresh the local snapshot, review the lockfile diff and run
`mise exec -- apm audit --ci`. Commit the source and lockfile together.
When changing a package or upgrading APM, run
`mise exec -- uv run --locked pytest -m apm`. This checks the
[workspace deployments](../../verification/test_apm.py) against their
sources and exercises a [second consumer](../../review-adr/tests/test_install.py).

## Second workspace

Check out the desired producer revision alongside the consumer. Use a
[local dependency](https://microsoft.github.io/apm/producer/test-packages/)
such as `../producer/review-adr/src/review-adr` in the consumer. APM
locks the package contents. Replaying that lock still needs the checkout
at the declared path.

APM 0.40.3 failed to resolve a Git subdirectory dependency from a SHA-256
repository in a local mirror test. The same test passed with SHA-1.
On upgrade, rerun the [upstream reproducer](https://github.com/microsoft/apm/issues/6503)
before relying on direct Git installation from this repository.

## Sources

- **Derived from** [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on authored skills and their consumers, and [ADR-0007](adr/0007-register-governed-projects-in-pkl.md) on registration.
- **Informed by** the APM [manifest schema](https://microsoft.github.io/apm/reference/manifest-schema/) and [install behavior](https://microsoft.github.io/apm/reference/cli/install/).
