#!/bin/bash
# speed.sh NEWLANGC [VERSION...]: time at -O3 to the original without SSE4.2.
cd "$(dirname "$0")"; H=$PWD; N=$1; shift; W=$(mktemp -d)
# The original with an ordinary loop in place of the eight steps by hand (K8).
python3 - "$W/plain.c" "$W/compared.c" <<'P'
import re, sys
s = open('upstream/picohttpparser.c').read()
a = s.index('    /* find non-printable char within the next 8 bytes'); b = s.index('#endif\n    for (;; ++buf) {', a)
open(sys.argv[1], 'w').write(s[:a] + s[b:])
# And with comparisons in place of the table (K6), as in p1.nl.
q = s[:a] + s[b:]
q = q.replace('!token_char_map[(unsigned char)*buf]', '!is_token_char((unsigned char)*buf)').replace('static const char *findchar_fast', '''static int is_token_char(unsigned char c)
{
    return (c >= 97 && c <= 122) || (c >= 65 && c <= 90) || (c >= 48 && c <= 57) || c == 45 || c == 33 || (c >= 35 && c <= 39) || c == 42 || c == 43 || c == 46 || (c >= 94 && c <= 96) || c == 124 || c == 126;
}
static const char *findchar_fast''', 1)
open(sys.argv[2], 'w').write(q)
P
for cc in gcc-14 clang; do F="-std=gnu17 -O3 -w -I$H/upstream -I$H"
run() { echo "$cc | $1$($W/s)"; }
$cc $F speed.c original.c upstream/picohttpparser.c -o $W/s && run "C0 again"
$cc $F -c original.c -o $W/o.o; $cc $F -msse4.2 speed.c $W/o.o -c -o /dev/null 2>/dev/null
$cc $F -msse4.2 -c upstream/picohttpparser.c -o $W/sse.o && $cc $F speed.c $W/o.o $W/sse.o -o $W/s && run "C0 with SSE4.2"
$cc $F speed.c original.c $W/plain.c -o $W/s && run "C0 without the eight steps by hand"
$cc $F speed.c original.c $W/compared.c -o $W/s && run "C0 without the eight steps, comparisons for the table"
for v in ${@:-p1}; do for m in check assume; do mkdir -p $W/$v$m
$N --contracts=$m --emit-c-library $W/$v$m/pank $v.nl --c-header $H/phr_out.h || exit 1
printf '#include "%s/entry_%s.c"\n#include "pank.c"\n#include "pank_extern.c"\n' $H $v > $W/$v$m/lib.c
$cc $F -I$W/$v$m speed.c original.c $W/$v$m/lib.c -o $W/s && run "$v $m"
# Not ways to use it, but to see causes: the entry tests nothing of what C gives it
# (nearly the core alone); every call inside is inlined.
mkdir -p $W/i; cp $W/$v$m/* $W/i
python3 - $W/i/pank.c <<'P'
import re, sys
s = open(sys.argv[1]).read()
s, n = re.subn(r'\n +if \((?:[^;{}]|\n)*?\)\n +nl_refuse\([^;]*;', '', s)
assert n > 5
open(sys.argv[1], 'w').write(s)
P
$cc $F -I$W/i speed.c original.c $W/i/lib.c -o $W/s && run "$v $m, no tests at the entry"
cp $W/$v$m/* $W/i
sed -i -E 's/^static (int32_t|uint8_t|_Bool|void|size_t|nl_type_[0-9]+) nl_fn/static inline __attribute__((always_inline)) \1 nl_fn/' $W/i/pank.c
$cc $F -I$W/i speed.c original.c $W/i/lib.c -o $W/s && run "$v $m, every call inlined"; done; done; done; rm -rf $W
