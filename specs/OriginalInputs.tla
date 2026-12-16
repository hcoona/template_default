--------------------------- MODULE OriginalInputs ---------------------------
EXTENDS Naturals, Sequences

\* INPUT-001. Effects describe the whole action, including indirect writes.
\* A selection records the exact protected paths and contents authorized
\* for submission. Both selections are empty for a read or a proposal.
CanAct(action) ==
    /\ action.known
    /\ action.writes \cap action.protected = {}
    /\ action.submitted = action.selected

\* INPUT-002. Each snapshot maps protected paths to the original contents.
\* Compare the stored sequences before interpreting individual passages.
IsAppend(old, new) ==
    Len(new) > Len(old) /\ SubSeq(new, 1, Len(old)) = old

Changes(old, new) ==
    LET common == DOMAIN old \cap DOMAIN new
        changed == {p \in common : old[p] # new[p]}
        extended == {p \in changed : IsAppend(old[p], new[p])}
    IN [added |-> DOMAIN new \ DOMAIN old,
        appended |-> extended,
        edited |-> changed \ extended,
        lost |-> DOMAIN old \ DOMAIN new]

\* INPUT-003 and INPUT-004. Evidence comes from outside the candidate.
\* A confirmation covers a path only if it addresses the actual concerns.
Covered(pair, evidence) ==
    IF evidence.trusted /\ evidence.pair = pair THEN evidence.paths ELSE {}

Reviewed(pair, review) ==
    IF review.independent THEN Covered(pair, review) ELSE {}

NeedsConfirmation(delta, concerns) == delta.edited \cup concerns

Satisfied(pair, comparison, review, confirmation) ==
    LET d == Changes(comparison.old, comparison.new)
        affected == d.added \cup d.appended \cup d.edited
    IN  /\ comparison.complete
        /\ d.lost = {}
        /\ affected \subseteq comparison.supported
        /\ affected \subseteq Reviewed(pair, review)
        /\ NeedsConfirmation(d, review.concerns \cap affected)
               \subseteq Covered(pair, confirmation)
=============================================================================
