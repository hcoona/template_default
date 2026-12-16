---------------------------- MODULE ContextPaths ----------------------------
EXTENDS ProjectOwnership

\* ENG-001. Paths are sequences of components below the checkout root.
\* The supplied observations concern an ordinary source, directory or
\* test query. Known copies and native declarations have separate checks.
Chain(path) == [i \in 1..(Len(path) + 1) |-> SubSeq(path, 1, i - 1)]

\* via records visited directories absent from the final path after "..".
Usable(query, blocked) == (Prefixes(query.path) \cup query.via) \cap blocked = {}

\* Include unresolved and competing registrations before checking identity.
\* The empty path denotes the repository, which has no catalog entry.
Boundary(scopes, directory) ==
    LET candidates == RegisteredRoots(scopes) \cap Prefixes(directory)
    IN CHOOSE r \in candidates \cup {<<>>} :
        \A other \in candidates : Len(other) <= Len(r)

\* Directories are represented by the path just above tests/. Ordinary
\* file names and runner search paths do not establish additional roots.
LocalSuites(scopes, directories) == RegisteredRoots(scopes) \cap directories

\* Only an explicit native test declaration supplies evidence of placement.
MisplacedTests(scopes, declaredTests) ==
    {p \in declaredTests :
        LET dir == SubSeq(p, 1, Len(p) - 1)
            root == Boundary(scopes, dir)
        IN root = <<>> \/ Append(root, "tests") \notin Prefixes(dir)}

CheckPlacement(report, scopes, declaredTests) ==
    [report EXCEPT !.misplaced = @ \cup MisplacedTests(scopes, declaredTests)]

\* Locations name the directories containing AGENTS.md or tests/README.md.
Instructions(directory, authored) ==
    SelectSeq(Chain(directory), LAMBDA p : p \in authored)

SuiteGuidance(directory, localTests, readmes) ==
    {r \in localTests \cap readmes : Append(r, "tests") \in Prefixes(directory)}

NoLookup == [owners |-> {}, tests |-> {},
             instructions |-> <<>>, readmes |-> {}]

Lookup(snapshot, query) ==
    IF ~Usable(query, snapshot.blocked) THEN NoLookup
    ELSE LET dir == IF query.isDir THEN query.path
                    ELSE SubSeq(query.path, 1, Len(query.path) - 1)
             root == Boundary(snapshot.scopes, dir)
             reply == Context(snapshot.complete, snapshot.scopes, root, root \in snapshot.tests)
         IN IF reply.owners = {} THEN NoLookup
            ELSE [owners |-> reply.owners, tests |-> reply.tests,
                  instructions |-> Instructions(dir, snapshot.authored),
                  \* A conflicting descendant can make a suite unsafe for
                  \* collection while its README still applies to siblings.
                  readmes |-> SuiteGuidance(dir, {root} \cap snapshot.tests, snapshot.readmes)]
=============================================================================
