#!/bin/bash
# usage: try.sh dir  -- quick main run while authoring
for f in $1/*.nl; do b=$(basename $f .nl); s=$(date +%s.%N)
 if timeout 120 /home/user/build-main/newlangc --emit-c17-to /tmp/$b.c $f >/tmp/$b.out 2>&1; then
  if gcc-14 -std=c17 -O1 -w -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -o /tmp/$b.exe /tmp/$b.c /home/user/r17/repo/tools/count.c >/tmp/$b.cc 2>&1; then r=$(/tmp/$b.exe 2>&1|tail -1; echo "rc=${PIPESTATUS[0]}"); else r="CC FAIL $(head -2 /tmp/$b.cc)"; fi
 else r="REJ rc=$? $(head -c 330 /tmp/$b.out)"; fi
 printf '%s %.2fs %s\n' $b $(echo "$(date +%s.%N)-$s"|bc) "$(echo $r)"; done
