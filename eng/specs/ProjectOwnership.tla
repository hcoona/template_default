-------------------------- MODULE ProjectOwnership --------------------------
EXTENDS FiniteSets

\* complete means the catalog and all potential identity claims are known.
\* A read failure can hide a claim even if some scopes are visible.
\* A registration has a distinct slot, a root, and a typed identity.
\* The empty ID means a known absence of a usable native entry.
\* A test root is represented by the directory immediately above tests/.
Unresolved(scopes) == {s \in scopes : s.id = ""}

Conflicts(scopes) ==
    {s \in scopes : \E other \in scopes \ {s} :
        \/ other.root = s.root
        \/ /\ other.kind = s.kind
           /\ other.id = s.id
           /\ s.id # ""}

\* ENG-001. A positive answer needs a unique registration and identity.
PossibleOwners(complete, scopes, root) ==
    IF complete
    THEN {s \in scopes : s.root = root} \ (Unresolved(scopes) \cup Conflicts(scopes))
    ELSE {}

SourceTestRoots(scope, testRoots) == {scope.root} \cap testRoots

\* ENG-002. A group owns tests without needing a source entry.
Orphans(scopes, testRoots) == testRoots \ {s.root : s \in scopes}

\* ENG-002. Compare exact authored paths with two independent sources
\* of evidence. Supporting files have no independent contract. An entry
\* that also configures a workspace is still a project entry.
\* A partial scan cannot prove that an entry is missing.
Discovery(scanned, files, entries, supporting) ==
    [complete |-> scanned,
     unexplained |-> files \ (entries \cup supporting),
     conflicting |-> files \cap entries \cap supporting,
     missing |-> IF scanned THEN entries \ files ELSE {}]

AccountedFor(report) ==
    /\ report.complete
    /\ report.unexplained = {}
    /\ report.conflicting = {}
    /\ report.missing = {}

\* covered is the discovery verdict. It can fail even when every
\* registered identity is known and a local answer is unambiguous.
Passes(complete, scopes, testRoots, covered) ==
    /\ complete
    /\ covered
    /\ Unresolved(scopes) = {}
    /\ Conflicts(scopes) = {}
    /\ Orphans(scopes, testRoots) = {}

\* ENG-001. For an ownership query the empty set means lookup failure.
\* A defect elsewhere changes the warning, preserving the local answer.
Context(complete, scopes, testRoots, covered, root) ==
    LET found == PossibleOwners(complete, scopes, root)
    IN [owners |-> found,
        warning |-> found # {} /\ ~Passes(complete, scopes, testRoots, covered)]
=============================================================================
