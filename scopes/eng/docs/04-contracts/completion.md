# Agent status and report verification

For [ENG-015](../03-requirements/completion.md#eng-015), use a
[matching tool](execution.md) in a trusted stable Linux checkout.
To see the work since the agreed base, including commits, index changes
and visible working files, run

```sh
mise run --quiet --raw eng -- agent status --base REV
```

Keep the original comparison commit even after committing. A developer,
agent or scheduler can use the same query. It does not trigger tests,
retrieve reports or collect approvals.

## Reading the answer

Read the [command result](command-results.md#process-boundary) and its
`completion` object. For local status, `ok` and exit 0 mean the local
answer is available. Both `job.state` and `review.state` are
`not-observed`. Never use this exit as a verification or merge gate.
Missing scope or an unstable checkout leaves the query incomplete.

- `state` is `idle` for a clean comparison at the base and `changed`
  otherwise. A new empty commit changes HEAD even with zero changed paths.
- Check `base`, `head`, `dirty` and `changedPaths`. An index deletion
  with an untracked replacement at the same path counts once.
- Inspect `steps`, `affected`, `unknowns` and `manual` alongside the
  [full plan](planning.md#reading-the-answer). Potential impact cannot
  narrow the matrix or establish coverage.

## Check a CI report

To verify a particular [publication](../../../../repo/docs/05-design/assessment.md#using-the-result),
run this separate command from the clean **source HEAD**. Supply the
[request](../../../../repo/docs/04-contracts/ci.md#request) selected for
that run, the independently observed job exit (0 or 1) and the lowercase
SHA-256 of the original bytes, including the final newline.

```sh
mise run --quiet --raw eng -- verify report "$REPORT" \
  --base "$BASE" --head "$HEAD" --candidate "$MERGE" --attempt "$ATTEMPT" \
  --exit "$JOB_EXIT" --sha256 "$SHA256"
```

Use full commit IDs. Have the tested merge object and full history in
local Git. The merge needs the ordered parents BASE and HEAD and the
same tree as HEAD. Review a different merge tree separately. Supply
a stable regular file with a single link, up to 32 MiB. Place the
download outside the checkout to avoid changing the comparison.
Use trusted run metadata and storage. Choosing expectations from the
report itself or picking the last green run defeats the comparison.

Only a matching, complete automated pass yields `ok` and exit 0.
Inspect `completion.job` for the observation.

| State | Meaning |
| --- | --- |
| `matched` | The original decision applies. Check `passed`, failures, gaps, process and selection counts. Failures give `failed`. Gaps give `incomplete` and preserve any failures. |
| `stale` | The request, source, merge, plan or trace differs. Recheck the intended attempt and checkout. |
| `unavailable` | The report is missing, unreadable or inconsistent with the delivery. Inspect the original publication and exit. |

The last two states give `incomplete`, exit 1 and no pass. An unavailable
comparison may omit `completion` altogether. Recheck after changes to the
checkout, selected attempt or external inputs. Neither command reassesses
cases or observes review. The caller must separately account for
[independent review](../../../../repo/docs/01-governance/repository-checks.md#reviewing-changes-to-checks),
manual acceptance and any [input confirmation](../../../../repo/docs/03-requirements/original-inputs.md#input-003).
