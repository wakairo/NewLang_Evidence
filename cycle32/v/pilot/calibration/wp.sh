#!/bin/sh
set -eu
capture() {
    file=$1
    input=$2
    if frama-c -wp -wp-rte -wp-prover qed "$input" \
        > "$file" 2>&1; then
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
capture /tmp/wp-ok /calibration/bounds.c
all_proved /tmp/wp-ok
capture /tmp/wp-bad /calibration/bounds-invalid.c
if all_proved /tmp/wp-bad; then exit 1; fi
grep -Eq 'Proved goals:|Goal .* (Failed|Unknown|Unproved)' /tmp/wp-bad
