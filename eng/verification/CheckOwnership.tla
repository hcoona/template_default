--------------------------- MODULE CheckOwnership ---------------------------
EXTENDS ProjectOwnership, Naturals

VARIABLES complete, scopes, testRoots

Roots == {"Checkout", "Checkout/Client", "Other"}
Projects == [slot : {1, 2}, kind : {"project"}, root : Roots,
             id : {"Checkout", "@example/client", ""}]
Group == [slot |-> 0, kind |-> "group", root |-> "Checkout", id |-> "Checkout"]

Init == complete = TRUE /\ scopes = {} /\ testRoots = {}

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
       /\ UNCHANGED complete
    \/ /\ complete' = ~complete
       /\ UNCHANGED <<scopes, testRoots>>

Identity(s) == <<s.kind, s.id>>

NoFalseOwner ==
    \A root \in Roots :
        \A s \in PossibleOwners(complete, scopes, root) :
            /\ complete
            /\ s.id # ""
            /\ {t \in scopes : t.root = root} = {s}
            /\ {t \in scopes : Identity(t) = Identity(s)} = {s}

VerificationMatchesRules ==
    Passes(complete, scopes, testRoots) <=>
        /\ complete
        /\ \A s \in scopes : s.id # ""
        /\ Cardinality({s.root : s \in scopes}) = Cardinality(scopes)
        /\ Cardinality({Identity(s) : s \in scopes}) = Cardinality(scopes)
        /\ \A root \in testRoots : \E s \in scopes : s.root = root

PairedLookups ==
    Passes(complete, scopes, testRoots) =>
        /\ \A root \in testRoots :
            \E s \in scopes : PossibleOwners(complete, scopes, root) = {s}
        /\ \A s \in scopes :
            /\ PossibleOwners(complete, scopes, s.root) = {s}
            /\ SourceTestRoots(s, testRoots) =
                {root \in testRoots : PossibleOwners(complete, scopes, root) = {s}}

\* Mutations checked by separate negative configurations.
MatchPathAsId(ready, ss, root) == {s \in ss : ready /\ s.id = root}

TrustPartialCatalog(ready, ss, root) ==
    {s \in ss : s.root = root} \ (Unresolved(ss) \cup Conflicts(ss))

AcceptUnreadableCatalog(ready, ss, ts) ==
    /\ Unresolved(ss) = {} /\ Conflicts(ss) = {}
    /\ Orphans(ss, ts) = {}

PerRootConflicts(ss) ==
    {s \in ss : \E t \in ss \ {s} : s.root = t.root}

IgnoreMissingEntry(ss) == {}

RequireTests(ready, ss, ts) ==
    /\ ready
    /\ Unresolved(ss) = {} /\ Conflicts(ss) = {}
    /\ ts = {s.root : s \in ss}

HideTestRoots(s, ts) == {}
=============================================================================
