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
    src/review-adr/
        apm.yml
        SKILL.md
    tests/test_install.py
eng/
    docs/
    specs/
    verification/
```

The [skill bundle](apm-packages.md#source-and-consumer) and the tests
of `review-adr` share an owner. Only the bundle goes to consumers.
The planned engineering CLI currently has [requirements and a model](../../eng/docs/README.md).
Register its owning `.csproj` when that file exists.

## Project placement

1. Register every independently governed source project exactly once in
   [the catalog](../../repoCatalog.pkl) in the change that introduces it.
   This includes private and nested projects and helpers that gain an
   [independent contract](../01-governance/project-classification.md#delivery-contract).
   Use the repository-relative project directory as a key under `projects`.
   For a group, put its path under `groups` and key each member by its
   path relative to the group.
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
tests to a parent. A project copy used as test input is a fixture.

## Planned automation

The [current hook](../01-governance/repository-checks.md#before-a-commit)
checks the shape of declarations. The [engineering CLI draft](../../eng/docs/03-requirements/first-version.md#eng-002)
proposes a separate check for omissions. During review, check added or repurposed
manifests against the [discovery rules](../03-requirements/project-groups.md#discovery)
and [compare owners](../03-requirements/project-groups.md#comparing-revisions)
when moving or removing projects.

## Sources

- [ADR-0005](adr/0005-keep-tests-with-their-owner.md) places tests with
  the scope promising the behavior.
- [ADR-0007](adr/0007-register-governed-projects-in-pkl.md) defines
  registration, membership and identity. It replaces category directories
  and their empty placeholders.
