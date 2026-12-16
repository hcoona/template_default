-------------------------- MODULE CheckEvidence -----------------------------
EXTENDS ProjectOwnership

\* Vary native evidence and deployment records independently of registration.
VARIABLES evidence, registered, example
Examples == {"absent", "sample", "other", "match", "mixed", "changed",
             "noDigest", "unknownSource", "competing"}
Init ==
    /\ evidence = [usable |-> TRUE, declaration |-> TRUE, projectUse |-> FALSE,
                   configuration |-> FALSE]
    /\ registered = TRUE
    /\ example = "absent"
Next ==
    \/ /\ \E field \in DOMAIN evidence :
              evidence' = [evidence EXCEPT ![field] = ~@]
       /\ UNCHANGED <<registered, example>>
    \/ /\ registered' = ~registered
       /\ UNCHANGED <<evidence, example>>
    \/ /\ example' \in Examples
       /\ UNCHANGED <<evidence, registered>>

Sample == "Orders/tests/fixtures/Orders.csproj"
File == IF example = "sample" THEN Sample ELSE "Orders/.agents/skills/review-adr/apm.yml"
Record == [path |-> File, digest |-> "current", activeOwner |-> "./review-adr/src/review-adr"]
Other == [Record EXCEPT !.path = "Orders/.agents/skills/review-adr/copy/apm.yml"]
Records ==
    CASE example \in {"absent", "sample"} -> {}
      [] example = "other" -> {Other}
      [] example = "match" -> {Record}
      [] example = "mixed" -> {Record, Other}
      [] example = "changed" -> {[Record EXCEPT !.digest = "previous"]}
      [] example = "noDigest" -> {[Record EXCEPT !.digest = ""]}
      [] example = "unknownSource" -> {[Record EXCEPT !.activeOwner = ""]}
      [] example = "competing" -> {Record, [Record EXCEPT !.activeOwner = "second"]}
Attribution == DeploymentStatus(File, "current", Records)

Claim == [path |-> File, owner |-> "Orders", isEntry |-> FALSE]
Claims == IF registered THEN {Claim} ELSE {}
Kind == Classify(evidence, Attribution)
Observe(claims) ==
    Discovery(TRUE, {File}, claims, [p \in {File} |-> Kind],
              [p \in PathsOf(claims) |-> "Orders"])
Scan(claims) == Observe(claims)
Report == Scan(Claims)

\* Independent conditions for a positive finding in either direction.
NoRecord == example \in {"absent", "sample", "other"}
Verified == example \in {"match", "mixed"}
ExactOrigin ==
    /\ (Attribution = "none") <=> NoRecord
    /\ (Attribution = "verified") <=> Verified
    /\ (Attribution = "disputed") <=> (~NoRecord /\ ~Verified)
Native ==
    /\ evidence.usable /\ NoRecord
    /\ evidence.declaration \/ evidence.projectUse
Outside ==
    /\ ~evidence.projectUse
    /\ Verified
       \/ (NoRecord /\ evidence.usable /\ evidence.configuration /\ ~evidence.declaration)

FindingsMatchEvidence ==
    /\ (Kind = "project") <=> Native
    /\ (Kind = "outside") <=> Outside
    /\ (Kind = "unresolved") <=> (~Native /\ ~Outside)
    /\ (File \in Report.unregistered) <=> (Native /\ ~registered)
    /\ (File \in Report.conflicting) <=> (Outside /\ registered)
    /\ (File \in Report.unresolved) <=> (~Native /\ ~Outside)
    /\ AccountedFor(Report) <=> ((Native /\ registered) \/ (Outside /\ ~registered))

LookupNeedsEvidence ==
    Registration({File}, Claims, Report, File) = IF Native THEN Claims ELSE {}

\* Uncertainty at one path cannot prevent reporting a known absence.
SeparateAbsence ==
    LET absent == [Claim EXCEPT !.path = "Orders/Missing.csproj"]
    IN  /\ Report.missing = {}
        /\ Scan(Claims \cup {absent}).missing = {absent.path}

\* Deliberate mistakes in classification and direct lookup.
TrustSameContent ==
    IF Record.digest \in {r.digest : r \in Records} THEN "verified"
    ELSE DeploymentStatus(File, "current", Records)
IgnoreDrift ==
    DeploymentStatus(File, "current", {[r EXCEPT !.digest = "current"] : r \in Records})
TrustOneSource ==
    IF Record \in Records THEN "verified" ELSE DeploymentStatus(File, "current", Records)
TrustFixturePath ==
    IF File = Sample THEN "outside" ELSE Classify(evidence, Attribution)
TrustConfiguration ==
    IF evidence.configuration THEN "outside" ELSE Classify(evidence, Attribution)
TrustCopiedName ==
    IF Verified /\ evidence.declaration THEN "project" ELSE Classify(evidence, Attribution)
GuessFromCatalog ==
    LET finding == Classify(evidence, Attribution)
    IN IF registered /\ finding = "unresolved" THEN "project" ELSE finding
ReturnUnresolved(fs, cs, report, p) ==
    IF p \in fs \ (report.conflicting \cup report.misplaced) THEN ClaimsFor(cs, p) ELSE {}
SuppressMissing(cs) ==
    IF Kind = "unresolved" THEN [Observe(cs) EXCEPT !.missing = {}] ELSE Observe(cs)
=============================================================================
