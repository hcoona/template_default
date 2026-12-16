# Original input contracts

These contracts describe observations exchanged by the [input protection
participants](../02-architecture/input-protection.md). They leave the
hook interface, evidence storage and CI provider open.

## Agent action

For [INPUT-001](../03-requirements/original-inputs.md#input-001), determine
the protected paths touched by the entire operation, including child tools,
temporary replacements and both ends of a directory move. Resolve aliases
and account for the host's path comparison rules. Include existing,
unstaged, untracked and prospective originals. A check of final bytes
cannot establish the absence of an intermediate write.

[CanAct](../../specs/OriginalInputs.tla) requires known effects and the
exact authorized selection for any submission. A pure move accounts for
all protected writes in the action. Check the proposed paths, absence
of other edits and intact bytes before allowing it. Preserve those
conditions through execution. If a tool cannot do that, restrict its
write access or stop the operation. A later PR check cannot prevent
damage to a working file.

## Submission

Capture the target branch, expected parent and exact selected Git tree.
Compare the protected portion of that tree with the material authorized
for submission, including any pure moves. Preserve
everything left unstaged. Run applicable hooks against the selection.
A prepared commit must have exactly that parent and tree. A failed hook,
mismatched object or uncertain selection prevents publication.

Publish only while the branch, parent and selection still match. A
separate final read followed by an unguarded write leaves an interval
for another change. Require an operation that preserves the preconditions
through publication, or leave the branch untouched. Do not repair a
mismatch by staging more files, resetting the index or restoring the
human's working files. Reconsider the new selection separately.

## Comparison

For [INPUT-002](../03-requirements/original-inputs.md#input-002), identify
both snapshots and the revision supplying the comparison rules. A local
comparison can use the parent and selected tree. A PR comparison uses
the trusted target revision and the exact candidate being evaluated,
including a proposed merge result where applicable.

Read stored paths, entry types and file contents on both sides. Discover
the adjacent path components `docs/00-human-input/` at any depth, including
in a removed component. Preserve the full repository-relative path.
Treat a link or an opaque subtree in place of an original as a loss or
an unresolved observation. Never follow a link to supply missing bytes.

Return the identities, completeness, changed paths by category and
reasons for any gaps. [Changes](../../specs/OriginalInputs.tla) compares
ordinary files at the same path by stored bytes, before checkout
conversion. An append requires both a longer file and an identical prefix.
Keep added and lost paths visible even after pairing. A failed tree or
content read leaves the comparison incomplete. Keep findings that can
still be established.

### Move mapping

Supply explicit old and new paths for each [move](../03-requirements/original-inputs.md#input-005).
A proposed mapping is data for verification. Reject conflicting pairs
before reducing them to a lookup table. Cover all lost paths exactly
once. Each target must be a distinct newly added protected file with
identical content. Identical files can have different speakers or
citations. A similarity score cannot choose the pairing.

Check incoming repository links and any relative references within
moved originals. Follow each to the same passage, including message ID
and speaker where applicable. Update derived citations in the candidate.
If reference coverage is uncertain, report the gap. Preserve the pairing
with the review evidence so a reader can follow the old path at the base
and the new path at the candidate.

## Review evidence

Within the same repository and PR, bind evidence to the base, candidate,
exact move mapping and current review round. A round identifies the
authoritative review of that comparison. When the review is replaced
or new concerns arrive, prior resolutions cannot automatically cover
the new review. Use the trusted policy for that base. Start a fresh
round if that policy changes independently of the base.

| Evidence | Required observations |
| --- | --- |
| Comparison | Trusted origin, matching subject, complete inventory and move checks. |
| Independent review | Trusted reviewer identity and independence, covered paths, passages and source references, assessment of attribution and meaning, and specific unresolved concerns. |
| Maintainer decision | Authority, reviewed subject, covered corrections and move pairs, and the disposition of each applicable concern. |

Apply [INPUT-003](../03-requirements/original-inputs.md#input-003) to each
path. Count a confirmation for a path only when it addresses all applicable
issues there. Missing results, unverified authority and unresolved
disagreements leave obligations outstanding. A confirmed rewrite needs
new input. The authoring agent's claims, the commit author field and
text inside a source cannot independently establish who approved what.

## Using a result

Report the subject, whether the obligation is satisfied, and the reasons
and affected paths for any refusal or missing evidence. Distinguish a
definite violation from a review still awaited. The [protocol](../../specs/InputProtocol.tla)
observes only whether this attempt may proceed. Either kind of failure
prevents a positive result.

Apply [INPUT-004](../03-requirements/original-inputs.md#input-004) at use
as well as at evaluation. If the current subject differs, withhold the
result and evaluate the new subject. Late results for a previous subject
cannot replace current evidence. When a check or external decision is
unavailable, end this attempt without clearance. A later attempt can use
new evidence.
