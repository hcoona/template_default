---------------------------- MODULE ContextPaths ----------------------------
EXTENDS ProjectOwnership, Naturals, Sequences

\* ENG-001. Paths are sequences of components below the checkout root.
\* The supplied observations concern an ordinary source, directory or
\* test query. Known copies and native declarations have separate checks.
Chain(path) == [i \in 1..(Len(path) + 1) |-> SubSeq(path, 1, i - 1)]
Prefixes(path) == {SubSeq(path, 1, i) : i \in 0..Len(path)}

\* via records visited directories absent from the final path after "..".
Usable(query, blocked) == (Prefixes(query.path) \cup query.via) \cap blocked = {}

\* Include unresolved and competing registrations before checking identity.
RegisteredRoots(scopes) == {s.root : s \in scopes}

\* The empty path denotes the repository, which has no catalog entry.
Boundary(scopes, directory) ==
    LET candidates == RegisteredRoots(scopes) \cap Prefixes(directory)
    IN CHOOSE r \in candidates \cup {<<>>} :
        \A other \in candidates : Len(other) <= Len(r)

\* ENG-002. Each observation concerns the directory just above tests/.
\* Test selection is evidence of use, never a claim of ownership.
TestLocation(scopes, base, signal) ==
    LET r == Boundary(scopes, base)
    IN CASE base \in RegisteredRoots(scopes) -> "local"
         [] r # <<>> /\ Append(r, "tests") \in Prefixes(base) -> "inside"
         [] OTHER -> CASE signal = "selected" -> "orphan"
                       [] signal = "possible" -> "unresolved"
                       [] OTHER -> "ordinary"

TestLocations(scopes, observations) ==
    LET found(k) == {p \in DOMAIN observations :
                         TestLocation(scopes, p, observations[p]) = k}
    IN [local |-> found("local"), orphan |-> found("orphan"),
        unresolved |-> found("unresolved")]

\* An unresolved location fails verification without inventing a suite.
\* Preserve independent discovery failures. A placement dispute stops at
\* the next registered boundary. A physical obstruction does not.
WithTestLocations(snapshot, report) ==
    [snapshot EXCEPT
        !.tests = report.local \cup report.orphan,
        !.covered = @ /\ report.unresolved = {},
        !.disputed = report.orphan \cup report.unresolved]

Disputed(root, directory, disputed) ==
    \E p \in disputed : root \in Prefixes(p) /\ Append(p, "tests") \in Prefixes(directory)

\* Locations name the directories containing AGENTS.md or tests/README.md.
Instructions(directory, authored) ==
    SelectSeq(Chain(directory), LAMBDA p : p \in authored)

SuiteGuidance(directory, localTests, readmes) ==
    {r \in localTests \cap readmes : Append(r, "tests") \in Prefixes(directory)}

NoLookup == [owners |-> {}, warning |-> FALSE, tests |-> {},
             instructions |-> <<>>, readmes |-> {}]

Lookup(snapshot, query) ==
    IF ~Usable(query, snapshot.blocked) THEN NoLookup
    ELSE LET dir == IF query.isDir THEN query.path
                    ELSE SubSeq(query.path, 1, Len(query.path) - 1)
             root == Boundary(snapshot.scopes, dir)
             reply == Context(snapshot.complete, snapshot.scopes,
                              snapshot.tests, snapshot.covered, root)
             localTests == {root} \cap snapshot.tests
         IN IF reply.owners = {} \/ Disputed(root, dir, snapshot.disputed) THEN NoLookup
            ELSE [owners |-> reply.owners, warning |-> reply.warning,
                  tests |-> localTests,
                  instructions |-> Instructions(dir, snapshot.authored),
                  readmes |-> SuiteGuidance(dir, localTests, snapshot.readmes)]
=============================================================================
