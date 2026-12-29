----------------------- MODULE CompletionOracle --------------------------
EXTENDS CompletionEvidence, TLC
VARIABLES example, phase, live, read, answer
vars == <<example,phase,live,read,answer>>
Examples == {"pass","local","missing","retry","edit","newHead","wrongBase",
             "parents","tree","bytes","exit","receipt","failure","gap","both"}
Order == [known |-> TRUE, attempt |-> "first"]
First == [order |-> Order, clean |-> TRUE]
Init ==
    /\ example \in Examples /\ phase = "waiting"
    /\ live = First /\ read = <<>> /\ answer = <<>>

Observe ==
    LET fail == example \in {"failure","both"}
        gap == example \in {"gap","both"}
    IN /\ phase = "waiting" /\ phase' = "read"
       /\ read' = [subject |-> Order, passed |-> ~(fail \/ gap),
                   failure |-> fail, gap |-> gap]
       /\ UNCHANGED <<example,live,answer>>
Advance ==
    /\ phase = "read" /\ live = First /\ example \in {"edit","retry"}
    /\ live' = IF example = "edit" THEN [live EXCEPT !.clean = FALSE]
               ELSE [live EXCEPT !.order.attempt = "second"]
    /\ UNCHANGED <<example,phase,read,answer>>

Present ==
    LET p == [wanted |-> live.order, report |-> read, selected |-> example # "local",
              clean |-> live.clean, current |-> example \notin {"newHead","wrongBase"},
              merge |-> example \notin {"tree","parents"}, bytes |-> example \notin {"missing","bytes"},
              receipt |-> example # "receipt", exit |-> example # "exit"]
    IN /\ phase = "read" /\ answer' = Describe(p) /\ phase' = "done"
       /\ UNCHANGED <<example,live,read>>
Done == phase = "done"
Next == Observe \/ Advance \/ Present \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)
Eventually == <>Done

ExpectedJob ==
    CASE example = "local" -> "not-observed"
      [] example \in {"missing","bytes","exit","receipt"} -> "unavailable"
      [] live # First \/ example \in {"newHead","wrongBase","tree","parents"} -> "stale"
      [] OTHER -> "matched"
ExactStatus ==
    Done =>
        /\ answer.job = ExpectedJob
        /\ answer.ok = (example \in {"pass","local","edit","retry"} /\ live = First)
        /\ answer.failure = (example \in {"failure","both"})
        /\ answer.gap = (example \in {"gap","both"})
Bit(b) == IF b THEN 1 ELSE 0
Emit == IF Done THEN PrintT(<<example,Bit(live # First),answer.job,
                             Bit(answer.ok),Bit(answer.failure),Bit(answer.gap)>>)
        ELSE TRUE
Ignore(p) == TRUE
AcceptExit(p) == p.exit
RequireJob(selected,matched,passed) == matched /\ passed
===========================================================================
