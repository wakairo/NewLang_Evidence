#!/usr/bin/env bash
set -euo pipefail
record=$(realpath "$(dirname "$0")/..")
orig=$1
compiler=$2
sdk=$3
export PATH="$sdk:$PATH"
timer="$record/tools/child-time.py"
mkdir -p "$record/base" "$record/controls"
{
  git -C "$(dirname "$compiler")" log -1 --format='compiler %H%ntree %T'
  git -C "$orig" log -1 --format='originals %H'
  gcc-14 -dumpfullversion
  clang --version | sed -n '1p'
  sha256sum "$compiler" "$orig/good/G07.nl" "$orig/changed/V07.nl" "$orig/bad/B19.nl"
} > "$record/base/identity.txt"
python3 - "$timer" "$orig/tools/measure.py" "$compiler" "$record/base" G07 V07 B19 <<'PY'
from pathlib import Path
import sys

timer = sys.argv.pop(1)
sys.argv.pop(0)
script = sys.argv[0]
source = Path(script).read_text()
assert source.count("'/usr/bin/time'") == 1
exec(compile(source.replace("'/usr/bin/time'", repr(timer)), script, "exec"),
     {"__name__": "__main__", "__file__": script})
PY
sed 's/^fn history_limit() -> usize { usize(16) }$/fn history_limit() -> usize { usize(64) }/' "$orig/good/G07.nl" > "$record/controls/G07-capacity-only.nl"
changes=$(diff -U0 "$orig/good/G07.nl" "$record/controls/G07-capacity-only.nl" || test "$?" = 1)
test "$(printf '%s\n' "$changes" | awk '/^[+-]fn history_limit/ {n++} END {print n}')" = 2
printf 'b666ea30e871eb9e10e7ebf320f11eac6eb5981c5a38b04bdef8cbf11595498a  %s/controls/S30.pank\n' "$record" | sha256sum --check
capture() {
  local label=$1
  shift
  local result=0
  timeout 150 "$timer" -v -o "$record/controls/$label.time" "$@" > "$record/controls/$label.stdout" 2> "$record/controls/$label.stderr" || result=$?
  printf '%s\t%s\n' "$label" "$result" | tee -a "$record/controls/status.tsv"
}
: > "$record/controls/status.tsv"
capture capacity.check "$compiler" --check "$record/controls/G07-capacity-only.nl"
capture capacity.emit "$compiler" --emit-c17-to "$record/controls/capacity.c" "$record/controls/G07-capacity-only.nl"
capture V07.emit "$compiler" --emit-c17-to "$record/controls/V07.c" "$orig/changed/V07.nl"
capture B19.emit "$compiler" --emit-c17-to "$record/controls/B19.c" "$orig/bad/B19.nl"
capture S30.check "$compiler" --check "$record/controls/S30.pank"
capture S30.emit "$compiler" --emit-c17-to "$record/controls/S30.c" "$record/controls/S30.pank"
capture loop.check "$compiler" --check "$record/controls/2611-loop.nl"
capture loop.emit "$compiler" --emit-c-library "$record/controls/2611-lib" "$record/controls/2611-loop.nl"
