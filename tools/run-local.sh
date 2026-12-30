#!/bin/bash
set -euo pipefail
export LC_ALL=C
ulimit -c 0
pids=()
for stage in parent direct integration direct-san integration-san; do
    (
        options=()
        side=head
        revision=$stage
        case "$stage" in
            parent) side=base ;;
            *-san) revision=${stage%-san}; options=(--san) ;;
        esac
        until test -x "build-$revision/newlangc"; do sleep 1; done
        python3 -B evidence/tools/verify.py "build-$revision/newlangc" evidence/groups "$side" evidence/tools/trace.c "measurements/$stage" "${options[@]}" >"measurements/$stage.console" 2>&1
    ) &
    pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
