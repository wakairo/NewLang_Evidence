#!/bin/sh
set -eu
capture() {
    file=$1
    input=$2
    prover=$3
    if frama-c -wp -wp-rte -wp-prover "$prover" "$input" \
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
prover=qed
if ! capture /tmp/wp-ok /calibration/bounds.c "$prover" || ! all_proved /tmp/wp-ok; then
    export WHY3CONFIG=/tmp/pilot-why3.conf
    why3 config detect || :
    prover=qed,z3
    capture /tmp/wp-ok-smt /calibration/bounds.c "$prover"
    all_proved /tmp/wp-ok-smt
fi
capture /tmp/wp-bad /calibration/bounds-invalid.c "$prover"
if all_proved /tmp/wp-bad; then exit 1; fi
grep -Eq 'Proved goals:|Goal .* (Failed|Unknown|Unproved)' /tmp/wp-bad
