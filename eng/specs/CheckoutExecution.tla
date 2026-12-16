-------------------------- MODULE CheckoutExecution -------------------------
\* ENG-004. One stable checkout per invocation. Origins are observations
\* of the effective inputs, including local edits.
SameSource(requested, origin) == requested = origin

SelectBuild(requested, build) ==
    IF build.succeeded /\ build.present /\ SameSource(requested, build.origin)
    THEN {build.output}
    ELSE {}

\* The command still needs to apply its own rules after this check.
MayAnswer(requested, selected, running, inputs) ==
    /\ running \in selected
    /\ inputs = requested
=============================================================================
