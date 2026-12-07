#!/usr/bin/env bash
set -euo pipefail
root=$PWD
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
out="$root/raw/archived-standalone"
mkdir "$out"
scratch=$(mktemp -d /dev/shm/p2163-archived.XXXXXX)
source="$scratch/source"
cleanup() {
    if [[ -f "$source/.git" ]]; then
        git -C "$repo" worktree remove "$source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
base=726e91348fde775694194b318a9013dd70071ec6
current=8effeb35f3c494497b2c5c17338b40de86054fbc
v20=6ee04e0eaef593e151641da2bf5dda50f9fcb47e
v21=9fddff29074b07201165b113a581f7dda780598f
bash "$record" "$out/archived-objects" git -C "$repo" fetch --no-tags --depth=1 origin "$v20" "$v21"
bash "$record" "$out/worktree" git -C "$repo" worktree add --detach "$source" "$base"
for pin in "$base" "$current"; do
    git -C "$source" switch --detach "$pin"
    for script in p1098/evidence_test.py p1107/p1098_forward.py; do
        file=$(basename "$script" .py)
        status=0
        bash "$record" "$out/$pin-$file" python3 -B "$source/tests/$script" || status=$?
        test "$status" -eq 1
        rg -q "No module named 'versioned_freeze'" "$out/$pin-$file.stderr"
    done
done
git -C "$source" switch --detach "$v20"
bash "$record" "$out/v20-pins" git -C "$source" show -s --format='%H%n%T%n%P'
bash "$record" "$out/v20-helper" sha256sum "$source/tests/support/versioned_freeze.py"
bash "$record" "$out/v20-p1098" python3 -B "$source/tests/p1098/evidence_test.py"
git -C "$source" switch --detach "$v21"
bash "$record" "$out/v21-pins" git -C "$source" show -s --format='%H%n%T%n%P'
bash "$record" "$out/v21-helper" sha256sum "$source/tests/support/versioned_freeze.py"
bash "$record" "$out/v21-p1107" python3 -B "$source/tests/p1107/p1098_forward.py"
cat "$out/v20-p1098.stdout" "$out/v21-p1107.stdout"
