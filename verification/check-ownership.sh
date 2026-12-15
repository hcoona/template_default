#!/bin/sh
set -eu

cd "$(dirname "$0")"
jar="$(mise where github:tlaplus/tlaplus)/tla2tools.jar"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT

check_model() {
    config=$1
    expected_status=$2
    expected_result=$3
    log="$scratch/$config.log"
    status=0
    java -XX:+UseParallelGC -DTLA-Library=../specs -cp "$jar" tlc2.TLC \
        -metadir "$scratch/$config" -config "$config.cfg" "$model.tla" \
        >"$log" 2>&1 || status=$?
    if [ "$status" -ne "$expected_status" ] || ! grep -Fq "$expected_result" "$log"; then
        cat "$log" >&2
        echo "Unexpected TLC result for $config.cfg" >&2
        exit 1
    fi
    if [ "$status" -eq 0 ]; then
        printf '%s ' "$config.cfg"
        grep -F "$expected_result" "$log"
    else
        printf '%s produced the expected counterexample. %s\n' "$config.cfg" "$expected_result"
    fi
}

# Each scope keeps its models in ../specs relative to the configuration.
model=CheckProjectGroups
check_model CheckProjectGroups 0 ', 8192 distinct states found, 0 states left on queue.'
check_model AllowTwoGroups 12 'Invariant DirectMembership is violated.'
check_model MatchParticipants 12 'Invariant SharedRequirement is violated.'
check_model OwnershipAsCoverage 12 'Invariant OwnershipAndCoverage is violated.'
check_model FallBackToParent 12 'Invariant NestedScopes is violated by the initial state:'

model=CheckCatalogReview
check_model CheckCatalogReview 0 ', 648 distinct states found, 0 states left on queue.'
check_model CompareByPath 12 'Invariant RevisionComparison is violated.'
check_model AssumeEmpty 12 'Invariant RevisionComparison is violated.'
check_model DefaultPrivate 12 'Invariant PerUseAudience is violated.'

cd ../eng/verification
model=CheckOwnership
check_model CheckOwnership 0 ', 3200 distinct states found, 0 states left on queue.'
check_model TrustPartialCatalog 12 'Invariant NoFalseOwner is violated.'
check_model AcceptUnreadableCatalog 12 'Invariant VerificationMatchesRules is violated.'
check_model MatchPathAsId 12 'Invariant NoFalseOwner is violated.'
check_model PerRootConflicts 12 'Invariant VerificationMatchesRules is violated.'
check_model IgnoreMissingEntry 12 'Invariant VerificationMatchesRules is violated.'
check_model RequireTests 12 'Invariant VerificationMatchesRules is violated.'
check_model HideTestRoots 12 'Invariant PairedLookups is violated.'
