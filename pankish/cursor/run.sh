#!/bin/bash
# run.sh NEWLANGC: the four forms against C, results and time.
cd "$(dirname "$0")"; H=$PWD; W=$(mktemp -d)
for f in a b c d; do $1 --emit-c-library $W/$f $f.nl $([ $f = b ] && echo --c-header $H/cursor.h) || exit 1; done
x="$W/a.c $W/b.c $W/c.c $W/d.c $(ls $W/*_extern.c 2>/dev/null)"; I="-std=gnu17 -w -I$W -I$H"
for f in a b c d; do printf '#include "%s.c"\n' $f > $W/${f}_u.c; [ -f $W/${f}_extern.c ] && printf '#include "%s_extern.c"\n' $f >> $W/${f}_u.c; done
u="$W/a_u.c $W/b_u.c $W/c_u.c $W/d_u.c"
gcc-14 $I -g -O1 -fsanitize=address,undefined job.c $u -o $W/s && $W/s | sed 's/^/gcc san | /' | head -1
for cc in gcc-14 clang; do $cc $I -O3 job.c $u -o $W/r && $W/r | sed "s/^/$cc | /"; done; rm -rf $W
