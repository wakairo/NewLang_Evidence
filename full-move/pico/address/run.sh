#!/bin/bash
# run.sh NEWLANGC: each small example, and what the compiler says about it.
cd "$(dirname "$0")"; for f in p/*.nl; do e=$("$1" --check $f 2>&1) && e=ACCEPTED; echo "$(head -1 $f | cut -c4-) | $(head -1 <<< "$e" | sed 's/^[^ ]* //' | cut -c1-150)"; done
