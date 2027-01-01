#!/bin/sh
# check.sh NEWLANGC : 各ファイルを検査し、受理か、最初の診断を出す
cd "$(dirname "$0")"
for f in [0-9]*.nl; do printf '%-46s ' "$f"; "$1" --check "$f" >/dev/null 2>&1 && echo ACCEPT || "$1" --check --errors=some "$f" 2>&1 | grep -m1 -o '\[[A-Z0-9-]*\]'; done
