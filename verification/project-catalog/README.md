# Project discovery probes

These examples exercise [GROUP-005](../../docs/06-acceptance/project-groups.md#group-005)
for [ADR-0007](../../docs/02-architecture/adr/0007-register-governed-projects-in-pkl.md).
The [root catalog](../../projects.pkl) and the fictional example share the
same type declarations.

## Reproduce the declaration check

Render the whole [sample](example.pkl), including all entries typed by
[Catalog.pkl](Catalog.pkl).

```sh
mise exec -- pkl eval -f json verification/project-catalog/example.pkl
```

Expect one standalone project and four members of `Checkout`. Only the
client has both a public library and an internal application. The empty
contract maps mean no declarations were supplied.

In a temporary copy, change one fact at a time. With Pkl 0.33.1 each of
the following edits failed full rendering on Linux x64 on 2026-12-15.

- Add an undeclared property, omit `entry` or give it a blank value.
- Repeat a project key, an entry property or a contract key in one object.
- Misspell `lib` or `private`, or use `../Other/eng.csproj` as the entry.

Add a top-level project at `Checkout/Client` while retaining the group
member. This **passes** the sample type checks. The two keys occur in
different maps. Final root and identity checks need the combined inventory.
The relative path constraint alone cannot establish filesystem containment.

## Compare discovery strategies

The following observations come from separate temporary fixtures on
2026-12-15. The rendering command above covers the declaration check only.

Give the five sample entries the following native names.

| Location | Expected Project ID |
| --- | --- |
| `eng` | `eng` |
| `Checkout/Orders` | `Orders` |
| `Checkout/Client` | `@example/checkout` |
| `Checkout/Parser` | `order-parser` from `Order_Parser` |
| `Checkout/Worker` | `Checkout` from `Checkout.csproj` |

Add a workspace package at `Checkout`, a helper under `Orders/src`,
two test projects for Orders, one for Worker, a group test, a package
fixture in that test and an installed dependency. Counting native files
gave 13 candidates. Excluding `tests` and `node_modules` left seven,
including the workspace and helper. Neither file alone says which
contracts the repository maintains independently.

A temporary reader compared one Pkl file, a Pkl import for Checkout,
equivalent JSON and six local markers. All gave the same five IDs and
three test roots after sorting. The group and project named `Checkout`
kept separate tests. Changing the client's library audience removed it
from the public library selection while leaving the internal application
and test lists intact.

The reader rejected competing roots, inconsistent membership, a path
escape, a missing native entry, a fixture registration, a normalized
Python ID collision and a case-only root collision. These were prototype
checks on synthetic input. The planned `eng` commands have not run.

Removing Orders from the catalog left its entry and helper outside the
remaining project roots. Removing only a nested registration while its
parent remained left no such gap. Comparing resolved IDs between revisions
exposed both removals.

## Compare formats and file placement

- With `pkl:json` and `useMapping = true`, the [JSON parser](https://pkl-lang.org/package-docs/pkl/current/json/Parser.html)
  kept the last of two `project` keys in the probe. .NET SDK 11.0.101
  rejected the input with [AllowDuplicateProperties](https://learn.microsoft.com/en-us/dotnet/api/system.text.json.jsondocumentoptions.allowduplicateproperties)
  set to false. JSON remains viable with strict validation.
- Copy the local APM dependency and workspace inputs at `2ec58f2`.
  APM 0.40.3 passed `apm install --frozen` on the original copy. Adding
  `scope.json` beside the package's `apm.yml` caused a snapshot mismatch.
  Moving the information to a file at the repository root restored the
  frozen install with the same lock. A local declaration outside the
  package also avoids this [snapshot problem](../project-layout.md#apm-local-dependency).
