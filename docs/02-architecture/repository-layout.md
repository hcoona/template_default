# Repository layout

## Project paths

The root [repoCatalog.pkl](../../repoCatalog.pkl) lists the source projects and
groups that the repository governs. Use a flat directory per project or
group. Keep a group's members together. Directory names locate files.
[Native project declarations](../01-governance/project-classification.md#project-identity)
supply the IDs used across the repository.

```text
repoCatalog.pkl
review-adr/
    src/review-adr/apm.yml
    tests/test_install.py
eng/
    docs/
    specs/
    verification/
```

The source package and tests of `review-adr` share an owner. The extra
directory under its `src/` works around an [APM collision](apm-packages.md#source-and-consumer).
The planned engineering CLI currently has [requirements and a model](../../eng/docs/README.md).
Register its owning `.csproj` when that file exists.

## Project placement

1. Give each independently supported project one directory. In
   [the catalog](../../repoCatalog.pkl), use its repository-relative path
   as a key under `projects`. For a group, put its path under `groups`
   and key each member by its path relative to the group.
2. Set `entry` to the owning native declaration relative to the project.
   Use the ecosystem's layout inside that directory. Keep helper build
   targets, workspace manifests, deployed copies and test runners out of
   the catalog unless they become separately governed source projects.
3. Record [support commitments](../01-governance/project-classification.md#delivery-contract)
   in `contracts` where applicable. Changing a commitment leaves the paths
   intact. Keep releases and publishing separate.
4. Create local `docs/`, `specs/`, `verification/` and `tests/` when they
   have content. Follow the [documentation guide](documentation-layout.md)
   and check which files the [native tools include](../../verification/project-layout.md).

The [worked example](../../verification/project-catalog/example.pkl)
places the client in `Checkout/Client/`. Its `package.json` can declare
`@example/checkout`. The package scope adds no directory or group.
`Checkout/tests/` holds group-owned suites. `Checkout/Client/tests/` holds
the client's own suites, including any that exercise other members.

## Nested projects

A dependency alone creates no ownership or membership. If a project
contains an independently governed child, register the child separately
under the same direct group, if any. A group needs no native source entry.
The current catalog supports one level of groups.

Nested projects [inherit enclosing rules](../01-governance/document-governance.md#scope-and-inheritance).
An invalid child entry leaves its ownership unresolved. Do not assign its
tests to a parent. A copy of a project under a suite is a fixture.

## Planned automation

The [engineering CLI requirements](../../eng/docs/03-requirements/first-version.md)
cover native identity checks, discovery and owner lookups. The
[active checks](../01-governance/repository-checks.md) have narrower
coverage. Review unexplained source entries and compare registered owners
across revisions when moving or removing projects.

## Sources

- [ADR-0005](adr/0005-keep-tests-with-their-owner.md) places tests with
  the scope promising the behavior.
- [ADR-0007](adr/0007-register-governed-projects-in-pkl.md) defines
  registration, membership and identity. It replaces category directories
  and their empty placeholders.
