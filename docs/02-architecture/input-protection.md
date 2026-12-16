# Original input protection

An agent moves a component with its conversation export. A human has
also staged a new note and left a second paragraph unstaged. Three
questions have different evidence. Can the agent perform the move?
Which tree can it submit? Can the PR rely on the completed review?

The following design refines [INPUT-001 through INPUT-005](../03-requirements/original-inputs.md).
It follows the [review rules for changes to checks](../01-governance/repository-checks.md#reviewing-changes-to-checks).
See the [active Git checks](../01-governance/repository-checks.md#before-a-commit)
for current coverage.

## Responsibilities

| Participant | Responsibility | Limit |
| --- | --- | --- |
| Agent instructions and skills | Point to [authorship rules](../01-governance/document-governance.md#original-input). Help a reviewer follow each changed passage to its speaker. | Loading a skill confers no write or review authority. |
| Agent hook and execution environment | Check the [whole action](../04-contracts/original-inputs.md#agent-action) before a write. Restrict operations whose effects cannot be inspected. | An uncovered tool or a hook failure leaves a gap. The environment must enforce the allowed writes for a hard guarantee. |
| Git hooks | Check the selected tree locally, including errors in the proposed mapping. Keep human corrections available for PR review. | A passing commit gives no verdict on authorship or intent. |
| Shared comparison | Inventory both snapshots and report [all changes](../04-contracts/original-inputs.md#comparison) without a catalog lookup. | A prefix match or identical bytes cannot establish a speaker or a citation. |
| Independent AI reviewer | Use the full diff to check coverage, changed criteria, attribution, meaning and references. | The authoring agent cannot supply this review. |
| Maintainer | Confirm corrections and move mappings. Resolve each disputed passage. | Confirmation cannot authorize an in-place change of meaning. |
| PR checks and merge controls | Protect required review and validate [evidence](../04-contracts/original-inputs.md#review-evidence) for the current subject. | A successful input check answers only the input protection question. |

## Submission

An agent can prepare the pure move and edit citations in derived
documents. Leave the selected note and the unselected paragraph intact.
If a check might [replace the working file](../../verification/README.md#temporary-writes),
run it against an isolated copy of the selection. The copy provides
working space for verification. Access controls still need to prevent
the checking process from writing back to the human's files.

In [the submission protocol](../../specs/InputProtocol.tla), `admit`
checks the action, `check` observes the hooks and `inspect` verifies the
prepared commit's parent and tree. A failed step prevents publication.
Even after these checks succeed, publishing needs the [live selection](../04-contracts/original-inputs.md#submission)
to match in the same operation. An isolated commit alone is insufficient.

## PR review

Run the candidate's comparison against the base and candidate trees.
The reviewer obtains the complete diff directly from the PR. The
comparison program cannot decide whether review runs or which files
the reviewer sees. Both observations must cover the same change. The
protocol checks whether the available evidence permits clearance.
It does not schedule the reviewer.

In the opening example the reviewer should see the human note, both
paths of the export and the updated citations. If the PR also narrows
the check to top-level paths, the reviewer can see the missing export
and the filter that omitted it. Resolve both before relying on the result.
A PR that changes only the filter still needs review of its effect.

The maintainer confirms the move and addresses any concerns. The
uncontested note needs no extra approval. Recheck the [current subject](../04-contracts/original-inputs.md#using-a-result)
at the point of use.

The [interaction checks](../../verification/README.md#input-protocol)
exercise these two sequences separately. The final decision in each
sequence corresponds to one observable outcome. Internal observations
make no change to the branch or to the PR's clearance.
