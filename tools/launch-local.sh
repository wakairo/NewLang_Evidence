#!/bin/bash
set -eu
pids=()
while read -r group parent; do
    for kind in base head san; do
        revision=$group
        if test "$kind" = base; then revision=$parent; fi
        bash run-local.sh "$group" "$revision" "$kind" &
        pids+=("$!")
    done
done <<'EOF'
if-owner if-base
formal if-owner
loop formal
integrated base
EOF
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
