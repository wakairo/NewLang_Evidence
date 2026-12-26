#!/bin/bash
# next.sh PREV NEXT COMMIT: copy the versions and give C0 upstream's own diff
set -e; cd "$(dirname "$0")"; mkdir "$2"; cp -r $1/c0 $1/c1 $2/
git -C ../up diff $3^ $3 -- picohttpparser.c picohttpparser.h > $2/up.diff; (cd $2/c0 && patch -p1 -s < ../up.diff && rm -f *.orig)
date -u +%FT%TZ > $2/start; cat $2/start; git -C ../up log -1 --format='%h %an%n%B' $3; cat $2/up.diff
