# Project group acceptance scenarios

**Draft for review.** These examples describe outcomes to check against
a proposed grouping scheme. They specify no directory or manifest format.

Use a hypothetical `Checkout` group with two private applications,
`Orders` and `Billing`, a public library `Checkout.Client`, and a private
APM package `checkout-review`. A second group, `Pricing`, owns `TaxRates`.

## GROUP-001

Check [direct membership](../03-requirements/project-groups.md#group-001).
Start each variation from the original example.

| Variation | Expected observation |
| --- | --- |
| Look up `Checkout` and each of its four members | All four members are discoverable. Each points back to `Checkout`. |
| Add an independent library | Its identity is valid without a group. |
| Have `Orders` use `TaxRates` and exercise it in a test | `TaxRates` still belongs only to `Pricing`. |
| Declare `Orders` a direct member of both groups | The conflict is visible, regardless of which declaration a reviewer encounters first. |
| Transfer `Checkout.Client` to another group | Its Project ID stays the same. No publishing decision follows from the transfer. |

## GROUP-002

For the [group guarantee](../03-requirements/project-groups.md#group-002),
suppose `Checkout` promises that an order appears as paid only after
`Billing` has recorded a matching charge.

Starting from either application, find the same requirement, the
acceptance case for a delayed charge and the property in the combined
model. A trace that exposes a paid order before the charge violates the
property. A trace that records the charge first satisfies this ordering.
Neither the client library nor the APM package needs a role in this model.

## GROUP-003

Compare the [ownership and coverage](../03-requirements/project-groups.md#group-003)
of these test projects.

| Test project | Guarantee under test | Owner | Projects exercised |
| --- | --- | --- | --- |
| `Orders.UnitTests` | Order input validation | `Orders` | `Orders` |
| `Orders.IntegrationTests` | The Orders API reports a declined charge correctly | `Orders` | `Orders`, `Billing` |
| `Checkout.EndToEndTests` | The [paid order guarantee](#group-002) | `Checkout` | `Orders`, `Billing` |

Looking up tests owned by `Orders` yields the first two projects.
Looking up tests exercising `Billing` yields the last two. The two
queries must remain distinguishable even when one project has no tests
of its own.

## GROUP-004

Check [nested ownership](../03-requirements/project-groups.md#group-004).
Extend the example with an independently supported public library
`Rules` inside `Orders`. Give it a requirement, a model, verification
inputs and a test. Assume no intentional inclusion of test files or
child source in the parent product. Start each case from this example.

| Variation | Expected observation |
| --- | --- |
| List the artifacts owned by each scope | `Rules` owns all four additions. The three original suites keep their owners from [GROUP-003](#group-003). Both projects belong directly to `Checkout`. |
| Move the entire `Orders` subtree out of the group | Neither project belongs to a group. Their own artifacts follow them. The paid-order requirement and its suite stay with `Checkout`. Recheck references to participants. |
| Change only `Rules` to private | The library keeps its identity, group and test owner. Its tests still use test rules. |
| Remove the native declaration of `Rules` and keep its tests | Report an unresolved project. Neither `Orders` nor `Checkout` acquires its tests. |
| Add a project named `Checkout` to the group of the same name | A lookup distinguishes tests owned by the project from those owned by the group. |
| Add a file to a test and another to the child implementation | Inspect the parent's compile inputs or package contents. Neither file enters the product through implicit discovery. |

## GROUP-005

Check [discovery and policy selection](../03-requirements/project-groups.md#group-005).
Start each variation with a group that runs a Node.js workspace. Its
client exposes a public library and an internal command. The group also
contains an application with an internal build helper.

| Variation | Expected observation |
| --- | --- |
| Give the workspace a package name and the helper its own build project | Only the client and application are independent projects. Their owning native declarations are identifiable. |
| Place a scoped Node.js package in a directory named `Client` | The native ID retains the scope. It contributes no extra group. |
| Make the library internal | Public library checks stop selecting it. The command keeps its policy. Source and test paths stay fixed. |
| Omit the audience of a supported entry point | A check requiring that information reports a gap. No private classification or publishing authority follows. |
| Remove the application's native entry but leave the helper | Report the missing entry. The helper cannot supply a replacement identity. |
| Give two projects the Python names `order.parser` and `Order_Parser` | Reject the collision after normalization even across different groups. |
| Remove a project's declaration while retaining its files | A comparison against the earlier inventory surfaces the removed Project ID. A fresh checkout alone cannot establish prior intent. |
