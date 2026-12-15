-------------------------- MODULE ProjectOwnership --------------------------
EXTENDS FiniteSets

\* complete means the whole catalog is available. On a read failure,
\* the observed scopes may be empty or partial and cannot prove uniqueness.
\* A registration has a distinct slot, a root, and a typed identity.
\* The empty ID represents a registered project with no usable native entry.
\* A test root is represented by the directory immediately above tests/.
Unresolved(scopes) == {s \in scopes : s.id = ""}

Conflicts(scopes) ==
    {s \in scopes : \E other \in scopes \ {s} :
        \/ other.root = s.root
        \/ /\ other.kind = s.kind
           /\ other.id = s.id
           /\ s.id # ""}

\* ENG-001. A positive answer needs a unique registration and identity.
\* On an unrelated error the command can still withhold this answer.
PossibleOwners(complete, scopes, root) ==
    IF complete
    THEN {s \in scopes : s.root = root} \ (Unresolved(scopes) \cup Conflicts(scopes))
    ELSE {}

SourceTestRoots(scope, testRoots) == {scope.root} \cap testRoots

\* ENG-002. A group owns tests without needing a source entry.
Orphans(scopes, testRoots) == testRoots \ {s.root : s \in scopes}

Passes(complete, scopes, testRoots) ==
    /\ complete
    /\ Unresolved(scopes) = {}
    /\ Conflicts(scopes) = {}
    /\ Orphans(scopes, testRoots) = {}
=============================================================================
