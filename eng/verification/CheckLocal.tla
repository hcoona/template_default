------------------------------ MODULE CheckLocal -----------------------------
EXTENDS CheckProtocol

\* Cross the local path, deployment and directory contracts with a
\* readable or unreadable competing primary. Exercise the same protocol.
LocalCases == [command : {"copy", "manifestCopy", "changed", "independentUse", "otherRecord",
                          "unreadable", "prohibited", "missingSuiteConflict", "suiteConflict"},
               export : {"valid"}, peer : {"distinct", "unknown"}]

Skill == Orders \o <<".agents", "skills", "review-adr">>
Text == Append(Skill, "SKILL.md")
Manifest == Append(Skill, "apm.yml")
Extra == Append(Suite, "Nested")
Missing == Append(Extra, "Nested.csproj")

LocalFacts(r) ==
    LET mode == r.command
        clash == mode \in {"missingSuiteConflict", "suiteConflict"}
        base == Facts([command |-> "source", export |-> r.export, peer |-> r.peer,
                       helper |-> "registered", scan |-> TRUE,
                       suite |-> IF mode = "missingSuiteConflict" THEN "absent" ELSE "present"])
        file == CASE mode = "manifestCopy" -> Manifest
                  [] clash -> base.query.path
                  [] OTHER -> Text
        records == IF mode = "otherRecord" THEN {Manifest} ELSE {Text, Manifest}
    IN [base EXCEPT !.query.path = file, !.query.candidate = file = Manifest,
            !.deployments = [p \in records |-> "current"],
            !.digest = IF mode = "changed" THEN "different" ELSE "current",
            !.projectUse = mode = "independentUse",
            !.unreadable = IF mode = "unreadable" THEN {Skill} ELSE {},
            !.blocked = IF mode = "prohibited" THEN {Skill} ELSE {},
            !.scopes = IF clash THEN @ \cup {Component(Extra, "")} ELSE @,
            !.claims = IF clash THEN @ \cup {Claim(Missing, Extra, TRUE)} ELSE @,
            !.identities = [p \in PrimaryProjects(base.claims) \cup (IF clash THEN {Missing} ELSE {}) |->
                               IF p = Missing THEN "absent" ELSE base.identities[p]]]

LocalExpected ==
    LET mode == request.command
        owned == {<<"component", "Orders">>}
        answer == CASE mode \in {"copy", "manifestCopy"} -> {<<"deployment", "">>}
                    [] mode \in {"otherRecord", "missingSuiteConflict", "suiteConflict"}
                       /\ request.peer = "distinct" -> owned
                    [] OTHER -> {}
        ok == mode \in {"copy", "manifestCopy"} \/ (mode = "otherRecord" /\ answer = owned)
        status == IF ok THEN "ok" ELSE IF mode = "prohibited" THEN "failed" ELSE "incomplete"
    IN [body |-> [status |-> status, answer |-> answer, project |-> {},
                  tests |-> IF ok /\ answer = owned THEN {Orders} ELSE {}],
        exit |-> IF ok THEN 0 ELSE 1]

OnlyManifests(r) ==
    LET d == LocalFacts(r)
    IN IF d.query.candidate THEN d ELSE [d EXCEPT !.deployments = [p \in {} |-> ""]]
IgnoreReadError(r) ==
    LET d == LocalFacts(r)
    IN [d EXCEPT !.blocked = @ \cup d.unreadable, !.unreadable = {}]
SkipMissingSuite(r) ==
    LET d == LocalFacts(r)
    IN IF r.command = "missingSuiteConflict"
       THEN [d EXCEPT !.scopes = @ \ {Component(Extra, "")}] ELSE d
=============================================================================
