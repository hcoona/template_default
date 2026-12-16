------------------------- MODULE CheckInputProtocol -------------------------
EXTENDS InputProtocol

Submissions == {"selected", "stageAll", "stash", "failedHook", "wrongTree", "wrongParent"}
Reviews == {"same", "append", "edit", "concern", "move", "partial", "unreviewed",
            "incomplete", "candidateRules", "wrongComparison", "staleReport",
            "newConcern", "unconfirmed", "unresolved", "brokenReference"}
Cases == Submissions \cup Reviews

Selection == [branch |-> "main", parent |-> "B", tree |-> "S"]
Prepared(s) ==
    [local |-> TRUE, key |-> Selection, checks |-> s # "failedHook",
     action |-> [known |-> TRUE, moves |-> {}, protected |-> {"note"},
         writes |-> IF s = "stash" THEN {"note"} ELSE {},
         selected |-> {"first"}, submitted |-> IF s = "stageAll" THEN {"both"} ELSE {"first"}],
     prepared |-> [parent |-> IF s = "wrongParent" THEN "P" ELSE "B",
                   tree |-> IF s = "wrongTree" THEN "T" ELSE "S"]]

Before == [note |-> <<"original">>]
Moving(s) == s \in {"move", "brokenReference"}
Subject(s) ==
    [base |-> "B", candidate |-> "C", round |-> "current",
     moves |-> IF Moving(s) THEN {<<"note", "new">>} ELSE {}]
After(s) ==
    CASE s \in {"same", "incomplete"} -> Before
      [] Moving(s) -> [new |-> Before.note]
      [] s \in {"edit", "unconfirmed"} -> [note |-> <<"corrected">>]
      [] OTHER -> [note |-> <<"original", "more">>]

Assessment(s) ==
    LET key == Subject(s)
        paths == {"note", "new"}
        older == [key EXCEPT !.round = "earlier"]
    IN [local |-> FALSE, key |-> key,
        comparison |-> [old |-> Before, new |-> After(s), supported |-> paths,
            key |-> IF s = "wrongComparison" THEN [key EXCEPT !.base = "other"] ELSE key,
            trusted |-> s # "candidateRules", complete |-> s # "incomplete",
            references |-> s # "brokenReference"],
        review |-> [trusted |-> s # "unreviewed", independent |-> TRUE,
            pair |-> IF s = "staleReport" THEN older ELSE key,
            paths |-> IF s = "partial" THEN {"new"} ELSE paths,
            concerns |-> IF s \in {"newConcern", "concern", "unresolved"}
                         THEN {"note"} ELSE {}],
        confirmation |-> [trusted |-> s \notin {"unconfirmed", "unresolved"},
            pair |-> IF s = "newConcern" THEN older ELSE key, paths |-> paths]]

Inputs(s) == IF s \in Submissions THEN Prepared(s) ELSE Assessment(s)
ChangesDuring(s) ==
    IF s \in Submissions
    THEN {[Selection EXCEPT !.tree = "new"], [Selection EXCEPT !.parent = "P"],
          [Selection EXCEPT !.branch = "feature"]}
    ELSE LET key == Subject(s)
         IN {[key EXCEPT !.candidate = "next"], [key EXCEPT !.base = "next"],
             [key EXCEPT !.round = "next"],
             [key EXCEPT !.moves = {<<"note", "other">>}]}

\* External observations of one attempt, independent of the phase logic.
Approved == {"selected", "same", "append", "edit", "concern", "move"}
Expected == request \in Approved /\ live = Inputs(request).key
ExactUse == published = <<>> \/ published = <<Expected>>
SafePreparation ==
    request \in {"stageAll", "stash"} => phase \notin {"check", "inspect", "ready"}
ScopedReview ==
    /\ (request \in {"incomplete", "same", "wrongComparison", "candidateRules"}
         => phase \notin {"review", "confirm"})
    /\ (phase = "confirm" =>
         request \in {"move", "brokenReference", "edit", "unconfirmed", "concern",
                      "newConcern", "unresolved"})

\* Observation and checking steps stutter. A change to the live subject
\* is visible, as is one final boolean response.
Decision == published = <<>> /\ published' = <<Expected>> /\ UNCHANGED <<request, live>>
Drift == published = <<>> /\ live' \in ChangesDuring(request) /\ UNCHANGED <<request, published>>
Refines == [][Decision \/ Drift]_<<request, live, published>>
Completion == <>(published # <<>>)

IgnoreIndex(a, b) ==
    IF "tree" \in DOMAIN a THEN a.branch = b.branch /\ a.parent = b.parent ELSE a = b
IgnoreRound(a, b) ==
    IF "round" \in DOMAIN a THEN [a EXCEPT !.round = b.round] = b ELSE a = b
TrustPrepared(k, p) == p.parent = k.parent
TrustCandidate(k, c) == c.complete /\ c.key = k
AllowStash(a) == a.submitted = a.selected
ReuseAnswer(k, e) ==
    IF e.trusted /\ [e.pair EXCEPT !.round = k.round] = k THEN e.paths ELSE {}
SkipRecheck(a, b) == TRUE
Stall == UNCHANGED vars
=============================================================================
