-------------------------- MODULE CheckDiscovery ----------------------------
EXTENDS ProjectOwnership

\* The parent is always registered. Each other declaration may be
\* observed, selected as an entry, or explained by independent evidence.
Parent == "Orders/Orders.csproj"
Child == "Orders/Rules/Rules.csproj"
Paths == {Child, "Client/package.json"}
VARIABLES scanned, observed, registered, supporting

Init ==
    /\ scanned = TRUE
    /\ observed = {}
    /\ registered = {}
    /\ supporting = {}

Next ==
    \/ /\ scanned' = ~scanned
       /\ UNCHANGED <<observed, registered, supporting>>
    \/ /\ observed' \in SUBSET Paths
       /\ UNCHANGED <<scanned, registered, supporting>>
    \/ /\ registered' \in SUBSET Paths
       /\ UNCHANGED <<scanned, observed, supporting>>
    \/ /\ supporting' \in SUBSET Paths
       /\ UNCHANGED <<scanned, observed, registered>>

Files == observed \cup {Parent}
Entries == registered \cup {Parent}
Report == Discovery(scanned, Files, Entries, supporting)

\* Check each path independently of the set operations in Discovery.
Reasons(file) ==
    {kind \in {"owner", "support"} :
        IF kind = "owner" THEN file \in Entries ELSE file \in supporting}

ExactFindings ==
    /\ Report.complete = scanned
    /\ \A f \in Paths \cup {Parent} :
        /\ (f \in Report.unexplained) <=> (f \in Files /\ Reasons(f) = {})
        /\ (f \in Report.conflicting) <=> (f \in Files /\ Cardinality(Reasons(f)) = 2)
        /\ (f \in Report.missing) <=> (scanned /\ f \in Entries /\ f \notin Files)

AllDeclarationsAccountedFor ==
    AccountedFor(Report) <=>
        /\ scanned
        /\ \A f \in Entries : f \in Files
        /\ \A f \in Files : Cardinality(Reasons(f)) = 1

\* Deliberate errors. Each changes one rule for recognizing a declaration.
TrustParent ==
    [Discovery(scanned, Files, Entries, supporting) EXCEPT !.unexplained = @ \ {Child}]

RequireRegistrationForAll == Discovery(scanned, Files, Entries, {})

AssumeMissing ==
    [Discovery(scanned, Files, Entries, supporting) EXCEPT !.missing = Entries \ Files]
=============================================================================
