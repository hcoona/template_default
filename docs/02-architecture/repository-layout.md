# Repository layout

## Project paths

The root [repoCatalog.pkl](../../repoCatalog.pkl) lists Projects, groups
and their [native projects](../01-governance/project-classification.md).
Use a flat directory per Project or group. Keep a group's members together.
Directory names locate files. The primary native declaration supplies
the [Project ID](../01-governance/project-classification.md#project-identity).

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

Register each native project exactly once in [the catalog](../../repoCatalog.pkl)
in the change that introduces it. This includes internal helpers,
private Projects, nested Projects and native test projects.

1. Key standalone Projects under `projects` and groups under `groups`
   by repository-relative directory. Use a group's own `projects` map
   for its members, with paths relative to the group.
2. Set each Project's `entry` to the native declaration that supplies
   its ID. List its other declarations together in `additionalProjects`.
   A group has no `entry`. Use its own `additionalProjects` for native
   projects under the group's `tests/`. All file paths are relative to
   the owning Project or group. Omit empty lists.
3. Record [support commitments](../01-governance/project-classification.md#delivery-contract)
   on the Project in `contracts` where applicable. When a helper becomes
   independent, move its declaration from `additionalProjects` to the
   new Project's `entry` in the same change.
4. Create local `docs/`, `specs/`, `verification/` and `tests/` when they
   have content. Follow the [documentation guide](documentation-layout.md)
   and check the [native build and test inputs](#native-build-and-test-inputs).

In the [worked catalog](../../verification/project-catalog/example.pkl),
`Orders` selects `src/Orders.csproj` as its entry. It lists the rules
library, both test projects and their shared utilities together.
`Checkout` registers the end-to-end project directly. Keep the primary
entry outside `tests/` and [test suites](../01-governance/project-classification.md#tests)
inside the owner's `tests/`.

A test file such as `review-adr/tests/test_install.py`
has no native project declaration of its own. It belongs to the local
suite without a separate catalog entry. The [discovery rule](../03-requirements/project-groups.md#discovery)
also distinguishes native projects from configuration and fixtures.
For a sample manifest, keep a [template](../../verification/fixtures/Project.csproj.in)
in the suite and give it the native filename in a temporary directory.
The [discovery proposal](../../eng/docs/03-requirements/first-version.md#copies-and-fixtures)
checks native filenames even under `tests/fixtures/`.

## Native build and test inputs

Start with the owner's `tests/` beside the source tree. A nested Project
can use the same layout. In the [nested scenario](../06-acceptance/project-groups.md#group-004),
`Rules` has its own contract. Its directory sits beside `Orders/src/` and
`Orders/tests/` and has its own `src/` and `tests/`.

| Ecosystem | Starting point | How to keep the parent independent |
| --- | --- | --- |
| [C#](../../verification/project-layout.md#c-compile-inputs) | Put the main project file in `src/`. Give each test project and helper its own directory. | Share build and package defaults at the repository root. Scope library-only overrides to the library project or its `src/` subtree. |
| [Python](../../verification/project-layout.md#python) | Keep `pyproject.toml` at the Project root and the import package under `src/`. | Select the suite by path. Inspect both the wheel and source distribution. |
| [TypeScript and JavaScript](../../verification/project-layout.md#typescript-and-javascript) | Keep `package.json` at the Project root. Use `src/` for implementation and a separate output directory for compiled packages. | Select local tests explicitly. Check test types as well as source types. Limit package contents to delivery inputs. |
| [APM](apm-packages.md#source-and-consumer) | Put a skill bundle in `src/<skill-name>/`. | Keep the owner's tests and child projects outside the directory locked by consumers. |

For a single suite, run the native test command against its test project
or directory. A group test can reference several members while keeping
its own inputs in the group's `tests/`. If the owner has no suite, leave
that selection empty. A recursive search can pick up its children's tests.

## Nested projects

A dependency alone creates no ownership or membership. If a project
contains an independently governed child, register the child separately
under the same direct group, if any. For example, register `Orders` and
`Orders/Rules` in the same group's `projects` map. A standalone entry
for `Checkout/Orders/Rules` would lose that membership.

Reserve the [entire local test tree](../03-requirements/project-groups.md#group-004)
for its owner. Put an independent child beside `Orders/tests/`. Placing
it inside that directory can make [pytest collect both suites](../../verification/project-layout.md#python)
even when selecting the parent's test directory explicitly. Register
native test projects and helpers there in the owner's `additionalProjects`.
A group needs no native source entry. The current catalog supports one
level of groups.

Nested projects [inherit enclosing rules](../01-governance/document-governance.md#scope-and-inheritance).
An invalid child entry leaves its ownership unresolved. Do not assign its
tests to a parent.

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
  membership, identity and support commitments.
- [ADR-0008](adr/0008-register-native-projects-with-their-owners.md)
  defines native project registration under each owner.
