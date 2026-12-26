#!/bin/bash
# mut.sh DIR TESTREV 'old' 'new' : one fault in C1; which check sees it
D=$1; W=$(mktemp -d); cp -r $D/c0 $D/c1 $W/; python3 -I - "$W/c1/picohttpparser.c" "$3" "$4" <<'P'
import sys
p,a,b=sys.argv[1:]; s=open(p).read(); assert a in s,a; open(p,'w').write(s.replace(a,b,1))
P
T=$(sed 's/for cc in gcc-14 clang-18; do for o in .*; do/for cc in gcc-14; do for o in "-O2"; do/' try.sh > try1.sh; bash try1.sh $W $2 20000 2>&1)
echo "$(grep -q 'UPSTREAM\|COMPILER' <<<"$T" && echo -n 'upstream/compiler sees; '; grep -q 'DIFFERENT.*step' <<<"$T" && echo -n 'four sees; '; grep -q 'DIFFERENT body' <<<"$T" && echo -n 'long sees; ') <= $4"; rm -rf $W
