--------------------------- MODULE CheckExecution ---------------------------
EXTENDS CheckoutExecution

VARIABLES target, builtFrom, inputs, status, running
Snapshots == [tree : {"left", "right"}, revision : {"base", "candidate"},
              edits : {"clean", "C", "D"}]
Base == [tree |-> "left", revision |-> "base", edits |-> "clean"]

Init ==
    /\ target = Base /\ builtFrom = Base /\ inputs = Base
    /\ status = "ready" /\ running = "local"
Next ==
    \/ /\ target' \in Snapshots /\ UNCHANGED <<builtFrom, inputs, status, running>>
    \/ /\ builtFrom' \in Snapshots /\ UNCHANGED <<target, inputs, status, running>>
    \/ /\ inputs' \in Snapshots /\ UNCHANGED <<target, builtFrom, status, running>>
    \/ /\ status' \in {"ready", "failed", "missing"}
       /\ UNCHANGED <<target, builtFrom, inputs, running>>
    \/ /\ running' \in {"local", "installed", "none"}
       /\ UNCHANGED <<target, builtFrom, inputs, status>>

\* Failure can leave a file. Success can still leave no executable.
Attempt == [origin |-> builtFrom, output |-> "local",
            succeeded |-> status # "failed", present |-> status # "missing"]
Selected == SelectBuild(target, Attempt)
Expected ==
    /\ status = "ready"
    /\ target.tree = builtFrom.tree
    /\ target.revision = builtFrom.revision
    /\ target.edits = builtFrom.edits

ExactBuild == Selected = IF Expected THEN {"local"} ELSE {}
OneCheckout ==
    MayAnswer(target, Selected, running, inputs) <=>
        Expected /\ running = "local" /\ inputs = target

ReuseDirty(a, b) ==
    /\ a.tree = b.tree /\ a.revision = b.revision
    /\ (a.edits = "clean") = (b.edits = "clean")
IgnoreWorktree(a, b) == a.revision = b.revision /\ a.edits = b.edits
IgnoreRevision(a, b) == a.tree = b.tree /\ a.edits = b.edits
FallBackToInstalled(t, b) ==
    IF ~b.succeeded THEN {"installed"}
    ELSE IF b.present /\ b.origin = t THEN {b.output} ELSE {}
AssumeOutput(t, b) == IF b.succeeded /\ b.origin = t THEN {b.output} ELSE {}
MixCheckouts(t, selected, executable, observed) == executable \in selected
TrustPath(t, selected, executable, observed) == observed = t /\ selected # {}
=============================================================================
