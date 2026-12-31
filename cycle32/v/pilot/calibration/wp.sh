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
    awk '
      /Proved goals:/ {
        n = $0
        sub(/.*Proved goals:[[:space:]]*/, "", n)
        split(n, part, "/")
        compared = (part[1] + 0 == part[2] + 0 && part[2] + 0 > 0)
      }
      END {exit !compared}
    ' "$1"
}
capture /tmp/wp-ok /calibration/bounds.c
all_proved /tmp/wp-ok
capture /tmp/wp-bad /calibration/bounds-invalid.c
if all_proved /tmp/wp-bad; then exit 1; fi
grep -Eq 'Proved goals:|Goal .* (Failed|Unknown|Unproved)' /tmp/wp-bad
