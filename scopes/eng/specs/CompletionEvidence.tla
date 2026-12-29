---------------------- MODULE CompletionEvidence -------------------------
EXTENDS CIEvidence

\* ENG-015. "passed" is an input from a completed, independently
\* identified publication, not a new decision about its raw cases.
SameAttempt(p) == Matches(p.wanted, p.report)
SameWork(p) == p.clean /\ p.merge /\ p.current
Delivered(p) == p.receipt /\ p.bytes /\ p.exit
Job(p) ==
    IF ~p.selected THEN "not-observed"
    ELSE IF ~Delivered(p) THEN "unavailable"
    ELSE IF ~SameAttempt(p) \/ ~SameWork(p) THEN "stale"
    ELSE "matched"

\* A complete local answer makes no claim about verification.
QueryOK(selected,matched,passed) == ~selected \/ (matched /\ passed)
Describe(p) ==
    LET matched == Job(p) = "matched"
    IN [job |-> Job(p), ok |-> QueryOK(p.selected,matched,p.report.passed),
        failure |-> matched /\ p.report.failure,
        gap |-> matched /\ p.report.gap]
===========================================================================
