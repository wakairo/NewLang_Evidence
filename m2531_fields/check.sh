#!/bin/sh
# usage: sh check.sh          (in this directory; gcc-14 and clang) prints result.txt again
here=$(pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
while read -r l; do
  printf 'header "prod.h"\ntype state\n%s\n' "$l" > "$T/x.list"
  if ! python3 -I fields.py "$T/x.list" "$T/x.h" "$T/x.nl" >/dev/null 2>&1; then printf 'tool-STOP              %s\n' "$l"; continue; fi
  for cc in gcc-14 clang; do
    if printf '#include "%s/x.h"\n' "$T" | $cc -std=gnu17 -Wno-unused-function -I"$here" -xc -c - -o "$T/x.o" 2>/dev/null; then printf '%s ok   ' $cc; else printf '%s STOP ' $cc; fi
  done; echo "$l"
done < cases.txt
