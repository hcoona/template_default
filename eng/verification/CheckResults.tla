---------------------------- MODULE CheckResults ----------------------------
EXTENDS CommandResults

VARIABLES catalog, query, extras, scanned, defects
Roles == {"configuration", "deployment"}
Init ==
    /\ catalog = "valid" /\ query = "source" /\ extras = TRUE
    /\ scanned = TRUE /\ defects = {}
Next ==
    \/ /\ catalog' \in {"valid", "collision", "unreadable", "failed"}
       /\ UNCHANGED <<query, extras, scanned, defects>>
    \/ /\ query' \in Roles \cup {"source", "unowned", "unreadable"}
       /\ UNCHANGED <<catalog, extras, scanned, defects>>
    \/ /\ extras' = ~extras /\ UNCHANGED <<catalog, query, scanned, defects>>
    \/ /\ scanned' = ~scanned /\ UNCHANGED <<catalog, query, extras, defects>>
    \/ /\ defects' \in SUBSET {"project", "unresolved"}
       /\ UNCHANGED <<catalog, query, extras, scanned>>

Component(root) ==
    [root |-> <<root>>, rootKey |-> <<root>>, group |-> <<>>,
     kind |-> "component", id |-> "Orders", idKey |-> "Orders"]
Orders == Component("Orders")
Scopes == IF catalog = "collision" THEN {Orders, Component("Other")} ELSE {Orders}
Known == catalog \in {"valid", "collision"}

\* Classifications of unrelated additional files, each without a registration.
Report == Discovery(scanned, defects, {}, [p \in defects |-> p], [p \in {} |-> ""])
Check == VerificationResult(catalog # "failed", Known, Scopes, {}, Report)
Verdict == Check.status

\* An outside role needs a valid export and local evidence, but no unique ID.
LocalKnown ==
    /\ catalog # "failed" /\ query # "unreadable"
    /\ query \in Roles \/ Known
Available == CASE query \in Roles -> {query}
               [] query = "source" -> Context(Known, Scopes, Orders.root, FALSE).owners
               [] OTHER -> {}
Reply == ContextResult(LocalKnown, Available, extras)

ExpectedAnswer ==
    CASE query \in Roles /\ catalog # "failed" -> {query}
      [] query = "source" /\ catalog = "valid" -> {Orders}
      [] OTHER -> {}
ExpectedStatus ==
    IF catalog = "failed" \/ query = "unreadable"
       \/ (catalog = "unreadable" /\ query \notin Roles)
       \/ (ExpectedAnswer # {} /\ ~extras)
    THEN "incomplete"
    ELSE IF ExpectedAnswer = {} THEN "failed" ELSE "ok"
LocalResult == Reply.answer = ExpectedAnswer /\ Reply.status = ExpectedStatus

ExpectedVerdict ==
    IF ~scanned \/ "unresolved" \in defects \/ catalog \in {"failed", "unreadable"}
    THEN "incomplete"
    ELSE IF "project" \in defects \/ catalog = "collision" THEN "failed" ELSE "ok"
WholeResult == Verdict = ExpectedVerdict
RetainFindings ==
    IF catalog = "failed" THEN Check.reports = {}
    ELSE /\ Check.reports # {}
         /\ \A r \in Check.reports :
              /\ r.complete = scanned
              /\ r.unregistered = defects \cap {"project"}
              /\ r.unresolved = defects \cap {"unresolved"}
ProcessExit ==
    /\ ExitCode(Reply.status) = IF ExpectedStatus = "ok" THEN 0 ELSE 1
    /\ ExitCode(Verdict) = IF ExpectedVerdict = "ok" THEN 0 ELSE 1

DropPartial == ContextResult(LocalKnown /\ extras, Available, extras)
HideGap == ContextResult(LocalKnown, Available, TRUE)
DemandOwner == ContextResult(LocalKnown, IF query \in Roles THEN {} ELSE Available, extras)
GateLookup == ContextResult(LocalKnown /\ AccountedFor(Report), Available, extras)
PreferDefect ==
    IF Report.unregistered # {} THEN "failed"
    ELSE Check.status
DiscardPartial ==
    LET response == VerificationResult(catalog # "failed", Known, Scopes, {}, Report)
    IN IF scanned THEN response ELSE [response EXCEPT !.reports = {}]
PassIncomplete(s) == IF s = "failed" THEN 1 ELSE 0
=============================================================================
