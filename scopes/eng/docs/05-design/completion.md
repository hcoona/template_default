# Inspecting work and a publication

[ENG-015](../03-requirements/completion.md#eng-015) has two operations.
Both start with the same Git observation. [CompletionEvidence](../../specs/CompletionEvidence.tla)
models their visible result under stable, readable inputs. I/O and decoding
are preparation. With eventual I/O and fair steps the query terminates.

1. Pin the base and observe HEAD, index and visible files. Reuse the full
   plan and trace. Combine net changes and pending paths by name. An empty
   commit can change the comparison without changing any path.
2. For local status, `selected` is false. A successful observation describes
   that work even when dirty. The command has no execution or review input.
3. For report verification, `selected` is true even if the file is missing.
   The caller supplies the intended request and independent delivery facts.
   `Delivered` checks the bytes, exit, admission, invocation, order, evidence
   and summary consistency. Preserve sealed collection findings even if
   every summary removed the same failure. Keep the original assessment.
4. `SameAttempt` compares the requested revision tuple and attempt with
   the publication. `SameWork` requires a clean matching source checkout,
   the exact merge parents and tree, commit set, full plan and trace.
   An intervening edit, new commit or different selected retry makes a
   formerly matching report stale. Reissue the command on any change to
   the selection. A failed or incomplete matched report retains its findings.
5. `Describe` commits the answer after rechecking the comparison. A missing
   plan or unstable checkout prevents a complete answer to either operation.
   A report cannot fill those gaps. Assume stable files, trusted storage and
   independently chosen inputs throughout a call.

[Session feedback](../../../../repo/docs/05-design/agent-feedback.md)
uses only the local Git observation. Callers retain responsibility for
the review and for checking whether external conditions have changed.
