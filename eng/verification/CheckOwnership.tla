--------------------------- MODULE CheckOwnership ---------------------------
EXTENDS ProjectOwnership, Naturals

VARIABLES complete, scopes, testRoots, covered

Roots == {"Checkout", "Checkout/Client", "Other"}
Projects == [slot : {1, 2}, kind : {"project"}, root : Roots,
             id : {"Checkout", "@example/client", ""}]
Group == [slot |-> 0, kind |-> "group", root |-> "Checkout", id |-> "Checkout"]

Init == complete = TRUE /\ scopes = {} /\ testRoots = {} /\ covered = TRUE

\* Slots preserve competing claims even if all other fields match.
AddScope ==
    /\ \E s \in Projects \cup {Group} :
        /\ \A other \in scopes : other.slot # s.slot
        /\ scopes' = scopes \cup {s}
    /\ UNCHANGED testRoots

RemoveScope ==
    /\ \E s \in scopes : scopes' = scopes \ {s}
    /\ UNCHANGED testRoots

ToggleTestRoot ==
    /\ \E root \in Roots :
        testRoots' = IF root \in testRoots THEN testRoots \ {root}
                     ELSE testRoots \cup {root}
    /\ UNCHANGED scopes

Next ==
    \/ /\ (AddScope \/ RemoveScope \/ ToggleTestRoot)
       /\ UNCHANGED <<complete, covered>>
    \/ /\ complete' = ~complete
       /\ UNCHANGED <<scopes, testRoots, covered>>
    \/ /\ covered' = ~covered
       /\ UNCHANGED <<scopes, testRoots, complete>>

Identity(s) == <<s.kind, s.id>>

\* Derive the expected answer directly from the registrations.
ExpectedOwners(root) ==
    {s \in scopes :
        /\ complete
        /\ s.root = root
        /\ s.id # ""
        /\ {t \in scopes : t.root = root} = {s}
        /\ {t \in scopes : Identity(t) = Identity(s)} = {s}}

Answer(root) == Context(complete, scopes, testRoots, covered, root)

NoFalseOwner ==
    \A root \in Roots : Answer(root).owners \subseteq ExpectedOwners(root)

ExpectedPass ==
    /\ complete
    /\ covered
    /\ \A s \in scopes : s.id # ""
    /\ Cardinality({s.root : s \in scopes}) = Cardinality(scopes)
    /\ Cardinality({Identity(s) : s \in scopes}) = Cardinality(scopes)
    /\ \A root \in testRoots : \E s \in scopes : s.root = root

VerificationMatchesRules ==
    Passes(complete, scopes, testRoots, covered) <=> ExpectedPass

PairedLookups ==
    \A s \in scopes :
        s \in ExpectedOwners(s.root) =>
            /\ Answer(s.root).owners = {s}
            /\ SourceTestRoots(s, testRoots) =
                {root \in testRoots : Answer(root).owners = {s}}

WarningsMatch ==
    \A root \in Roots :
        Answer(root).warning <=> (ExpectedOwners(root) # {} /\ ~ExpectedPass)

\* Mutations checked by separate negative configurations.
MatchPathAsId(ready, ss, root) == {s \in ss : ready /\ s.id = root}

TrustPartialCatalog(ready, ss, root) ==
    {s \in ss : s.root = root} \ (Unresolved(ss) \cup Conflicts(ss))

AcceptUnreadableCatalog(ready, ss, ts, ok) ==
    /\ ok /\ Unresolved(ss) = {} /\ Conflicts(ss) = {}
    /\ Orphans(ss, ts) = {}

IgnoreDiscovery(ready, ss, ts, ok) ==
    /\ ready /\ Unresolved(ss) = {} /\ Conflicts(ss) = {}
    /\ Orphans(ss, ts) = {}

PerRootConflicts(ss) ==
    {s \in ss : \E t \in ss \ {s} : s.root = t.root}

IgnoreMissingEntry(ss) == {}

RequireTests(ready, ss, ts, ok) ==
    /\ ready /\ ok
    /\ Unresolved(ss) = {} /\ Conflicts(ss) = {}
    /\ ts = {s.root : s \in ss}

HideTestRoots(s, ts) == {}

RejectOnMissingEntry(ready, ss, ts, ok, root) ==
    LET found == PossibleOwners(ready /\ Unresolved(ss) = {}, ss, root)
    IN [owners |-> found, warning |-> found # {} /\ ~Passes(ready, ss, ts, ok)]

OmitOrphanWarning(ready, ss, ts, ok, root) ==
    LET found == PossibleOwners(ready, ss, root)
    IN [owners |-> found, warning |-> found # {} /\ ~Passes(ready, ss, {}, ok)]
=============================================================================
