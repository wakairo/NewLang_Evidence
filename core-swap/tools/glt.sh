#!/bin/bash
cd /home/user/w
ninja -C glib-s glib/tests/utf8-private glib/tests/gvariant glib/tests/gdatetime >/tmp/gs.log 2>&1; tail -1 /tmp/gs.log
for c in "53 gvarianttypeinfo gvariant /gvariant/serialiser/unit-tuple" "109 gtimezone gdatetime /GDateTime" "133 gutf8 utf8-private /utf8"; do set -- $c
 cp glib/glib/$2.c /tmp/keep$2.c
 for v in bad fixed pank pankbad; do [ -f swap/$1/$v.c ] || continue; cp swap/$1/$v.c glib/glib/$2.c
  for k in b s; do ninja -C glib-$k glib/tests/$3 >/tmp/gb 2>&1 || { echo "$1 $v $k BUILD FAIL"; grep error /tmp/gb | head; continue; }
   G_TEST_SRCDIR=glib/glib/tests G_TEST_BUILDDIR=glib-$k/glib/tests ASAN_OPTIONS=detect_leaks=0 glib-$k/glib/tests/$3 -p $4 > swap/$1/log.$v.$k 2>&1; r=$?
   echo "$1 $v $k exit=$r $(grep -cE '^ok' swap/$1/log.$v.$k)ok $(grep -hE 'not ok|runtime error|ERROR:' swap/$1/log.$v.$k | head -2 | cut -c1-170 | tr '\n' ';')"; done; done
 cp /tmp/keep$2.c glib/glib/$2.c; done
