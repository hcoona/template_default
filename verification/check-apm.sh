#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
workspace="$scratch/workspace"
export APM_HOME="$scratch/apm-home"

git init -q "$workspace"
cp apm.yml apm.lock.yaml .gitignore "$workspace/"
skills="review-adr review-docs"
for name in $skills; do
    package="$name/src/$name"
    mkdir -p "$workspace/$package"
    cp -R "$package/." "$workspace/$package/"
done

(
    cd "$workspace"
    apm install --frozen
    for name in $skills; do
        deployed=".agents/skills/$name/SKILL.md"
        cmp "$name/src/$name/.apm/skills/$name/SKILL.md" "$deployed"
        git check-ignore -q "$deployed"
    done
    apm audit --ci
)
cmp apm.lock.yaml "$workspace/apm.lock.yaml"

sh review-adr/tests/install.sh
