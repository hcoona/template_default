--------------------------- MODULE CheckOwnership ---------------------------
EXTENDS ProjectOwnership, Naturals

VARIABLES projects, testRoots

Ids == {"a", "b"}
LayoutRoots == {"parent", "nested"}
Sources == [layoutRoot : LayoutRoots, visibility : {"public", "private"},
            pathId : Ids, id : Ids]
TestPaths == [layoutRoot : LayoutRoots, id : Ids]

Init == projects = {} /\ testRoots = {}

\* Edits generate snapshots between calls. One declaration per source path.
AddProject ==
    /\ Cardinality(projects) < 2
    /\ \E p \in Sources :
        /\ \A q \in projects :
            <<p.layoutRoot, p.visibility, p.pathId>> #
            <<q.layoutRoot, q.visibility, q.pathId>>
        /\ projects' = projects \cup {p}
    /\ UNCHANGED testRoots

RemoveProject ==
    /\ \E p \in projects : projects' = projects \ {p}
    /\ UNCHANGED testRoots

ToggleTestRoot ==
    /\ \E t \in TestPaths :
        testRoots' = IF t \in testRoots THEN testRoots \ {t} ELSE testRoots \cup {t}
    /\ UNCHANGED projects

Next == AddProject \/ RemoveProject \/ ToggleTestRoot

\* Check results directly against the input facts, including invalid cases.
NoFalseOwner ==
    \A t \in testRoots :
        \A p \in PossibleOwners(projects, t) :
            /\ {q \in projects : q.id = t.id} = {p}
            /\ p.layoutRoot = t.layoutRoot
            /\ p.pathId = t.id

VerificationMatchesRules ==
    Passes(projects, testRoots) <=>
        /\ Cardinality({p.id : p \in projects}) = Cardinality(projects)
        /\ \A p \in projects : p.pathId = p.id
        /\ \A t \in testRoots :
            \E p \in projects : p.layoutRoot = t.layoutRoot /\ p.id = t.id

PairedLookups ==
    Passes(projects, testRoots) =>
        /\ \A t \in testRoots :
            \E p \in projects : PossibleOwners(projects, t) = {p}
        /\ \A p \in projects :
            SourceTestRoots(p, testRoots) =
                {t \in testRoots : PossibleOwners(projects, t) = {p}}

\* Deliberately wrong alternatives used only by the negative configurations.
IgnoreLayoutRoot(ps, t) ==
    LET owners == {p \in ps : p.id = t.id}
    IN  IF Cardinality(owners) = 1 THEN {p \in owners : p.pathId = p.id} ELSE {}

PerRootConflicts(ps) ==
    {p \in ps : \E q \in ps \ {p} : TestRoot(q) = TestRoot(p)}

RequireTests(ps, ts) ==
    /\ Misplaced(ps) = {} /\ Conflicts(ps) = {}
    /\ ts = {TestRoot(p) : p \in ps}

HideTestRoots(p, ts) == {}
=============================================================================
