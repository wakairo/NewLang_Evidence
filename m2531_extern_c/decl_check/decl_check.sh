#!/bin/sh
# usage: sh decl_check.sh   (in this directory; needs gcc-14 and clang)
# cases.txt: description <TAB> C text that a generated wrapper would contain
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cp prod.h "$T"; cp pre_gcc.h pre_clang.h "$T"
while IFS="$(printf '\t')" read -r name text; do
  for cc in gcc-14 clang; do
    case $cc in clang) p=pre_clang.h;; *) p=pre_gcc.h;; esac
    printf '#include "%s"\n%s\n' "$p" "$text" > "$T/x.c"
    if $cc -std=gnu17 -O2 -c "$T/x.c" -o "$T/x.o" 2>/dev/null; then r=ok; else r=STOP; fi
    printf '%s %s\t' "$cc" "$r"
  done
  printf '%s\n' "$name"
done < cases.txt
