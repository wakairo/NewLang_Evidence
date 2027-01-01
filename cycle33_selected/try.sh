#!/bin/bash
# usage: try.sh compiler files... ; prints check rc / emit rc
N=$1; shift
for f in "$@"; do o=$(mktemp); "$N" --check $f >/dev/null 2>$o; a=$?; m=$(grep -o '\[[A-Z0-9-]*\]' $o|head -1); "$N" --emit-c17-to $o.c $f >/dev/null 2>$o; b=$?; n=$(grep -o '\[[A-Z0-9-]*\]' $o|head -1); printf '%s %s %s %s %s\n' $(basename $f) $a $b "$m" "$n"; rm -f $o*; done
