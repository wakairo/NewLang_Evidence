#!/bin/bash
# usage: cu_case.sh COREUTILS_TREE CASEDIR PROG TEST.sh   (CASEDIR has PROG.{bad,fixed,pank}.c)
# Swap one source file, rebuild PROG with ASan+UBSan or -O2, and run the upstream test.
T=$1; D=$(cd "$2" && pwd); P=$3; S=$(cd "$(dirname "$4")" && pwd)/$(basename "$4")
RUN=bash; case $S in *.pl) RUN="perl -w -I$T/tests -MCuSkip -MCoreutils -MCuTmpdir=$P";; esac
W=$(mktemp -d); OBJ=$(cd $T && make -n src/$P V=1 -W src/$P.c 2>/dev/null | grep -E -- "-o src/$P( |$)" | tail -1 | grep -oE '(-o src/'$P' ).*' | sed "s/-o src\/$P //;s/src\/$P\.o//")
for v in bad fixed pank ${EXTRA}; do for m in O2 san; do
  [ $m = san ] && F="-O1 -g -fsanitize=address,undefined" || F="-O2 -g"
  mkdir -p $W/$v-$m/src
  (cd $T && gcc-14 -std=gnu23 -I$D -I. -Ilib -Isrc $F -Wall -Wextra -o $W/$v-$m/src/$P $D/$P.$v.c $OBJ) 2>$D/warn.$v.$m || { echo "$v $m BUILD FAIL"; head -5 $D/warn.$v.$m; continue; }
  mkdir -p $W/$v-$m/run
  (cd $W/$v-$m && for x in $T/src/*; do [ -x $x ] && [ -f $x ] && [ ! -e src/$(basename $x) ] && ln -s $x src/; done
   cd $W/$v-$m && srcdir=$T built_programs=" wc printf ls fold unexpand factor " CONFIG_HEADER=$T/lib/config.h PERL=perl VERSION=9.11 PACKAGE_VERSION=9.11 LOCALE_FR_UTF8=fr_FR.UTF-8 LC_ALL=C PATH=$PWD/src:$PATH $RUN $S >$D/log.$v.$m 2>&1 9>&2; echo "$v $m exit=$? $(grep -m1 -oE 'ERROR: AddressSanitizer: [a-z-]+|runtime error: .*|Segmentation fault' $D/log.$v.$m)")
done; done; rm -rf $W
