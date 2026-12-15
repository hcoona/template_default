-------------------------- MODULE ProjectOwnership --------------------------
EXTENDS FiniteSets

\* One stable checkout. A project has a native id and a directory pathId.
\* A test root is identified by its layout root and the ID in its path.
TestRoot(p) == [layoutRoot |-> p.layoutRoot, id |-> p.id]

\* ENG-001. Positive answers allowed for a test lookup. On a conforming
\* checkout the owner is required. On invalid input the caller may get
\* no answer even when this particular test root has a unique owner.
PossibleOwners(projects, root) ==
    LET claims == {p \in projects : p.id = root.id}
    IN  IF Cardinality(claims) = 1
        THEN {p \in claims : p.layoutRoot = root.layoutRoot /\ p.pathId = p.id}
        ELSE {}

\* Existing test roots reported for a source lookup in a valid checkout.
SourceTestRoots(p, testRoots) == {TestRoot(p)} \cap testRoots

\* ENG-002. IDs are unique repository-wide. Test paths are relative to the layout root.
Misplaced(projects) == {p \in projects : p.pathId # p.id}

Conflicts(projects) ==
    {p \in projects : \E q \in projects \ {p} : q.id = p.id}

Orphans(projects, testRoots) ==
    testRoots \ {TestRoot(p) : p \in projects}

Passes(projects, testRoots) ==
    /\ Misplaced(projects) = {}
    /\ Conflicts(projects) = {}
    /\ Orphans(projects, testRoots) = {}
=============================================================================
