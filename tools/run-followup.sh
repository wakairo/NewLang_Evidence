#!/bin/bash
set -euo pipefail
export LC_ALL=C
ulimit -c 0
pids=()
while read -r group parent; do
    mkdir -p "followup/$group"
    for kind in base head san; do
        revision=$group
        side=head
        options=()
        case "$kind" in
            base) revision=$parent; side=base ;;
            san) options=(--san) ;;
        esac
        (
          until test -x "build-$revision/newlangc"; do sleep 1; done
          python3 -B evidence/tools/verify.py "build-$revision/newlangc" "evidence/followup/$group" "$side" evidence/tools/trace.c "followup/$group/$kind" "${options[@]}" >"followup/$group/$kind.console" 2>&1
        ) &
        pids+=("$!")
    done
done <<'EOF'
formal if-owner
loop formal
integrated base
EOF
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
