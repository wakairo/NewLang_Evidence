#!/bin/sh
# usage: accept.sh NEWLANGC DIR : what the compiler says about each program of cases.py
for f in "$2"/*.nl; do for m in check assume; do e=$("$1" --contracts=$m "$f" 2>&1 >/dev/null | head -1); echo "$(basename "$f" .nl) $m ${e#*: }" | sed 's/ $/ OK/'; done; done
