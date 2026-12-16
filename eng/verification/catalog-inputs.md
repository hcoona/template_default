# Catalog input probes

These are observations from an isolated .NET 11 console prototype on
WSL with SDK 11.0.101, runtime 11.0.1 and Pkl 0.33.1. They inform
[the proposed reader](../docs/04-contracts/catalog-evaluation.md) and
[file observations](../docs/04-contracts/project-inspection.md).
The [installed CLI scenarios](../docs/06-acceptance/first-version.md#catalog-compatibility)
remain open.

## Reader compatibility

Start a child process for the [typed export](../../verification/catalog/README.md#typed-export)
using the arguments in [hk.pkl](../../hk.pkl). Set its working directory
to the sample checkout, including a space in the path. Capture stdout
and stderr separately and wait for completion.

Use positional records for the envelope, catalog, group and component.
Map paths and contracts with string-keyed dictionaries and paths in lists
with `List<string>`. Use non-nullable constructor parameters. Compare
two `System.Text.Json` configurations on the same inputs.

- Baseline uses camel-case property names and otherwise default settings.
- Strict adds `AllowDuplicateProperties = false`,
  `RespectNullableAnnotations = true`,
  [`RespectRequiredConstructorParameters = true`](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/required-properties)
  and [`UnmappedMemberHandling = Disallow`](https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/missing-members).

For each checkout variation, start from the [sample](../../verification/catalog/example.pkl)
installed as `repoCatalog.pkl` with its schema path adjusted. Keep
the reader unchanged.

| Checkout variation | Baseline | Strict |
| --- | --- | --- |
| Sample with the current export | Decoded version 1 | Decoded version 1 |
| Replace the version with 2 | Decoded version 2 | Decoded version 2 |
| Omit the version | Supplied 0 | Rejected |
| Add a string property with a default to the component class | Ignored the new field | Rejected |

For a second control, vary a JSON document containing one component
with `package.json` as its primary project, empty lists and empty maps.

| Document variation | Baseline | Strict |
| --- | --- | --- |
| Empty catalog, valid version | Decoded | Decoded |
| Duplicate version, component key or primary project property | Decoded | Rejected |
| Rename `primaryProject` or replace the groups map with null | Decoded | Rejected |
| Null root, null component value or null additional path | Returned null or retained null data | Same |
| Unknown contract kind or `../package.json` | Decoded | Decoded |
| Truncated JSON or two consecutive documents | Rejected | Rejected |

A successful read into these types leaves the version, collection
elements and allowed values to check explicitly. The observations
do not establish a particular C# representation for the shipped tool.

## File observations

In a disposable directory as an unprivileged user, compare
[`File.Exists`](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.exists)
with `File.OpenRead` followed by `JsonDocument.Parse`. Start each case
with a file containing `{"name":"local"}`. Restore permissions before
removing the temporary directory.

| Variation | Exists | Open and parse |
| --- | --- | --- |
| Unchanged | True | Succeeded |
| File absent | False | `FileNotFoundException` |
| Enclosing directory has mode 000 | False | `UnauthorizedAccessException` |
| File has mode 000 | True | `UnauthorizedAccessException` |
| File contains only `{` | True | `JsonReaderException` |

An existence flag loses the distinction between a missing file and
inaccessible storage. Test the [observable command outcomes](../docs/06-acceptance/first-version.md#local-answer-and-checkout-verdict)
on each supported host independently of its exact exception types.
