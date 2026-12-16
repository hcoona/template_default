--------------------------- MODULE InputProtocol ----------------------------
EXTENDS OriginalInputs

\* One attempt to publish a prepared commit or rely on a PR check.
\* The facts describe completed observations, including unavailable results.
CONSTANT Requests, Facts(_), Replacements(_)
VARIABLES request, live, phase, published
vars == <<request, live, phase, published>>
Data == Facts(request)

Init ==
    /\ request \in Requests /\ live = Data.key
    /\ phase = IF Data.local THEN "admit" ELSE "compare"
    /\ published = <<>>

\* Staging checks use an isolated copy when the live tree could be written.
MatchesSelection(key, prepared) ==
    /\ prepared.parent = key.parent
    /\ prepared.tree = key.tree

LocalStep ==
    CASE phase = "admit" -> IF CanAct(Data.action) THEN "check" ELSE "reject"
      [] phase = "check" -> IF Data.checks THEN "inspect" ELSE "reject"
      [] phase = "inspect" -> IF MatchesSelection(Data.key, Data.prepared)
                              THEN "ready" ELSE "reject"

\* The candidate runs its own checks. The independent PR review sees
\* the full diff even when a check reports no changed inputs.
NeedsReview(key, reported, diff) ==
    reported # {} \/ key.moves # {} \/ diff.inputs # {} \/ diff.criteria

ReviewCovers(reported, diff, review) ==
    /\ reported = diff.inputs
    /\ reported \subseteq review.paths
    /\ (diff.criteria => review.criteriaChecked)

ReviewStep ==
    LET key == Data.key
        c == Data.comparison
        diff == Data.diff
        r == Data.review
        d == Changes(c.old, c.new)
        needed == Affected(d)
        judgment == ConfirmationPaths(d, key.moves, r.concerns)
        absent == [trusted |-> FALSE, pair |-> key, paths |-> {}]
    IN CASE phase = "compare" ->
                IF c.key # key \/ ~c.complete \/ diff.key # key \/ ~diff.complete
                THEN "reject"
                ELSE IF NeedsReview(key, needed, diff) THEN "review" ELSE "ready"
         [] phase = "review" ->
                IF ~r.independent \/ ~r.trusted \/ r.pair # key \/
                    ~ReviewCovers(needed, diff, r) THEN "reject"
                ELSE IF judgment # {} THEN "confirm"
                ELSE IF Satisfied(key, c, r, absent) THEN "ready" ELSE "reject"
         [] phase = "confirm" ->
                IF Satisfied(key, c, r, Data.confirmation) THEN "ready" ELSE "reject"

Open == published = <<>>
Decided == phase \in {"ready", "reject"}
Advance ==
    /\ Open /\ ~Decided
    /\ phase' = IF Data.local THEN LocalStep ELSE ReviewStep
    /\ UNCHANGED <<request, live, published>>

\* The environment may change the requested selection or review subject
\* once, including in the interval between the last check and use.
Replace ==
    /\ Open /\ live = Data.key
    /\ live' \in Replacements(request)
    /\ UNCHANGED <<request, phase, published>>

Current(expected, actual) == expected = actual
Use ==
    /\ Open /\ Decided
    /\ published' = <<phase = "ready" /\ Current(Data.key, live)>>
    /\ UNCHANGED <<request, phase, live>>

Done == ~Open /\ UNCHANGED vars
Next == Advance \/ Replace \/ Use \/ Done
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)
=============================================================================
