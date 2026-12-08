#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname -- "$0")"
source ../source/.deps/activate.sh
export PATH="/workspace/newlang-tools/bin:$PATH"
head=47c6bcca6602a079ff34966389b02ed26d16be14
test "$(git -C source rev-parse HEAD)" = "$head"
test -z "$(git -C source status --porcelain)"
raw="$PWD/raw/${head:0:7}"
suite="$raw/address"
testcase=p2175_all_return_caller_change_rollback.unit
read -r build < "$suite/build-path.txt"
test "$(cat "$suite/driver.status")" != 0
rg -F "$testcase" "$suite/ctest.log" | grep -q 'Timeout'
sha256sum --check "$suite/binary.sha256" > "$suite/retry-binary-check.txt"
python3 -B - "$raw/sanitizer-tests.txt" "$suite/junit.xml" "$suite/initial-execution.json" "$testcase" <<'PY'
from collections import Counter
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

selection, junit, output, retry = sys.argv[1:]
expected = Path(selection).read_text().splitlines()
cases = list(ET.parse(junit).iter('testcase'))
names = [case.attrib['name'] for case in cases]
failed = [case.attrib['name'] for case in cases
          if case.find('failure') is not None or case.find('error') is not None]
skipped = [case.attrib['name'] for case in cases if case.find('skipped') is not None]
assert len(expected) == 123 and Counter(expected) == Counter(names)
assert failed == [retry] and not skipped
result = {'selected': len(expected), 'observed': len(names), 'passed': len(names) - 1,
          'failed': failed, 'skipped': skipped,
          'failure_kind': 'timeout in the combined local schedule'}
Path(output).write_text(json.dumps(result, indent=2) + '\n')
PY

date -u +%FT%TZ > "$suite/retry-start.txt"
status=0
ctest --test-dir "$build" --parallel 1 -R '^p2175_all_return_caller_change_rollback\.unit$' \
    --no-tests=error --output-on-failure --output-junit "$suite/retry-junit.xml" \
    > "$suite/retry-ctest.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$suite/retry-ctest.status"
cat "$suite/retry-ctest.log"
test "$status" = 0
sha256sum --check "$suite/binary.sha256" >> "$suite/retry-binary-check.txt"
python3 -B - "$suite/initial-execution.json" "$suite/retry-junit.xml" "$suite/execution.json" <<'PY'
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

initial, junit, output = map(Path, sys.argv[1:])
before = json.loads(initial.read_text())
cases = list(ET.parse(junit).iter('testcase'))
assert len(cases) == 1
retry, = cases
assert [retry.attrib['name']] == before['failed']
assert all(retry.find(kind) is None for kind in ('failure', 'error', 'skipped'))
result = {'selected': before['selected'], 'observed': before['observed'],
          'initial_passed': before['passed'], 'initial_timed_out': before['failed'],
          'isolated_retry_passed': [retry.attrib['name']], 'retry_seconds': retry.attrib['time'],
          'failed': [], 'skipped': [], 'missing': [], 'unexpected': [], 'duplicates': 0}
output.write_text(json.dumps(result, indent=2) + '\n')
print(result)
PY
