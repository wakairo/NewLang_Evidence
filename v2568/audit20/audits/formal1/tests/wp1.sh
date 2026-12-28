#!/bin/bash
# Proves level 1 (LEVEL1.md) of ./shelf.c. Prints one line per check: ok, or the open goals.
# Exit status 0 only if everything is ok.
eval "$(opam env --switch=fc 2>/dev/null)"
[ -f shelf.c ] && [ -f run.h ] || { echo "run it where shelf.c and run.h are"; exit 1; }
t=$(mktemp -d) || exit 1; trap 'rm -rf "$t"' EXIT
bad=0
line() { if [ -z "$2" ]; then echo "$1: ok"; else bad=1; echo "$1: OPEN"; echo "$2" | sed 's/^/    /'; fi; }

# 1. Frama-C writes the run-time checks into the program. The checks for unsigned wrap and lost high
# bits become `check`: proved like `assert`, but never assumed afterwards. That matters because three of
# them are false on purpose (the comments "wanted" in shelf.c); exactly these three texts are taken out.
frama-c -machdep gcc_x86_64 -cpp-extra-args=-I. -rte -warn-unsigned-overflow -warn-unsigned-downcast \
  -warn-signed-downcast -no-warn-unaligned-pointer shelf.c -print -ocode "$t/x.c" >"$t/rte.log" 2>&1 ||
  { cat "$t/rte.log"; echo "WP: OPEN, Frama-C cannot read shelf.c"; exit 1; }
perl -0pi -e '
  s/assert(\s+rte:\s+unsigned_)/check$1/g;
  my $max = qr/\s*18446744073709551615;\s*\*\//;
  s/\/\*@\s*check\s+rte:\s+unsigned_overflow:\s*h \* 33 ≤$max//;
  s/\/\*@\s*check\s+rte:\s+unsigned_overflow:\s*\(size_t\)\(h \* 33\) \+ \(size_t\)\*\(at \+ i\) ≤$max//;
  s/\/\*@\s*check\s+rte:\s+unsigned_downcast:\s*\(size_t\)\(v >> \(int\)\(8 \* \(int\)\(\(int\)\(size - 1\) - i\)\)\) ≤ 255;\s*\*\///;
' "$t/x.c"

# 2. WP. Not counted here: termination (not level 1), "dangling" (WP does not know it; the bytes of `in`
# are no pointers), and `freeable` (that is checks 3 and 4).
frama-c -machdep gcc_x86_64 -wp -wp-model Typed+Cast -wp-no-filter-init -wp-cache none -wp-fct $FCT \
  -wp-prop=-@terminates,-danglingness,-freeable -wp-prover alt-ergo,z3,cvc5 -wp-par 3 -wp-timeout 30 \
  "$t/x.c" >"$t/wp.log" 2>&1; status=$?
grep -E "Timeout|Unknown|Failed|Proved goals|rror" $t/wp.log
