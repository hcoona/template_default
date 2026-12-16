-------------------------- MODULE ProjectOwnership --------------------------
EXTENDS FiniteSets, Naturals, Sequences

\* complete means the catalog and all potential identity claims are known.
\* A read failure can hide a claim even if some scopes are visible.
\* root and id preserve the actual path and the ecosystem's ID. The
\* observed rootKey (one key per component) and idKey compare without
\* regard to case. They never replace a path or ID in a lookup result.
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

\* Only independent owners have roots. Native helpers and test projects
\* registered under an existing owner do not participate in this check.
InsideSuite(parent, child) ==
    Append(parent.rootKey, "tests") \in Prefixes(child.rootKey)

TestRootClashes(scopes) ==
    {s \in scopes : \E a \in scopes : InsideSuite(a, s)}

SameRoot(a, b) == a.rootKey = b.rootKey
SameIdentity(a, b) == a.kind = b.kind /\ a.id # "" /\ a.idKey = b.idKey

Conflicts(scopes) ==
    GroupMismatches(scopes) \cup TestRootClashes(scopes) \cup
    {s \in scopes : \E other \in scopes \ {s} :
        SameRoot(s, other) \/ SameIdentity(s, other)}

\* ENG-001. A positive answer needs a unique registration and identity.
PossibleOwners(complete, scopes, root) ==
    IF complete
    THEN {s \in scopes : s.root = root} \ (Unresolved(scopes) \cup Conflicts(scopes))
    ELSE {}

SourceTestRoots(scopes, root, present) ==
    IF present /\ ~(\E a, s \in scopes : a.root = root /\ InsideSuite(a, s))
    THEN {root} ELSE {}

\* ENG-002. A group owns tests without needing a source entry.
Orphans(scopes, testRoots) == testRoots \ {s.root : s \in scopes}

\* Each claim records the file, owner and whether it supplies the ID.
PathsOf(claims) == {c.path : c \in claims}
PrimaryEntries(claims) == PathsOf({c \in claims : c.isEntry})
ClaimsFor(claims, path) == {c \in claims : c.path = path}

\* ENG-002. Use file records from the native deployment lock.
\* An unknown digest or active owner is represented by "".
DeploymentStatus(path, digest, deployments) ==
    LET exact == {r \in deployments : r.path = path}
    IN IF exact = {} THEN "none"
       ELSE IF Cardinality(exact) = 1 /\ digest # "" /\
               \A r \in exact : r.activeOwner # "" /\ r.digest = digest
            THEN "verified"
            ELSE "disputed"

\* A deployed copy can contain a declaration. Independent project use
\* conflicts with treating the file as a copy.
Classify(e, deployment) ==
    IF deployment = "disputed" THEN "unresolved"
    ELSE IF deployment = "verified" THEN IF e.projectUse THEN "unresolved" ELSE "outside"
    ELSE IF ~e.usable THEN "unresolved"
    ELSE IF e.declaration \/ e.projectUse THEN "project"
    ELSE IF e.configuration THEN "outside"
    ELSE "unresolved"

\* The observed files include configurations and installed copies.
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

\* ENG-001 requires complete identity claims and the requested scope's
\* local observations. The discovery verdict belongs to ENG-002.
Context(complete, scopes, root, hasTests) ==
    LET found == PossibleOwners(complete, scopes, root)
    IN [owners |-> found,
        tests |-> IF found = {} THEN {} ELSE SourceTestRoots(scopes, root, hasTests)]
=============================================================================
