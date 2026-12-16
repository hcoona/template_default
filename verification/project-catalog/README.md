# Project discovery probes

These examples exercise [GROUP-005](../../docs/06-acceptance/project-groups.md#group-005)
for [ADR-0007](../../docs/02-architecture/adr/0007-register-governed-projects-in-pkl.md)
and [ADR-0008](../../docs/02-architecture/adr/0008-register-native-projects-with-their-owners.md).
The [root catalog](../../repoCatalog.pkl) and the fictional example share the
same type declarations.

## Reproduce the declaration check

Render the whole [sample](example.pkl), including all entries typed by
[Catalog.pkl](Catalog.pkl).

```sh
mise exec -- pkl eval -f json verification/project-catalog/example.pkl
mise exec -- uv run --locked pytest verification/test_catalog.py
```

Expect one standalone Project and four members of `Checkout`. The five
primary entries supply the Project IDs. The [schema tests](../test_catalog.py)
check the four additional projects owned by `Orders` and the one owned
by `Checkout` in the [registration example](../../docs/06-acceptance/project-groups.md#native-project-registrations).
Only the client has both a public library and an internal application.
An empty contract map means no commitments were supplied.

As a control, keep only `amends "Catalog.pkl"` in a copy beside the
schema. Rendering succeeds with empty `projects` and `groups` maps.
With two entries, give only the second an invalid audience. Rendering
fails even when the first entry is valid. The [CLI scenarios](../../eng/docs/06-acceptance/first-version.md#eng-002)
distinguish these outcomes.

In a temporary copy, try each of these variations separately. Expect
rendering to fail.

- Add an undeclared property, omit `entry` or give it a blank value.
- Repeat a project key, an entry property or a contract key in one object.
- Misspell `lib` or `private`, or use `../Other/eng.csproj` as the entry.
- Repeat a path in `additionalProjects` or include the owner's `entry`.
- Place the primary entry under `tests/` or give a group a file outside
  its own `tests/`.

For a Project, change an additional path from `tests/Unit.csproj` to
`src/Unit.csproj`. Both are valid paths. Check [suite placement](../../docs/01-governance/project-classification.md#tests)
separately when the file defines a test suite.

Add a top-level project at `Checkout/Client` while retaining the group
member. This **passes** the sample type checks. The two keys occur in
different maps. Final root and identity checks need the combined inventory.
The relative path constraint alone cannot establish filesystem containment.

## Probe for missed registrations

In a temporary checkout with the [local tools](../../README.md#local-checks),
run `mise exec -- hk check --all` on each variation starting from the
unchanged catalog. Compare the current hook with the [proposed discovery
check](../../eng/docs/06-acceptance/first-version.md#discovery).

| Variation | Current catalog check | Expected `eng verify projects` |
| --- | --- | --- |
| Leave both skills registered and the root workspace files in place | Pass | Pass with two source projects |
| Add an unregistered `Client/package.json` | Pass | Report the file and fail |
| Add the same file under `review-adr/Client/` instead | Pass | Report the nested file and fail |
| Add a native test project at `review-adr/tests/Extra.csproj` | Pass | Report the unregistered test project and fail |
| Delete `review-adr/src/review-adr/apm.yml` | Pass | Report the missing entry and fail |

For each Node.js example use `{"name":"local-client","version":"1.0.0","private":true}`.
Use this declaration for the test project.

```xml
<Project Sdk="Microsoft.NET.Sdk">
    <PropertyGroup>
        <TargetFramework>net11.0</TargetFramework>
        <IsTestProject>true</IsTestProject>
    </PropertyGroup>
</Project>
```

End each file with a newline. Check before and after staging the file.
The rendered catalog stays identical in all five cases. Only a separate
observation of the checkout can distinguish them.

## Check native discovery

Rendering the sample does not read the native files. Use these inputs
for the [project verification scenarios](../../eng/docs/06-acceptance/first-version.md#eng-002).
Give the five primary entries the following native names.

| Location | Expected Project ID |
| --- | --- |
| `eng` | `eng` |
| `Checkout/Orders` | `Orders` |
| `Checkout/Client` | `@example/checkout` |
| `Checkout/Parser` | `order-parser` from `Order_Parser` |
| `Checkout/Worker` | `Checkout` from `Checkout.csproj` |

Create the five additional projects at their declared paths. Add a
workspace manifest at `Checkout`, a template at
`Checkout/tests/Orders.csproj.in` and an installed dependency. The same
five Project IDs should resolve. The group `Checkout` and the Project
named `Checkout` must keep separate test roots. Use the [review model](../README.md#project-discovery)
for changes between two resolved inventories.
