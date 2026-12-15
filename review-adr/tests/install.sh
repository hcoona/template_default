#!/bin/sh
set -eu

scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
producer="$scratch/producer"
consumer="$scratch/consumer"
replay="$scratch/replay"
package=review-adr/src/review-adr
source_file="$package/.apm/skills/review-adr/SKILL.md"
deployed=.agents/skills/review-adr/SKILL.md

export APM_HOME="$scratch/apm-home"
git init -q "$producer"
git init -q "$consumer"
git init -q "$replay"
mkdir -p "$producer/$package"
cp -R "$package/." "$producer/$package/"
cp apm.yml apm.lock.yaml .gitignore "$producer/"
(
    cd "$producer"
    apm install --frozen
    cmp "$source_file" "$deployed"
    git check-ignore -q "$deployed"
    apm audit --ci
)
cmp apm.lock.yaml "$producer/apm.lock.yaml"

cat > "$consumer/apm.yml" <<EOF
name: test-consumer
version: 0.1.0
targets: [agent-skills]
dependencies:
    apm:
        - path: ../producer/$package
        - path: ../producer/other/src
EOF
# A second package with a common basename catches the collision in APM #6544.
other="$producer/other/src"
other_skill=.apm/skills/review-other/SKILL.md
other_deployed=.agents/skills/review-other/SKILL.md
mkdir -p "$other/$(dirname "$other_skill")"
cat > "$other/apm.yml" <<EOF
name: review-other
version: 0.1.0
description: A second local skill for the deployment test.
EOF
cat > "$other/$other_skill" <<EOF
---
name: review-other
description: Exercise two different local packages together.
---

# Review a second example
EOF
(
    cd "$consumer"
    apm install --no-frozen
    cmp "../producer/$source_file" "$deployed"
    cmp "$other/$other_skill" "$other_deployed"
)
cp "$consumer/apm.yml" "$consumer/apm.lock.yaml" "$replay/"
(
    cd "$replay"
    apm install --frozen
    cmp "../producer/$source_file" "$deployed"
    cmp "$other/$other_skill" "$other_deployed"
    cmp ../consumer/apm.lock.yaml apm.lock.yaml

    printf '\nCheck the scope.\n' >> "../producer/$source_file"
    if apm install --frozen > ../frozen.log 2>&1; then
        echo "Frozen install accepted changed source content." >&2
        exit 1
    fi
    grep -q 'content differs from its locked snapshot' ../frozen.log || {
        cat ../frozen.log >&2
        exit 1
    }
    cmp ../consumer/apm.lock.yaml apm.lock.yaml
    cmp "../consumer/$deployed" "$deployed"
    apm install --no-frozen
    cmp "../producer/$source_file" "$deployed"
    apm install --frozen
    cmp "$other/$other_skill" "$other_deployed"
)
