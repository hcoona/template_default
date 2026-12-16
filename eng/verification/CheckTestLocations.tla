------------------------- MODULE CheckTestLocations -------------------------
EXTENDS ContextPaths

Group == <<"Checkout">>
Parent == <<"Checkout", "Orders">>
Child == <<"Checkout", "Orders", "Rules">>
Assets == <<"Checkout", "Orders", "src">>
Fixture == <<"Checkout", "Orders", "tests", "inputs">>
Outside == <<"Unowned">>
Bases == {Group, Parent, Child, Assets, Fixture, Outside}

VARIABLES base, signal, child, covered
Init ==
    /\ base = Parent /\ signal = "selected"
    /\ child = "valid" /\ covered = TRUE
Next ==
    \/ /\ base' \in Bases
       /\ UNCHANGED <<signal, child, covered>>
    \/ /\ signal' \in {"selected", "possible", "none"}
       /\ UNCHANGED <<base, child, covered>>
    \/ /\ child' \in {"valid", "invalid", "absent"}
       /\ UNCHANGED <<base, signal, covered>>
    \/ /\ covered' = ~covered
       /\ UNCHANGED <<base, signal, child>>

Checkout == [root |-> Group, kind |-> "group", id |-> "Checkout"]
Orders == [root |-> Parent, kind |-> "project", id |-> "Orders"]
Rules == [root |-> Child, kind |-> "project",
          id |-> IF child = "valid" THEN "Rules" ELSE ""]
Nested == [root |-> Assets \o <<"tests", "Nested">>, kind |-> "project", id |-> "Nested"]
Scopes == {Checkout, Orders, Nested} \cup (IF child = "absent" THEN {} ELSE {Rules})

\* Orders always has tests. Vary a second directory or its own contents.
Observations == [p \in {Parent, base} |-> IF p = base THEN signal ELSE "none"]
Report == TestLocations(Scopes, Observations)
Before == [scopes |-> Scopes, complete |-> TRUE, covered |-> covered,
           tests |-> {}, blocked |-> {}, disputed |-> {}, authored |-> {}, readmes |-> {}]
Snapshot == WithTestLocations(Before, Report)
Query(path) == Lookup(Snapshot, [path |-> path, via |-> {}, isDir |-> TRUE])

Direct == base \in {Group, Parent} \/ (base = Child /\ child # "absent")
Unplaced == ~Direct /\ base # Fixture
Problem == Unplaced /\ signal # "none"
ExpectedPass == covered /\ child # "invalid" /\ ~Problem

ExactLocations ==
    /\ Report.local = IF Direct THEN {Parent, base} ELSE {Parent}
    /\ Report.orphan = IF Unplaced /\ signal = "selected" THEN {base} ELSE {}
    /\ Report.unresolved = IF Unplaced /\ signal = "possible" THEN {base} ELSE {}

TestVerdict ==
    /\ Passes(TRUE, Scopes, Snapshot.tests, Snapshot.covered) = ExpectedPass
    /\ Query(Parent).owners = {Orders}
    /\ Query(Parent).warning = ~ExpectedPass
    /\ Query(Nested.root).owners = {Nested}
    /\ Query(Nested.root).warning = ~ExpectedPass

TestLookup ==
    LET answer == Query(Append(base, "tests"))
    IN CASE Problem \/ base = Outside \/ (base = Child /\ child = "invalid")
                -> answer = NoLookup
         [] base = Group -> answer.owners = {Checkout}
         [] base = Child /\ child = "valid" -> answer.owners = {Rules}
         [] OTHER -> answer.owners = {Orders}

EveryDirectory(ss, p, hint) == IF p \in RegisteredRoots(ss) THEN "local" ELSE "orphan"
RequireRunner(ss, p, hint) == IF hint = "selected" THEN "local" ELSE "ordinary"
DropUncertainty == [TestLocations(Scopes, Observations) EXCEPT !.unresolved = {}]
BorrowAncestor(root, dir, disputes) == FALSE
BlockDescendants(root, dir, disputes) ==
    \E p \in disputes : Append(p, "tests") \in Prefixes(dir)
=============================================================================
