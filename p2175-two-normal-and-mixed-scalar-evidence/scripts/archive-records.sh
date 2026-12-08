#!/usr/bin/env bash
set -euo pipefail

area=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$area"
export PATH="/workspace/newlang-tools/bin:$PATH"
head=cdb458e70a6ceb41c99a9aa06520246df4a3fca5
raw="$area/raw/${head:0:7}"
test "$(git -C source rev-parse HEAD)" = "$head"
test "$(cat "$raw/public-push.status")" = 0
for execution in "$raw/release-execution.json" "$raw/"{address,undefined}/execution.json; do
    jq -e '.selected == .observed and
           (.failed + .skipped + .missing + .unexpected | length) == 0 and
           .duplicates == 0' "$execution" >/dev/null
done

repo=https://github.com/wakairo/NewLang_Evidence.git
branch=p2175-ordinary-if-edges-evidence
parent=a428f4664ee4e7bbc5bfc613fbe1459a0fdb0d9f
parent_tree=4739353d6117d687c4649ace8681ddd1ce1981de
prior=(p2175 p2175-product-field-metadata p2175-mixed-return-packages p2175-ordinary-scalar-arms p2175-return-scalar-evidence)
read -r archive_dir < "$raw/archive-stage-path.txt"
[[ "$archive_dir" == /tmp/p2175-normal-scalar-evidence.* ]]
test ! -L "$archive_dir"
stage="$archive_dir/stage"
restore="$archive_dir/restored"
cohort_name=p2175-two-normal-and-mixed-scalar-evidence
cohort="$stage/$cohort_name"
test "$(git -C "$stage" rev-parse HEAD)" = "$parent"
test "$(git -C "$stage" rev-parse HEAD^{tree})" = "$parent_tree"
test -z "$(git -C "$stage" status --porcelain)"
test "$(git ls-remote "$repo" "refs/heads/$branch" | cut -f1)" = "$parent"

mkdir -p "$cohort/scripts"
cp -R first raw "$cohort/"
cp impact.py qualify-release.sh qualify-reference.sh qualify-sanitizers.sh finalize-qualification.sh \
    qualification-template.md public-check.sh archive-records.sh evidence-manifest.py \
    measure-family.py audit-scalar-replay.py audit-mixed-local.py audit-profiles.py verify-output.py \
    observe-quantities.c observe-main.c observe-profiles.c \
    ../native-matrix.py ../count-ctest.py ../source-law-repair/capture.py \
    "$cohort/scripts/"
cp "$raw/qualification.md" "$cohort/README.md"
if rg -a -i -l 'x-amz-''signature=|gh[pousr]_[a-z0-9]{20,}|github_pat_[a-z0-9_]{30,}|authorization: (bearer|token) |[?&]sig=[A-Za-z0-9%]+' \
    "$cohort" > "$archive_dir/exclusions.txt"; then
    printf '%s\n' 'Archive staging matched a credential-like string' >&2
    exit 1
else
    test "$?" -eq 1
fi
python3 -B ./evidence-manifest.py "$cohort" write > "$archive_dir/manifest-created.txt"
git -C "$stage" config user.name "$(git -C source config user.name)"
git -C "$stage" config user.email "$(git -C source config user.email)"
git -C "$stage" add -- "$cohort_name"
git -C "$stage" commit -qm 'Archive P2175 ordinary normal and local mixed scalar replay'
archive_head=$(git -C "$stage" rev-parse HEAD)
archive_tree=$(git -C "$stage" rev-parse HEAD^{tree})
test -z "$(git -C "$stage" diff --name-only HEAD^ HEAD -- "${prior[@]}")"
printf '%s %s %s\n' "$archive_head" "$archive_tree" "$parent" > "$archive_dir/pinned.git"
git -C "$stage" push "$repo" "HEAD:refs/heads/$branch" > "$archive_dir/push.log" 2>&1
test "$(git ls-remote "$repo" "refs/heads/$branch" | cut -f1)" = "$archive_head"
git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" \
    "$repo" "$restore" > "$archive_dir/restore.log" 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$archive_head"
test "$(git -C "$restore" rev-parse HEAD^{tree})" = "$archive_tree"
test ! -e "$restore/.git/objects/info/alternates"
for name in "${prior[@]}" "$cohort_name"; do
    cmp "$stage/$name/manifest.json" "$restore/$name/manifest.json"
    python3 -B ./evidence-manifest.py "$restore/$name" verify
done > "$raw/archive-verified.txt"
printf 'Branch %s\nHEAD %s\nTree %s\nParent %s\n' \
    "$branch" "$archive_head" "$archive_tree" "$parent" >> "$raw/archive-verified.txt"
cat "$raw/archive-verified.txt"
