#!/bin/bash
set -euo pipefail
export LC_ALL=C
ulimit -c 0
group=$1
revision=$2
kind=$3
area=${4:-measurements}
mkdir -p "$area/$group"
until test -x "build-$revision/newlangc"; do sleep 1; done
side=head
options=()
case "$kind" in
    base) side=base ;;
    san) options=(--san) ;;
esac
python3 -B evidence/tools/verify.py "build-$revision/newlangc" "evidence/groups/$group" "$side" evidence/tools/trace.c "$area/$group/$kind" "${options[@]}" >"$area/$group/$kind.console" 2>&1
