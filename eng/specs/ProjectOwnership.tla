-------------------------- MODULE ProjectOwnership --------------------------
EXTENDS FiniteSets, Naturals, Sequences

\* complete means the catalog and all potential identity claims are known.
\* A read failure can hide a claim even if some scopes are visible.
\* A registration has a distinct slot, a root, and a typed identity.
\* The empty ID means a known absence of a usable native entry.
\* A test root is represented by the directory immediately above tests/.
Unresolved(scopes) == {s \in scopes : s.id = ""}

Prefixes(path) == {SubSeq(path, 1, i) : i \in 0..Len(path)}
RegisteredRoots(scopes) == {s.root : s \in scopes}

\* The catalog key of a project's direct group is independent of its
\* physical path. The empty sequence denotes a standalone project.
GroupMismatches(scopes) ==
    {p \in scopes : p.kind = "project" /\
        \E a \in scopes :
            /\ a.root \in Prefixes(p.root) \ {p.root}
            /\ p.group # (IF a.kind = "group" THEN a.root ELSE a.group)}

\* An owner's immediate tests directory cannot itself become an owner.
TestRootClashes(scopes) ==
    {s \in scopes : \E a \in scopes : s.root = Append(a.root, "tests")}

Conflicts(scopes) ==
    GroupMismatches(scopes) \cup TestRootClashes(scopes) \cup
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

SourceTestRoots(scopes, root, testRoots) ==
    IF Append(root, "tests") \in RegisteredRoots(scopes) THEN {}
    ELSE {root} \cap testRoots

\* ENG-002. A group owns tests without needing a source entry.
Orphans(scopes, testRoots) == testRoots \ {s.root : s \in scopes}

\* Each claim records the file, owner and whether it supplies the ID.
PathsOf(claims) == {c.path : c \in claims}
PrimaryEntries(claims) == PathsOf({c \in claims : c.isEntry})
ClaimsFor(claims, path) == {c \in claims : c.path = path}

\* ENG-002. A record concerns one specific output or input. Its source
\* denotes the established producer or data use. "" means unknown.
Origin(path, digest, records) ==
    LET exact == {r \in records : r.path = path}
    IN IF exact = {} THEN "none"
       ELSE IF Cardinality(exact) = 1 /\ digest # "" /\
               \A r \in exact : r.source # "" /\ r.digest = digest
            THEN "verified"
            ELSE "disputed"

\* An identified input can contain a valid declaration or deliberately
\* malformed text. Independent project use disputes that origin.
Classify(e, origin) ==
    IF origin = "disputed" THEN "unresolved"
    ELSE IF origin = "verified" THEN IF e.projectUse THEN "unresolved" ELSE "outside"
    ELSE IF ~e.usable THEN "unresolved"
    ELSE IF e.declaration \/ e.projectUse THEN "project"
    ELSE IF e.configuration THEN "outside"
    ELSE "unresolved"

\* The observed files include configurations and fixtures.
\* The local owner at each path is an independent boundary observation.
Discovery(scanned, files, claims, classification, localOwner) ==
    LET registered == PathsOf(claims)
        matching(kind) == {p \in files : classification[p] = kind}
    IN [complete |-> scanned,
        unresolved |-> files \ (matching("project") \cup matching("outside")),
        unregistered |-> matching("project") \ registered,
        conflicting |-> {p \in registered :
            \/ Cardinality(ClaimsFor(claims, p)) # 1
            \/ p \in matching("outside")},
        misplaced |-> PathsOf({c \in claims : c.owner # localOwner[c.path]}),
        missing |-> IF scanned THEN registered \ files ELSE {}]

AccountedFor(report) ==
    /\ report.complete
    /\ report.unresolved = {}
    /\ report.unregistered = {}
    /\ report.conflicting = {}
    /\ report.misplaced = {}
    /\ report.missing = {}

\* ENG-001. This selects the registration for an observed file.
\* Resolving its owner still requires a unique, usable identity.
Registration(files, claims, report, path) ==
    IF path \in files \ (report.conflicting \cup report.misplaced \cup report.unresolved)
    THEN ClaimsFor(claims, path)
    ELSE {}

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
