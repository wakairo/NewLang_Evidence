#!/usr/bin/env bash
set -euo pipefail
mode=$1
export P2311_WORKERS=$2
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
case "$mode" in
    normal) compiler=/usr/bin/cc ;;
    address|undefined) compiler=clang-23 ;;
    *) exit 2 ;;
esac
export TMPDIR="$PWD/temp/$mode"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
ulimit -c 0
test ! -e "raw/$mode-qualification"
mkdir -p "$TMPDIR" qualified-tools
status=0
python3 -B qualify-full.py "$mode" "$compiler" > "raw/$mode-qualification-progress.log" 2>&1 || status=$?
printf '%s\n' "$status" > "raw/$mode-qualification.status"
tail -8 "raw/$mode-qualification-progress.log"
if test "$status" -ne 0; then exit "$status"; fi
cp "$mode-build/newlangc" "qualified-tools/newlangc-$mode"
sha256sum "qualified-tools/newlangc-$mode" > "raw/$mode-qualification-binary.sha256"
test "$(cat "raw/$mode-qualification/status.txt")" = '1560/1560 pass'
df -B1 . > "raw/$mode-build-cleanup.txt"
df -Pi . >> "raw/$mode-build-cleanup.txt"
du -sB1 "$mode-build" >> "raw/$mode-build-cleanup.txt"
rm -rf -- "$mode-build"
df -B1 . >> "raw/$mode-build-cleanup.txt"
df -Pi . >> "raw/$mode-build-cleanup.txt"
