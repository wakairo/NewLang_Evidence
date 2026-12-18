#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
branch=archive/p2316-pointer-lifetime-repair-20261218
remote=https://github.com/wakairo/NewLang_Evidence.git
member=p2316-pointer-lifetime-repair
stage=evidence-stage
restore=evidence-restore
verify=/workspace/scratch/p2304/verify-evidence.py
export GIT_TERMINAL_PROMPT=0
remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}

test ! -e "$stage"
test ! -e "$restore"
test -z "$(git -C ../source status --porcelain)"
test -s raw/final-local-pin.json
test -s raw/public-pin.json
(
    cd .
    sha256sum -c raw/first-inputs.sha256
)
(
    cd ../source/tests/p2316/pointer-lifetime
    sha256sum -c inputs.sha256
)
remote_git ls-remote "$remote" "refs/heads/$branch" > evidence-preflight.txt
test ! -s evidence-preflight.txt

mkdir -p "$stage/$member/raw" "$stage/$member/cases" \
         "$stage/$member/tests/p2316"
cp raw/* "$stage/$member/raw/"
cp cases/* "$stage/$member/cases/"
cp qualify-final.sh archive-repair.sh "$stage/$member/"
cp -R ../source/tests/p2316/pointer-lifetime \
    "$stage/$member/tests/p2316/"
cp "$verify" "$stage/$member/verify-evidence.py"
cat > "$stage/$member/README.md" <<'EOF'
# #2316 pointer storage repair | P evidence

This is the follow-up to the original #2316 Evidence at commit
`830d33a5859139cc056c86d727648398e065147e` on
`archive/p2316-integer-ref-helpers-20261218`. The original archive is
unchanged. The old public compiler head was `0f3e847abcce898b8adccccba5591fcad358e141`.

`raw/old-measure.json` and `raw/first-inputs.sha256` freeze the first
independent P comparison at that old HEAD. `raw/block-ended-old.c` is
static evidence only and was never compiled or executed. The new tested
fixtures are in `tests/p2316/pointer-lifetime/`, byte-identical to the
published compiler tests.

`raw/repair-proof.md` explains the backend lifetime predicate, positive
and negative results, remaining limitations and unexecuted gates.
`raw/final-local-pin.json` has the exact local head, tree, parent,
full-index diffs and selected CTest counts. `raw/public-pin.json` holds
Draft #2318 identity, synthetic tree/parents and naturally started CI IDs.

The `raw/final-*` files hold local frontend-only CTest logs and JUnit
receipts on that final tree. GCC and Clang O0/O2 direct source results are
in `raw/pointer-storage-*.log`. The complete Required CI matrix is hosted.
No independent R source or oracle is included.

Run `verify-evidence.py check .` here to check every archived byte.
EOF
for file in "$stage/$member"/raw/* "$stage/$member"/cases/* \
            "$stage/$member"/tests/p2316/pointer-lifetime/*; do
    test -f "$file" && test ! -L "$file"
    test "$(head -c 4 "$file" | od -An -tx1 | tr -d ' ')" != 7f454c46
done
python3 -B "$verify" create "$stage/$member" > evidence-manifest.txt
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c user.name='Track P' \
    -c user.email=track-p@users.noreply.github.com \
    commit -qm 'Preserve #2316 pointer storage repair and native checks'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" > evidence-pin.txt
remote_git -C "$stage" push --no-follow-tags "$remote" \
    "$head:refs/heads/$branch" > evidence-push.log 2>&1
remote_git ls-remote "$remote" "refs/heads/$branch" > evidence-ref.txt
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - evidence-ref.txt
remote_git clone --depth=1 --single-branch --no-tags --no-local \
    --branch "$branch" "$remote" "$restore" > evidence-restore.log 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$head"
test "$(git -C "$restore" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$restore/.git/objects/info/alternates"
python3 -B "$verify" check "$restore/$member" \
    > evidence-restore-verified.txt
cmp evidence-manifest.txt evidence-restore-verified.txt
cmp raw/public-pin.json "$restore/$member/raw/public-pin.json"
(
    cd "$restore/$member"
    sha256sum -c raw/first-inputs.sha256
    cd tests/p2316/pointer-lifetime
    sha256sum -c inputs.sha256
) > evidence-frozen-verified.txt
date -u +%FT%TZ > evidence-verified-at.txt
cat evidence-pin.txt evidence-restore-verified.txt evidence-verified-at.txt
