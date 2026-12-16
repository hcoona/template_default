# APM packages

## Source and consumer

Each review component takes its [Component ID](../01-governance/component-classification.md#component-identity)
from its authored package's `apm.yml`. A consuming workspace selects
dependencies and deployment targets in its own `apm.yml`. The root manifest configures this workspace.
Its required name and version describe the consumer.

Each review skill is an independently installable
[HYBRID bundle](https://microsoft.github.io/apm/reference/package-types/#skill-bundle-skillmd-at-root).
Put `SKILL.md` beside `apm.yml` in `src/<skill-name>/`. The directory
name must match the [skill name](https://agentskills.io/specification#name-field).
APM deploys the whole bundle, including its manifest. Keep tests outside
the bundle so edits to tests leave the consumer's locked snapshot intact.

| Skill | Review focus | Acceptance cases |
| --- | --- | --- |
| [review-docs](../../review-docs/src/review-docs/SKILL.md) | Current guidance, duplicated rules, attribution and evidence | [Documentation review](../../review-docs/tests/README.md) |
| [review-adr](../../review-adr/src/review-adr/SKILL.md) | Decision scope, alternatives, consequences and supersession | [ADR review](../../review-adr/tests/README.md) |

Distinct bundle names also avoid a [local dependency collision](https://github.com/microsoft/apm/issues/6544).
APM 0.40.3 can deploy just one of two dependencies with the same final
directory name when neither has an alias.

| Input | Owner | What to change |
| --- | --- | --- |
| [mise.toml](../../mise.toml) and [mise.lock](../../mise.lock) | Toolchain | APM CLI version |
| [apm.yml](../../apm.yml) and [apm.lock.yaml](../../apm.lock.yaml) | Workspace | Package selection, targets and locked contents |
| Package `apm.yml` and `SKILL.md` | Authoring component | Package metadata and skill behavior |

## Install and update

After [installing the tools](../../README.md#local-checks), run
`mise exec -- apm install --frozen` from the repository root. The
`agent-skills` target deploys each skill to `.agents/skills/<name>/`.
Keep deployments and `apm_modules/` out of Git.

If APM reports “no trustworthy local deployment baseline”, compare the
affected deployment with its source. Move that deployment directory
aside, retry the frozen install and reconcile any local edits before
discarding the backup.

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

- **Derived from** [Tool choices, Wave 3](../00-human-input/2026-12-14_02_initial-tools-choices.md#2026-12-14-wave-3) on authored skills and their consumers, and [ADR-0009](adr/0009-distinguish-groups-components-and-projects.md) on registration.
- **Agent summary of the 2026-12-15 layout review.** The maintainer approved HYBRID bundles for the two review skills, with their existing package identities and separate test directories.
- **Informed by** the APM [manifest schema](https://microsoft.github.io/apm/reference/manifest-schema/) and [install behavior](https://microsoft.github.io/apm/reference/cli/install/).
