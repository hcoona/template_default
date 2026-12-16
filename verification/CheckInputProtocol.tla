------------------------- MODULE CheckInputProtocol -------------------------
EXTENDS InputProtocol

Submissions == {"selected", "stageAll", "stash", "failedHook", "wrongTree", "wrongParent"}
Reviews == {"same", "append", "edit", "concern", "move", "partial", "unreviewed",
            "incomplete", "candidateRules", "wrongComparison", "staleReport",
            "newConcern", "unconfirmed", "unresolved", "brokenReference",
            "rulesOnly", "skipRules", "hiddenInput", "partialDiff", "wrongDiff",
            "cancelReview", "missedRuleChange", "missedInput"}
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
NoInputs == {"same", "incomplete", "rulesOnly", "skipRules", "partialDiff", "wrongDiff",
             "cancelReview"}
ChangedCriteria == {"candidateRules", "rulesOnly", "skipRules", "hiddenInput",
                    "cancelReview", "missedRuleChange"}
\* The report can omit an input with or without a change to the rules.
Reported(s) ==
    CASE s \in NoInputs \/ s \in {"hiddenInput", "missedInput"} -> Before
      [] Moving(s) -> [new |-> Before.note]
      [] s \in {"edit", "unconfirmed"} -> [note |-> <<"corrected">>]
      [] OTHER -> [note |-> <<"original", "more">>]

Assessment(s) ==
    LET key == Subject(s)
        paths == {"note", "new"}
        older == [key EXCEPT !.round = "earlier"]
    IN [local |-> FALSE, key |-> key,
        diff |-> [key |-> IF s = "wrongDiff" THEN older ELSE key,
            complete |-> s # "partialDiff", criteria |-> s \in ChangedCriteria,
            inputs |-> CASE s \in NoInputs -> {}
                         [] Moving(s) -> paths
                         [] OTHER -> {"note"}],
        comparison |-> [old |-> Before, new |-> Reported(s), supported |-> paths,
            key |-> IF s = "wrongComparison" THEN [key EXCEPT !.base = "other"] ELSE key,
            complete |-> s # "incomplete",
            references |-> s # "brokenReference"],
        review |-> [trusted |-> s \notin {"unreviewed", "cancelReview"}, independent |-> TRUE,
            criteriaChecked |-> s \notin {"skipRules", "missedRuleChange"},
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
Approved == {"selected", "same", "append", "edit", "concern", "move",
             "candidateRules", "rulesOnly"}
Expected == request \in Approved /\ live = Inputs(request).key
ExactUse == published = <<>> \/ published = <<Expected>>
SafePreparation ==
    request \in {"stageAll", "stash"} => phase \notin {"check", "inspect", "ready"}
ScopedReview ==
    /\ (request \in {"incomplete", "same", "wrongComparison", "wrongDiff", "partialDiff"}
         => phase \notin {"review", "confirm"})
    /\ (request \in {"hiddenInput", "missedInput", "cancelReview", "skipRules", "missedRuleChange"}
         => phase # "ready")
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
TrustCandidate(k, reported, diff) == reported # {} \/ k.moves # {}
IgnoreOmission(reported, diff, r) == reported \subseteq r.paths /\ (diff.criteria => r.criteriaChecked)
SkipCriteria(reported, diff, r) == reported = diff.inputs /\ reported \subseteq r.paths
AllowStash(a) == a.submitted = a.selected
ReuseAnswer(k, e) ==
    IF e.trusted /\ [e.pair EXCEPT !.round = k.round] = k THEN e.paths ELSE {}
SkipRecheck(a, b) == TRUE
Stall == UNCHANGED vars
=============================================================================
