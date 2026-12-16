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
         IN IF reply.owners = {} THEN NoLookup
            ELSE [owners |-> reply.owners, warning |-> reply.warning,
                  tests |-> localTests,
                  instructions |-> Instructions(dir, snapshot.authored),
                  readmes |-> SuiteGuidance(dir, localTests, snapshot.readmes)]
=============================================================================
