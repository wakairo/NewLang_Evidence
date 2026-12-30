#!/bin/sh
set -eu
evidence=$(CDPATH='' cd -- "$(dirname "$0")/.." && pwd)
checkout=${1:?Pass an independent checkout of the pinned compiler}
output=${2:?Pass a new output directory}
cmake_cmd=${CMAKE:-cmake}
checkout=$(cd "$checkout" && pwd)
test "$(git -C "$checkout" rev-parse HEAD)" = "$(sed -n '1p' "$evidence/identity.txt")"
test "$(git -C "$checkout" rev-parse HEAD^{tree})" = "$(sed -n '2p' "$evidence/identity.txt")"
(cd "$evidence" && sha256sum -c MANIFEST.sha256 && sha256sum -c INPUTS.sha256)
mkdir "$output"
output=$(cd "$output" && pwd)
LC_ALL=C
export LC_ALL
CC=gcc-14 "$cmake_cmd" -S "$checkout" -B "$output/build" -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON
"$cmake_cmd" --build "$output/build" --target newlangc p2199_owned_view --parallel 4
gcc-14 -std=c17 -Wall -Wextra -Werror -O0 -g -I"$checkout/src" -I"$checkout/include" -I"$checkout" \
    "$evidence/tools/observe.c" -L"$output/build" \
    -lnewlang_semantic -lnewlang_parser -lnewlang_lexer -lnewlang_checked \
    -lnewlang_syntax -lnewlang_source -lnewlang_diagnostic -o "$output/observer"
python3 -B "$evidence/tools/observe-all.py" "$output/observer" "$evidence" "$output/observations"
for mode in normal san; do
    if test "$mode" = san; then set -- --san; else set --; fi
    python3 -B "$evidence/tools/verify.py" "$output/build/newlangc" "$evidence" head \
        "$evidence/tools/trace.c" "$output/run-$mode" "$@"
    gzip -dc "$evidence/results/run-$mode.json.gz" > "$output/archived-$mode.json"
    python3 -B "$evidence/tools/compare.py" "$output/archived-$mode.json" "$output/run-$mode/matrix.json"
done
ctest_cmd="$(dirname "$cmake_cmd")/ctest"
if ! test -x "$ctest_cmd"; then ctest_cmd=ctest; fi
"$ctest_cmd" --test-dir "$output/build" --output-on-failure -R '^p2199_owner_view[.]unit$'
mkdir "$output/archived-observations"
tar -xzf "$evidence/results/observations.tar.gz" -C "$output/archived-observations"
python3 - "$output/archived-observations/observed-final" "$output/observations" <<'PY'
from pathlib import Path
import re
import sys

def observations(folder):
    return {
        file.name: re.sub(r"(?m)^ACCEPT source=\S+ ", "ACCEPT ", file.read_text())
        for file in Path(folder).iterdir() if file.is_file()
    }

expected, actual = map(observations, sys.argv[1:])
assert expected == actual, sorted(name for name in expected.keys() | actual.keys()
                                  if expected.get(name) != actual.get(name))
print(f"All {len(actual)} archived observer outputs reproduced.")
PY
