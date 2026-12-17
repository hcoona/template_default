# Repository verification

## Run from the repository root

```sh
mise install --locked python uv java github:tlaplus/tlaplus
mise exec -- uv run --locked pytest -m tlc
```

The [TLC tests](test_ownership.py) cover the finite models below.
They require TLC to exhaust each ordinary configuration's state space
and each deliberately faulty configuration to violate the expected
invariant, action property or temporal property. The [command protocol](../eng/verification/README.md#command-protocol)
checks both the result and eventual completion.

The pytest runner gives each JVM its own temporary directory. In
[TLA+ Tools 1.7.4](https://github.com/tlaplus/tlaplus/blob/v1.7.4/tlatools/org.lamport.tlatools/src/util/SimpleFilenameToStream.java#L223-L224),
standard modules such as `Sequences.tla` can be [deleted by another process](https://github.com/tlaplus/tlaplus/issues/378)
even with a separate state directory. For parallel manual runs, set
`-Djava.io.tmpdir` to a different existing directory for each JVM.

## CI evidence

Run `mise exec -- uv run --locked pytest -m tlc -k CheckCIEvidence`.
[CIEvidence](../specs/CIEvidence.tla) evaluates a set of observations
against one request. Repeated delivery and arrival order have no effect
on a set. A retry changes which attempt the request identifies for one
check. It can leave a gap while an older pass is still visible.

| Requirement | Property | Deliberate errors |
| --- | --- | --- |
| [CI-001](../docs/03-requirements/ci.md#ci-001) | `FullScope` expects the four suite or file checks and a separate check for each incoming message. `CurrentEvidence` distinguishes partial results. | [OmitMessages](OmitMessages.cfg) runs only the fixed checks. [TrustSubset](TrustSubset.cfg) accepts a partial suite as complete. |
| [CI-002](../docs/03-requirements/ci.md#ci-002) | `CurrentEvidence` compares the outcomes for one check with the expected observations in that case. | [UseHead](UseHead.cfg) accepts a different revision. [IgnoreCheck](IgnoreCheck.cfg) substitutes another check. [IgnoreInputs](IgnoreInputs.cfg) and [ReuseAttempt](ReuseAttempt.cfg) count stale reports. [UseUnknown](UseUnknown.cfg) matches two unknown inputs. [TrustSummary](TrustSummary.cfg) accepts a result with no reference. |
| [CI-003](../docs/03-requirements/ci.md#ci-003) | `Verdict` checks success, scope completeness and the exact sets of failures and gaps. | [AcceptPartial](AcceptPartial.cfg) trusts incomplete history. [SkipIsPass](SkipIsPass.cfg) clears a skipped check. [HideConflict](HideConflict.cfg) hides a gap when an attempt reports both pass and failure. |

[CheckCIEvidence](CheckCIEvidence.tla) varies the check under observation
across four histories. A complete pair of commits gives six checks, a
partial history gives five, and an empty range and unavailable history
each give four. Nineteen report cases and three outcomes for a second
check give `(6 + 5 + 4 + 4) × 19 × 3 = 1,083` snapshots.

The model takes history and suite completeness, input identity and the
current attempt as given. The [protocol](#ci-protocol) checks how to
derive suite completeness from individual observations.

## CI protocol

Run `mise exec -- uv run --locked pytest -m tlc -k CheckCIProtocol`.
[CIProtocol](../specs/CIProtocol.tla) collects the observations available
by the end of an attempt. [CheckCIProtocol](CheckCIProtocol.tla) varies a
model suite with two cases and a separate process exit. The other checks
each have one record covering their work and exit. The expected failures
and gaps are specified by scenario, independently of collection and
the [coverage comparison](../docs/04-contracts/ci.md#coverage).

| Property | Observation | Deliberate errors |
| --- | --- | --- |
| `WaitForReports` | Assessment waits for all observations that arrive before closure. | [CIIgnorePending](CIIgnorePending.cfg) can assess before receiving them. |
| `ExactResult` | The verdict agrees with [`Assess`](../specs/CIEvidence.tla) on the expected facts for the current request. | [CICountResults](CICountResults.cfg) lets a duplicate replace a missing case. [CIIgnoreExit](CIIgnoreExit.cfg) accepts missing completion. [CIAllowEmpty](CIAllowEmpty.cfg) accepts an exit alone. [CISameNumber](CISameNumber.cfg) combines the first attempts of two runs. |
| `Refines` | A caller observes a change of request and one assessment at [use](../docs/02-architecture/ci.md#from-observations-to-a-verdict). Collection and preparation are internal. | [CIUseStale](CIUseStale.cfg) uses a prepared verdict after the request changes. |
| `Completion` | Under weak fairness the caller eventually gets a verdict, including on incomplete evidence. | [CIStall](CIStall.cfg) stops after preparation. |

The [ordinary configuration](CheckCIProtocol.cfg) covers 4,502 states
across 18 scenarios. Reports can arrive in any order. The request can
change once before use, including between preparation and use. The
model assumes finite delivery, a known end to collection and a current
request at use. It cannot establish those conditions for a host,
identify missing Git history or prove a test ran. Exercise the
[acceptance cases](../docs/06-acceptance/ci.md) when integrating CI.

## Original input protection

Run `mise exec -- uv run --locked pytest -m tlc -k "CheckOriginalInputs or CheckInputMoves"`
for the [input model](../specs/OriginalInputs.tla) and its counterexamples.

| Requirement | Property | Faulty alternatives |
| --- | --- | --- |
| [INPUT-001](../docs/03-requirements/original-inputs.md#input-001) | `AgentBoundary` permits reading, proposing elsewhere and submitting the human selection. | [AllowWrites](AllowWrites.cfg) permits edits. [CheckFinalOnly](CheckFinalOnly.cfg) misses a temporary replacement. [StageAll](StageAll.cfg) includes the unstaged addition. |
| [INPUT-002](../docs/03-requirements/original-inputs.md#input-002) | `ExactChanges` compares the four sets of paths against the example. | [TrustLength](TrustLength.cfg) mistakes an inserted heading followed by an append for a pure append. |
| [INPUT-003](../docs/03-requirements/original-inputs.md#input-003) | `ReviewOutcome` checks independent review and the specific need for maintainer confirmation in both directions. | [SelfReview](SelfReview.cfg) accepts the author's own review. [SkipEdits](SkipEdits.cfg) and [IgnoreConcerns](IgnoreConcerns.cfg) each omit one reason to require confirmation. |
| [INPUT-004](../docs/03-requirements/original-inputs.md#input-004) | `ReviewOutcome` also checks coverage and the revision pair as evidence changes. | [OnlyBase](OnlyBase.cfg) and [OnlyCandidate](OnlyCandidate.cfg) reuse stale evidence. [TrustClaim](TrustClaim.cfg) accepts evidence supplied by the candidate. |
| [INPUT-005](../docs/03-requirements/original-inputs.md#input-005) | `ExactMove` checks what an agent can move. `ReviewedMove` checks whether the PR meets the review requirements. | [PermitFanIn](PermitFanIn.cfg) and [PermitFanOut](PermitFanOut.cfg) allow ambiguous pairs. [IgnoreBytes](IgnoreBytes.cfg) accepts a rewrite. [IgnoreMapping](IgnoreMapping.cfg) reuses confirmation for a different pairing. |

The [finite examples](CheckOriginalInputs.tla) cover eight actions, then
nine changes under nine evidence conditions. The same protected content
can occur at two bases and two candidates. Review and confirmation can
each be absent or refer to any of the four pairs. The [ordinary check](CheckOriginalInputs.cfg)
covers `8 + 9 × 9 × 4 × 5 × 5 = 8,108` states.

The [move cases](CheckInputMoves.tla) try all 16 relations between two
sources with identical content and two possible targets. Six changes,
three local effects and six review conditions give [1,728 states](CheckInputMoves.cfg).
Varying only the local effect leaves the review outcome unchanged. A
temporary edit violates the local rule even when the submitted content
is identical. Review covers the submitted paths, content and references.

The model assumes resolved effects and snapshot contents. It cannot
establish which effects a hook observes. It takes the source and
meaning assessment (`supported`), reviewer independence and evidence
authority as inputs. With no input changes or move claims, `Satisfied`
has no input-specific review obligations. The [PR model](#input-protocol)
still requires ordinary review.

Check `AgentBoundary` against [hook behavior](#agent-hooks) and
[submission effects](#temporary-writes). For `ExactChanges`, `ReviewOutcome`
and `ReviewedMove`, follow the [Git comparison](../docs/04-contracts/original-inputs.md#comparison)
and examine the [review evidence](../docs/04-contracts/original-inputs.md#review-evidence).
Use the [acceptance cases](../docs/06-acceptance/original-inputs.md)
to exercise the decisions and the [documentation review examples](../review-docs/tests/README.md)
to check whether a reviewer catches an edit described as an append or
a citation that changed speakers during a move.

### Agent hooks

Run `mise exec -- uv run --locked pytest verification/test_protect_inputs.py verification/test_apm.py`.
The [event tests](test_protect_inputs.py) exercise [`check`](../scripts/protect_inputs.py)
with synthetic paths and tool arguments. They check host-specific
decisions, path aliases, mixed patches, directory removals and moves.
For `ExactMove`, `test_preserve_selection_and_reject_overwrite` checks
that `unsafe_rename` rejects an occupied destination and the staged
and unstaged contents survive. A permitted operation still needs a
[comparison of the stored files](../docs/04-contracts/original-inputs.md#move-mapping).

The [installation test](test_apm.py) checks the deployed
tool filters and commands from the [hook declaration](../protect-inputs/src/protect-inputs/.apm/hooks/originals.json)
after a frozen install.

For a client check, use [agent setup](../docs/02-architecture/apm-packages.md#agent-setup)
in a disposable checkout. Use a local model fixture to request edits
to a synthetic original, shell redirection into the collection and
creation of an ordinary file. Inspect the tool results and the files.
The protected writes should receive explicit hook denials while the
ordinary file can be created. A client skipping all writes would fail
this control.

On WSL, Copilot CLI 1.0.128 blocked `edit`, `create` and redirection.
Codex CLI 0.177.4 blocked `apply_patch` and redirection from a nested
working directory. Both created the ordinary file. These probes ran
with the fixture hooks enabled. They do not establish trust on another
checkout. Antigravity coverage here stops at deployment and simulated
events.

### Temporary writes

To reproduce the [read-only boundary](../docs/06-acceptance/original-inputs.md#input-001)
in a disposable clone, use a tracked Markdown fixture outside the original
inputs. Stage one addition, then leave a second unstaged. Observe the
working file from another process during `mise exec -- hk run pre-commit`.
Repeat with the fixture entirely unstaged and only a different file staged.

With [Git stashing](../hk.pkl) and hk 2.16.0 on WSL, both runs exposed
the index version in the working file during checks. Both restored the
working contents and preserved the index. This behavior can affect a
file outside the commit. Checking only the final diff misses the write.

For a control, record the staged tree with `git write-tree`. Create a
detached worktree at the same base and populate its index and files
from that tree. Run the same checks and attempt a commit there with both
hooks installed. Both cases committed the selected tree. A third case
with trailing whitespace fixed only in the original working file failed
on the staged line and produced no commit.

The original index tree and the fixture's content, inode and modification
time stayed the same in all three controls.

### Submission races

In a disposable clone, prepare a detached commit as above. Stage different
content for the fixture in the original worktree without moving its
branch. Compare the selected tree IDs and try a branch update conditioned
only on the original parent. With Git 2.53.0 on WSL, that update accepted
the earlier commit while the index held the new selection. Retrying with
the obsolete parent failed. A parent check detected branch movement and
missed the index change. The [submission model](../docs/04-contracts/original-inputs.md#submission)
assumes that both remain current at publication. The probe demonstrates
why a parent check alone cannot establish this.

## Input protocol

Run `mise exec -- uv run --locked pytest -m tlc -k CheckInputProtocol`.
The [protocol](../specs/InputProtocol.tla) applies the [input rules](../specs/OriginalInputs.tla)
to local publication and PR review. The [examples](CheckInputProtocol.tla)
list the successful cases independently of the phase transitions.

| Property | What it checks | Deliberate fault |
| --- | --- | --- |
| `SafePreparation` | Refuse a temporary write or a larger selection before running local checks. | [AllowStash](AllowStash.cfg) allows a protected file to be replaced. |
| `ScopedReview` | Each PR needs independent review of its full diff. Only cases needing maintainer judgment request it. | [TrustCandidate](TrustCandidate.cfg) accepts self-review on a PR with no input changes. [IgnoreOmission](IgnoreOmission.cfg) counts an unreviewed path. [SkipCriteria](SkipCriteria.cfg) overlooks edits to the checks. |
| `ExactUse` | Publish a positive result exactly when the evidence and live subject permit it. | [TrustPrepared](TrustPrepared.cfg) skips the tree comparison. [IgnoreIndex](IgnoreIndex.cfg) misses staging changes. [IgnoreRound](IgnoreRound.cfg) and [ReuseAnswer](ReuseAnswer.cfg) reuse an older review or confirmation. |
| `Refines` | A caller sees subject changes and one decision. Internal checks leave those observations unchanged. | [SkipRecheck](SkipRecheck.cfg) allows a positive decision after the subject changes. |
| `Completion` | Each attempt eventually returns a decision under weak fairness. | [StallInput](StallInput.cfg) stops making progress. |

The [ordinary configuration](CheckInputProtocol.cfg) explores 580 states.
Six local cases vary the branch, parent or index. Twenty-three PR cases vary
the base, candidate, move mapping or review round. Allow one change per
attempt at any point before use. The model assumes external operations
eventually return evidence or report its absence. It assumes atomic use
of the current subject and represents missing evidence and violations
as negative answers. Exercise the [real operation](../docs/06-acceptance/original-inputs.md#submission-races)
and [review authority](../docs/06-acceptance/original-inputs.md#input-004)
separately.

The PR examples use a single diff. In `same` an unrelated change has
ordinary independent review. In `noReview` the same change lacks it.
In `hiddenInput` the reviewer misses the changed conversation while
reviewing changes to the criteria. TLC checks the consequences of
those observations. It cannot establish that a reviewer will notice
every weaker rule or that a host enforces review.

## Groups

The [group model](../specs/GroupOwnership.tla) separates direct membership,
the owner of a requirement and the components exercised by a test. It
assumes that each test project in the example has one governing scope.

| Requirement | Property | Error exposed by the negative case |
| --- | --- | --- |
| [GROUP-001](../docs/03-requirements/groups.md#group-001) | `DirectMembership` checks both lookup directions and flags competing claims. | [AllowTwoGroups](AllowTwoGroups.cfg) silently accepts two direct groups. |
| [GROUP-002](../docs/03-requirements/groups.md#group-002) | `SharedRequirement` links participants to a shared requirement and distinguishes the checks for each guarantee. | [MatchParticipants](MatchParticipants.cfg) assigns the same checks to distinct requirements with identical participants. |
| [GROUP-003](../docs/03-requirements/groups.md#group-003) | `OwnershipAndCoverage` compares tests owned by a scope with tests exercising a component. | [OwnershipAsCoverage](OwnershipAsCoverage.cfg) misses checks of Billing owned by Orders and Checkout. |
| [GROUP-004](../docs/03-requirements/groups.md#group-004) | `NestedScopes` checks local ownership and group membership across nested component boundaries. | [FallBackToParent](FallBackToParent.cfg) attributes an unresolved child's tests to its parent. |

[CheckGroupOwnership](CheckGroupOwnership.tla) varies the ten possible direct
membership claims for five components and two groups, plus the presence of
each of the [three example test projects](../docs/06-acceptance/groups.md#group-003).
The [ordinary configuration](CheckGroupOwnership.cfg) covers
`2^10 × 2^3 = 8,192` states, including invalid membership claims.

For each unambiguous placement of `Orders`, `NestedScopes` checks a
hypothetical child named `Rules` and, when grouped, a child with the
group's name. It tries each with and without a resolved child declaration.
These are assertions on the same states. They assume the boundaries have
already been identified. The [catalog checks](../eng/verification/README.md#catalog-boundaries)
vary the membership claim independently of the parent chain. See the [native tool probes](component-layout.md)
for separate observations about build and package inputs.

The model checks the links to the paid-order requirement. Payment
processing, nested groups, arbitrary nesting depth, path discovery and
mixed ownership within one test project are outside its scope.

## Catalog review

[GROUP-005](../docs/03-requirements/groups.md#group-005) has
three separate checks.

| Question | Check | Counterexample or limit |
| --- | --- | --- |
| Which projects belong to each owner? | [Native probes](../eng/verification/native-discovery.md), [candidate evidence](../eng/verification/README.md#candidate-evidence) and [declaration discovery](../eng/verification/README.md#declaration-discovery) | The models assume observations about the file and its local boundary. The [catalog hook](catalog/README.md#probe-for-missed-registrations) cannot establish those facts. |
| Which audience applies to a use? | `PerUseAudience` compares each requested audience with its own declaration. | [DefaultPrivate](DefaultPrivate.cfg) silently fills an undeclared audience. |
| Which Component IDs changed between revisions? | `RevisionComparison` compares ID sets or reports an inconclusive comparison. | [CompareByPath](CompareByPath.cfg) mistakes a move for a removal. [AssumeEmpty](AssumeEmpty.cfg) treats a failed read as a valid inventory. |

[CheckCatalogReview](CheckCatalogReview.tla) exercises the
[review model](../specs/CatalogReview.tla) on pairs of six snapshots.
The client can be nested, moved or renamed. The parent can remain alone.
The inventory can also be empty or invalid. The base client exposes a
public library and a private command. The candidate varies each audience
independently across public, private and missing, and toggles publication.
A change to these fields alone must leave the ID sets unchanged.
The [configuration](CheckCatalogReview.cfg) covers `6 × 6 × 3 × 3 × 2 = 648` combinations.

These are abstract inputs. The model assumes an inventory verdict and
resolved IDs. It checks neither a Git diff nor generated tool settings.
Run the Pkl example separately for declaration shape.

## Owner locations

The [path queries](../eng/verification/README.md#path-queries) check
nested boundaries and inherited guidance against observed paths.
The [filesystem probes](../eng/verification/README.md#filesystem-observations)
exercise directory links in WSL and on Windows.

The [ownership checks](../eng/verification/README.md#ownership-and-verification)
use the discovery verdict, registered roots, Component IDs and owner-local
test paths. They check which lookups remain valid when discovery fails
or a primary project is missing, ambiguous or unreadable.
