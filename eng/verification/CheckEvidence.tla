-------------------------- MODULE CheckEvidence -----------------------------
EXTENDS ProjectOwnership

\* Vary evidence independently of registration. The file is present.
VARIABLES evidence, registered
Init ==
    /\ evidence = [usable |-> TRUE, declaration |-> TRUE, projectUse |-> FALSE,
                   configuration |-> FALSE, copyOnly |-> FALSE]
    /\ registered = TRUE
Next ==
    \/ /\ \E field \in DOMAIN evidence :
              evidence' = [evidence EXCEPT ![field] = ~@]
       /\ UNCHANGED registered
    \/ /\ registered' = ~registered
       /\ UNCHANGED evidence

File == "Orders/Rules/package.json"
Claim == [path |-> File, owner |-> "Orders", isEntry |-> FALSE]
Claims == IF registered THEN {Claim} ELSE {}
Kind == Classify(evidence)
Observe(claims) ==
    Discovery(TRUE, {File}, claims, [p \in {File} |-> Kind],
              [p \in PathsOf(claims) |-> "Orders"])
Scan(claims) == Observe(claims)
Report == Scan(Claims)

\* Independent conditions for a positive finding in either direction.
Native ==
    /\ evidence.usable /\ ~evidence.copyOnly
    /\ evidence.declaration \/ evidence.projectUse
Outside ==
    /\ ~evidence.projectUse
    /\ evidence.copyOnly
       \/ (evidence.usable /\ evidence.configuration /\ ~evidence.declaration)

FindingsMatchEvidence ==
    /\ (Kind = "project") <=> Native
    /\ (Kind = "outside") <=> Outside
    /\ (Kind = "unresolved") <=> (~Native /\ ~Outside)
    /\ (File \in Report.unregistered) <=> (Native /\ ~registered)
    /\ (File \in Report.conflicting) <=> (Outside /\ registered)
    /\ (File \in Report.unresolved) <=> (~Native /\ ~Outside)
    /\ AccountedFor(Report) <=> ((Native /\ registered) \/ (Outside /\ ~registered))

LookupNeedsEvidence ==
    Registration({File}, Claims, Report, File) = IF Native THEN Claims ELSE {}

\* Uncertainty at one path cannot prevent reporting a known absence.
SeparateAbsence ==
    LET absent == [Claim EXCEPT !.path = "Orders/Missing.csproj"]
    IN  /\ Report.missing = {}
        /\ Scan(Claims \cup {absent}).missing = {absent.path}

\* Deliberate mistakes in classification and direct lookup.
TrustConfiguration == IF evidence.configuration THEN "outside" ELSE Classify(evidence)
TrustCopiedName ==
    IF evidence.copyOnly /\ evidence.declaration THEN "project" ELSE Classify(evidence)
GuessFromCatalog ==
    IF registered /\ Classify(evidence) = "unresolved" THEN "project" ELSE Classify(evidence)
ReturnUnresolved(fs, cs, report, p) ==
    IF p \in fs \ (report.conflicting \cup report.misplaced) THEN ClaimsFor(cs, p) ELSE {}
SuppressMissing(cs) ==
    IF Kind = "unresolved" THEN [Observe(cs) EXCEPT !.missing = {}] ELSE Observe(cs)
=============================================================================
