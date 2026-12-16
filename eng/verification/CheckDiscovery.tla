-------------------------- MODULE CheckDiscovery ----------------------------
EXTENDS CatalogOwnership

Main == "Checkout/Orders/src/Orders.csproj"
Child == "Checkout/Orders/Rules/Orders.Rules.csproj"
Client == "Client/package.json"
Unit == "Checkout/Orders/tests/Orders.UnitTests/Orders.UnitTests.csproj"
Suite == "Checkout/tests/Checkout.EndToEndTests/Checkout.EndToEndTests.csproj"

Claim(path, owner, isPrimary) == [path |-> path, owner |-> owner, isPrimary |-> isPrimary]
Parent == Claim(Main, "Orders", TRUE)
Additional == Claim(Child, "Orders", FALSE)
Promoted == Claim(Child, "Orders.Rules", TRUE)
Standalone == Claim(Client, "Client", TRUE)
ComponentTest == Claim(Unit, "Orders", FALSE)
GroupTest == Claim(Suite, "Checkout", FALSE)
Participant == Claim(Suite, "Orders", FALSE)

Paths == {Child, Client, Unit, Suite}
Options == {Additional, Promoted, Standalone, ComponentTest, GroupTest, Participant}
VARIABLES scanned, observed, registered, nonProjects

Init ==
    /\ scanned = TRUE
    /\ observed = {}
    /\ registered = {}
    /\ nonProjects = {}

Toggle(items, x) == IF x \in items THEN items \ {x} ELSE items \cup {x}

Next ==
    \/ /\ scanned' = ~scanned
       /\ UNCHANGED <<observed, registered, nonProjects>>
    \/ /\ \E p \in Paths : observed' = Toggle(observed, p)
       /\ UNCHANGED <<scanned, registered, nonProjects>>
    \/ /\ \E c \in Options : registered' = Toggle(registered, c)
       /\ UNCHANGED <<scanned, observed, nonProjects>>
    \/ /\ \E p \in {Child, Client} : nonProjects' = Toggle(nonProjects, p)
       /\ UNCHANGED <<scanned, observed, registered>>

Files == observed \cup {Main}
Claims == registered \cup {Parent}
\* A promoted child has its own boundary. Group tests stay at the group.
Local == [p \in Paths \cup {Main} |->
    CASE p = Suite -> "Checkout"
      [] p = Client -> "Client"
      [] p = Child /\ Promoted \in Claims -> "Orders.Rules"
      [] OTHER -> "Orders"]
Category(p, excluded) == IF p \in excluded THEN "outside" ELSE "project"
Categories(excluded) == [p \in Files |-> Category(p, excluded)]
Report == Discovery(scanned, Files, Claims, Categories(nonProjects), Local)

\* Derive the expected results from the individual examples.
At(p) == {c \in Claims : c.path = p}
Double(p) ==
    \/ p = Child /\ {Additional, Promoted} \subseteq Claims
    \/ p = Suite /\ {GroupTest, Participant} \subseteq Claims

ExactFindings ==
    /\ Report.complete = scanned
    /\ Report.unresolved = {}
    /\ \A p \in Paths \cup {Main} :
        /\ (p \in Report.unregistered) <=>
            (p \in Files /\ p \notin nonProjects /\ At(p) = {})
        /\ (p \in Report.conflicting) <=>
            (Double(p) \/ (p \in Files \cap nonProjects /\ At(p) # {}))
        /\ (p \in Report.misplaced) <=>
            ((p = Suite /\ Participant \in Claims) \/ (p = Child /\ Double(p)))
        /\ (p \in Report.missing) <=> (scanned /\ p \notin Files /\ At(p) # {})

AllDeclarationsAccountedFor ==
    AccountedFor(Report) <=>
        /\ scanned
        /\ Participant \notin Claims
        /\ \A c \in Claims : c.path \in Files \ nonProjects
        /\ \A p \in Files \ nonProjects : Cardinality(At(p)) = 1

ExactRegistration ==
    \A p \in Paths \cup {Main} :
        Registration(Files, Claims, Report, p) =
            IF p \in Files \ nonProjects /\ ~Double(p) /\ Participant \notin At(p)
            THEN At(p) ELSE {}

\* After resolving the catalog boundary, a direct lookup only observes
\* this file and the claims at its path. It has no enumeration verdict.
DirectRegistration(p) ==
    LET claims == At(p)
        report == Discovery(FALSE, {p}, claims,
                            [f \in {p} |-> Category(f, nonProjects)],
                            [f \in {p} |-> Local[f]])
    IN Registration({p}, claims, report, p)

LocalRegistration ==
    \A p \in Files : DirectRegistration(p) = Registration(Files, Claims, Report, p)

OnlyPrimaryProjects ==
    PrimaryProjects(Claims) = {c.path : c \in Claims \cap {Parent, Promoted, Standalone}}

\* Each negative configuration changes one observable result.
TrustParent ==
    [Discovery(scanned, Files, Claims, Categories(nonProjects), Local)
        EXCEPT !.unregistered = @ \ {Child}]

RequireRegistrationForAll == Discovery(scanned, Files, Claims, Categories({}), Local)

TreatTestsAsFixtures ==
    Discovery(scanned, Files, Claims, Categories(nonProjects \cup {Unit, Suite}), Local)

AssumeMissing ==
    [Discovery(scanned, Files, Claims, Categories(nonProjects), Local)
        EXCEPT !.missing = PathsOf(Claims) \ Files]

TrustParticipant(fs, cs, report, p) ==
    IF p \in fs \ report.conflicting THEN ClaimsFor(cs, p) ELSE {}

RequireCleanInventory(p) ==
    IF AccountedFor(Report) THEN Registration(Files, Claims, Report, p) ELSE {}

AllProjectsAsPrimary(cs) == PathsOf(cs)
=============================================================================
