#!/bin/sh
set -eu
capture() {
    file=$1
    function=$2
    if frama-c -wp -wp-rte -wp-prover qed -wp-fct "$function" \
        /calibration/bounds.c > "$file" 2>&1; then
        cat "$file"
    else
        cat "$file"
        return 1
    fi
}
all_proved() {
    python3 - "$1" <<'PY'
from pathlib import Path
import re
import sys

output = Path(sys.argv[1]).read_text()
summary = re.search(r"Proved goals:\s*(\d+)\s*/\s*(\d+)", output)
sys.exit(not (summary and int(summary[2]) > 0 and summary[1] == summary[2]))
PY
}
capture /tmp/wp-ok last
all_proved /tmp/wp-ok
capture /tmp/wp-bad wrong
if all_proved /tmp/wp-bad; then exit 1; fi
grep -Eq 'Proved goals:|Goal .* (Failed|Unknown|Unproved)' /tmp/wp-bad
