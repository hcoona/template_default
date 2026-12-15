--------------------------- MODULE CheckOwnership ---------------------------
EXTENDS ProjectOwnership, Naturals

VARIABLES scopes, testRoots

Roots == {"Checkout", "Checkout/Client", "Other"}
Projects == [slot : {1, 2}, kind : {"project"}, root : Roots,
             id : {"Checkout", "@example/client", ""}]
Group == [slot |-> 0, kind |-> "group", root |-> "Checkout", id |-> "Checkout"]

Init == scopes = {} /\ testRoots = {}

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

Next == AddScope \/ RemoveScope \/ ToggleTestRoot

Identity(s) == <<s.kind, s.id>>

NoFalseOwner ==
    \A root \in testRoots :
        \A s \in PossibleOwners(scopes, root) :
            /\ s.id # ""
            /\ {t \in scopes : t.root = root} = {s}
            /\ {t \in scopes : Identity(t) = Identity(s)} = {s}

VerificationMatchesRules ==
    Passes(scopes, testRoots) <=>
        /\ \A s \in scopes : s.id # ""
        /\ Cardinality({s.root : s \in scopes}) = Cardinality(scopes)
        /\ Cardinality({Identity(s) : s \in scopes}) = Cardinality(scopes)
        /\ \A root \in testRoots : \E s \in scopes : s.root = root

PairedLookups ==
    Passes(scopes, testRoots) =>
        /\ \A root \in testRoots :
            \E s \in scopes : PossibleOwners(scopes, root) = {s}
        /\ \A s \in scopes :
            SourceTestRoots(s, testRoots) =
                {root \in testRoots : PossibleOwners(scopes, root) = {s}}

\* Mutations checked by separate negative configurations.
MatchPathAsId(ss, root) == {s \in ss : s.id = root}

PerRootConflicts(ss) ==
    {s \in ss : \E t \in ss \ {s} : s.root = t.root}

IgnoreMissingEntry(ss) == {}

RequireTests(ss, ts) ==
    /\ Unresolved(ss) = {} /\ Conflicts(ss) = {}
    /\ ts = {s.root : s \in ss}

HideTestRoots(s, ts) == {}
=============================================================================
