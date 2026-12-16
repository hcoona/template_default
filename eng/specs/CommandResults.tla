--------------------------- MODULE CommandResults ---------------------------
EXTENDS CatalogOwnership

\* A known violation can coexist with gaps in the observations.
Status(complete, valid) ==
    IF ~complete THEN "incomplete" ELSE IF valid THEN "ok" ELSE "failed"

\* An answer is a singleton containing an owner or a confirmed non-owner role.
\* Optional context can be unavailable even with an established owner.
ContextResult(known, available, extras) ==
    LET answer == IF known THEN available ELSE {}
    IN [status |-> Status(known /\ (answer = {} \/ extras), answer # {}),
        answer |-> answer]

\* Preserve the findings for diagnostics even when the scan has gaps.
\* A rejected export cannot supply usable registrations for comparison.
VerificationResult(evaluated, known, scopes, suites, report) ==
    IF ~evaluated THEN [status |-> "incomplete", reports |-> {}]
    ELSE [status |-> Status(known /\ report.complete /\ report.unresolved = {},
                            Passes(known, scopes, suites, AccountedFor(report))),
          reports |-> {report}]

ExitCode(status) == IF status = "ok" THEN 0 ELSE 1
=============================================================================
