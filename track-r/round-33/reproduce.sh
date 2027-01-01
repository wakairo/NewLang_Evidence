#!/usr/bin/env bash
set -euo pipefail

if [[ $# -gt 1 ]]; then
    printf 'Usage: %s [new-output-directory]\n' "$0" >&2
    exit 2
fi
evidence=$(cd -- "$(dirname -- "$0")" && pwd)
output=${1:-r33-rerun}
cmake_bin=${R33_CMAKE:-cmake}
baseline=a674fc068420426734ee92a248e8a60274f27a66
release=5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4

(cd "$evidence" && sha256sum -c SHA256SUMS)
mkdir -- "$output"
cd -- "$output"

measure_revision() {
    local label=$1
    local revision=$2
    local directory="$label"
    local source="$directory/source"
    local build="$directory/build"

    mkdir -p -- "$source"
    curl --fail --silent --show-error --location --connect-timeout 15 --max-time 180 \
        --output "$directory/source.tar.gz" \
        "https://codeload.github.com/wakairo/NewLang_Compiler/tar.gz/$revision"
    tar -xzf "$directory/source.tar.gz" --strip-components=1 -C "$source"
    "$cmake_bin" -S "$source" -B "$build" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON > "$directory/configure.log" 2>&1
    "$cmake_bin" --build "$build" --target newlangc -j "${R33_BUILD_JOBS:-4}" \
        > "$directory/build.log" 2>&1
    "$build/newlangc" --version > "$directory/compiler-version.log"
    python3 "$evidence/measure.py" "$build/newlangc" "$directory/first-pass"
    python3 "$evidence/measure.py" "$build/newlangc" "$directory/repaired-v2" \
        --archive "$evidence/track-r33-v2.tar"
}

measure_revision baseline "$baseline"
measure_revision "release-$release" "$release"
python3 "$evidence/summarize.py" \
    baseline/first-pass "release-$release/first-pass" \
    baseline/repaired-v2 "release-$release/repaired-v2" > summary.json
