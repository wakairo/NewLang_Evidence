#!/bin/bash
# gitt.sh NUM SRC TEST : swap SRC in the git tree, rebuild with gcc-14, run the upstream test
n=$1 f=$2 t=$3; cd /home/user/w
one(){ d=$1 k=$2; cp $d/$f /tmp/g$n$k.c; X=; [ $k = s ] && X="SANITIZE=address,undefined"
 for v in bad fixed pank pankbad; do [ -f swap/$n/$v.c ] || continue; cp swap/$n/$v.c $d/$f
  make -C $d -j2 CC=gcc-14 $X NO_CURL=1 NO_EXPAT=1 NO_TCLTK=1 NO_GETTEXT=1 >/tmp/mk$n$k 2>&1 || { echo "$n $v $k BUILD FAIL"; grep error /tmp/mk$n$k | head -4; continue; }
  (cd $d/t && bash $t.sh --root=/tmp/gt$n$k > /home/user/w/swap/$n/log.$v.$k 2>&1)
  echo "$n $v $k $(grep -cE '^ok' swap/$n/log.$v.$k)ok $(grep -E '^not ok' swap/$n/log.$v.$k | grep -v 'known break' | cut -c1-120 | tr '\n' ';')"; done; cp /tmp/g$n$k.c $d/$f; }
one gitp b & one gits s & wait
