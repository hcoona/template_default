-------------------------- MODULE CheckInputMoves ---------------------------
EXTENDS OriginalInputs

VARIABLES moves, change, evidence

\* The two source documents have identical bytes and different citations.
Original == <<"same">>
Before == [a |-> Original, b |-> Original, note |-> <<"old">>]
Moved == [x |-> Original, y |-> Original, note |-> Before.note]
Direct == {<<"a", "x">>, <<"b", "y">>}
Crossed == {<<"a", "y">>, <<"b", "x">>}
Plans == SUBSET ({"a", "b"} \X {"x", "y"})
ChangesToTry == {"move", "rewrite", "keptSource", "outside", "alsoAppend", "occupied"}
Conditions == {"ok", "brokenLink", "otherReview", "otherDecision",
               "skipSource", "skipTarget", "temporaryEdit", "extraWrite"}

Old == IF change = "occupied" THEN [a |-> Original, b |-> Original,
                                    x |-> <<"occupied">>, note |-> Before.note] ELSE Before
New ==
    CASE change = "rewrite" -> [Moved EXCEPT !.y = <<"different">>]
      [] change = "keptSource" -> [a |-> Original, x |-> Original, y |-> Original,
                                    note |-> Before.note]
      [] change = "outside" -> [x |-> Original, note |-> Before.note]
      [] change = "alsoAppend" -> [Moved EXCEPT !.note = Append(@, "more")]
      [] OTHER -> Moved

Endpoints == {"a", "b", "x", "y"}
AllPaths == Endpoints \cup {"note"}
Action ==
    [known |-> TRUE, selected |-> {}, submitted |-> {}, protected |-> AllPaths,
     old |-> Old, new |-> New, moves |-> moves, pathOnly |-> evidence # "temporaryEdit",
     writes |-> IF evidence = "extraWrite" THEN AllPaths ELSE Endpoints]

\* A local action covers just its own effects. A PR may also contain a
\* separate human addition. The review must cover every changed path.
Pair == [base |-> "B", candidate |-> "C", moves |-> moves]
Other == [Pair EXCEPT !.moves = IF moves = Direct THEN Crossed ELSE Direct]
Comparison == [old |-> Old, new |-> New, complete |-> TRUE,
               supported |-> IF evidence \in {"temporaryEdit", "extraWrite"} THEN {} ELSE AllPaths,
               references |-> evidence # "brokenLink"]
Report ==
    [trusted |-> TRUE, independent |-> TRUE, concerns |-> {},
     pair |-> IF evidence = "otherReview" THEN Other ELSE Pair,
     paths |-> IF evidence = "skipSource" THEN AllPaths \ {"b"} ELSE AllPaths]
Confirmation ==
    [trusted |-> TRUE, pair |-> IF evidence = "otherDecision" THEN Other ELSE Pair,
     paths |-> IF evidence = "skipTarget" THEN Endpoints \ {"x"} ELSE Endpoints]

ExactMove ==
    CanAct(Action) <=> (moves \in {Direct, Crossed} /\ change = "move" /\
                        evidence \notin {"temporaryEdit", "extraWrite"})
\* If a stays put, a human may separately add the other new file.
\* Only the chosen target needs move confirmation. Both need review.
ExpectedReview ==
    CASE change \in {"move", "alsoAppend"} ->
            moves \in {Direct, Crossed} /\ evidence = "ok"
      [] change = "keptSource" ->
            \/ moves = {<<"b", "x">>} /\ evidence = "ok"
            \/ moves = {<<"b", "y">>} /\ evidence \in {"ok", "skipTarget"}
      [] OTHER -> FALSE
ReviewedMove == Satisfied(Pair, Comparison, Report, Confirmation) <=> ExpectedReview

Init == /\ moves = Direct /\ change = "move" /\ evidence = "ok"
Next ==
    \/ /\ moves' \in Plans /\ UNCHANGED <<change, evidence>>
    \/ /\ change' \in ChangesToTry /\ UNCHANGED <<moves, evidence>>
    \/ /\ evidence' \in Conditions /\ UNCHANGED <<moves, change>>

PermitFanIn(ms) == Cardinality(Sources(ms)) = Cardinality(ms)
PermitFanOut(ms) == Cardinality(Targets(ms)) = Cardinality(ms)
IgnoreBytes(old, new, m) == TRUE
IgnoreMapping(p, e) ==
    IF e.trusted /\ e.pair.base = p.base /\ e.pair.candidate = p.candidate
    THEN e.paths ELSE {}
=============================================================================
