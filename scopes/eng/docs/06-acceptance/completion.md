# Inspecting completion evidence

## ENG-015

Refines [ENG-015](../03-requirements/completion.md#eng-015) via [InspectAsync](../../src/AgentStatus.cs): join the current [plan](../../src/Planning.cs) and [reported decision](../../src/ReportCheck.cs) to caller-supplied expectations only for explicit report verification.
TLA+: [Describe](../../specs/CompletionEvidence.tla) → [ExactStatus](../../verification/CompletionOracle.cfg)

Compare [CLI observations](../../tests/test_completion.py) with the
finite [model](../../verification/README.md#completion-feedback).
Distinguish an idle checkout, edits after verification and a new
commit with the same tree. Stage an edit and restore the working bytes
without unstaging. Against HEAD, retain the path, current owner and
linked requirement even with no net diff. Count a staged addition
removed on disk without claiming to have verified its contents.
Replace a file by a directory and vice versa. Keep the deletion and
new path distinct and detect subsequent changes to the child.
With pending changes, require a successful local query showing unobserved
verification and review. Keep manual IDs visible. Reject a missing base or
unavailable plan. Require the [installed tool](../../tests/test_completion.py)
to distinguish idle work from staged changes even after restoring file bytes.

For [report verification](../04-contracts/completion.md#check-a-ci-report),
supply a real publication and independent request, digest and job exit.
A complete pass must still show review as unobserved. Report a failure
and a gap together. Try a late delivery after reselecting the attempt,
a different merge, an altered receipt and a missing, damaged, symbolic
or hard-linked file. Remove a failure or gap from every summary but
leave it in the sealed observations. Reject the contradiction even with
a fresh digest. Missing evidence for an explicit check can never fall
back to local success. Compare with the [host boundary](../../../../repo/docs/06-acceptance/engineering-platform.md#platform-011).
