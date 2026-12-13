#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test build/newlangc -nt source/src/c17_copy_call_internal.h
test "$(git -C source show -s --format='%H %T %P')" = "$(cat rework/qualified/identity.txt)"
test -z "$(git -C source status --porcelain)"
sha256sum first/oracle.json baseline/matrix/results.json build/newlangc build/p2227_observe >rework/qualified/matrix-inputs.sha256
python3 rework/measure.py build rework/qualified/p1117-fence rework/prototype-d7f7f7aa p1117-effect.nl >rework/qualified/p1117-fence.log
python3 - <<'PY'
from pathlib import Path
import json
p = Path("rework/qualified/p1117-fence/results.json")
row = json.loads(p.read_bytes())["p1117-effect"]
assert [row[phase]["status"] for phase in ("check", "c17", "named", "fresh")] == [0, 4, 4, 4]
print("P1117 exact refusal", [row[phase]["status"] for phase in ("check", "c17", "named", "fresh")])
PY
python3 measure.py build rework/qualified/frozen >rework/qualified/frozen.log
python3 rework/measure.py build rework/qualified/replays rework/first '*.nl' >rework/qualified/replays.log
python3 source/tests/p2227/run.py "$PWD/build/newlangc" "$PWD/build/p2227_observe" clang none >rework/qualified/native-clang.log
clang-format --dry-run --Werror source/src/{main.c,semantic_check.c,c17_copy_call_internal.h} source/tests/p2227/observe.c >rework/qualified/format.log 2>&1
wc -l rework/qualified/{frozen,replays,native-clang}.log
tail -n 3 rework/qualified/native-clang.log
