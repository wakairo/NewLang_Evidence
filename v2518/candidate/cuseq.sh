R=/home/user/cs; cd $R/src/cu; . /dev/null
P="163:wc:6a850b9 187:unexpand:4ade9cf 71:fold:e7d10e5 307:factor:36d1a19"
[ -f Makefile.o ] || cp Makefile Makefile.o; cp Makefile.o Makefile
TS="tests/wc/wc-sjis.sh tests/wc/wc.pl tests/wc/wc-nbsp.sh tests/wc/wc-files0.sh tests/wc/wc-files0-from.pl tests/wc/wc-parallel.sh tests/wc/wc-total.sh tests/unexpand/mb.sh tests/unexpand/unexpand.pl tests/unexpand/bounded-memory.sh tests/fold/fold-characters.sh tests/fold/fold.pl tests/fold/fold-nbsp.sh tests/fold/fold-spaces.sh tests/fold/fold-zero-width.sh tests/fold/multiple-files.sh tests/factor/factor.pl"
for p in $P; do IFS=: read n f c <<< $p; git -C ../cug show $c:src/$f.c > $R/sw/$n.orig.c; python3 $R/apply.py $n < $R/sw/$n.orig.c > $R/sw/$n.pank.c || echo APPLY $n; done
for t in tests/wc/wc-sjis.sh:6a850b9 tests/unexpand/mb.sh:4ade9cf tests/fold/fold-characters.sh:e7d10e5 tests/factor/factor.pl:36d1a19; do git -C ../cug show ${t#*:}:${t%:*} > ${t%:*}; chmod +x ${t%:*}; done
for step in ${STEPS:-bad orig1 pank orig2}; do for k in b s; do
  cp Makefile.o Makefile; rm -f src/c[0-9]*.[cho]
  for p in $P; do IFS=: read n f c <<< $p
    if [ $step = bad ]; then git -C ../cug show $c^:src/$f.c > src/$f.c; else cp $R/sw/$n.${step%[12]}.c src/$f.c; fi
    rm -f src/$f src/$f.o; [ $step = pank ] && { cp $R/lib/c$n.[ch] src/; mv src/c$n.c src/c$n.inc.c; printf "#include <config.h>\n#include \"c$n.inc.c\"\n" > src/c$n.c; sed -i -E "s#^((am_)?src_${f}_OBJECTS = src/$f\.\\$\(OBJEXT\))#\1 src/c$n.\$(OBJEXT)#" Makefile; }; done
  [ $k = s ] && F="-O1 -g -fsanitize=address,undefined" || F="-O2 -g -Wall -Wextra"
  make -o Makefile src/wc src/unexpand src/fold src/factor CFLAGS="$F" > /tmp/cu.$step.$k 2>&1 || { echo "$step $k BUILD FAIL"; grep error /tmp/cu.$step.$k | head -5; continue; }
  w=$(grep -c "warning:" /tmp/cu.$step.$k)
  mkdir -p /tmp/tcu; r=; for t in $TS; do case $t in *.pl) C="perl -w -I$PWD/tests -MCuSkip -MCoreutils -MCuTmpdir=$t";; *) C=bash;; esac
    (ASAN_OPTIONS=detect_leaks=0 srcdir=$PWD built_programs=" wc printf ls fold unexpand factor " CONFIG_HEADER=$PWD/lib/config.h PERL=perl VERSION=9.11 PACKAGE_VERSION=9.11 LOCALE_FR_UTF8=C.UTF-8 LC_ALL=C PATH=$PWD/src:$PATH timeout 60 $C ./$t > /tmp/tcu/$(basename $t).$step.$k 2>&1 9>&2); r="$r $?"; done
  echo "$step $k 警告$w 終了コード$r | .text $(for f in wc unexpand fold factor; do objcopy -O binary --only-section=.text src/$f /dev/stdout | md5sum | cut -c1-6; done | tr '\n' ' ')"
done; done; cp Makefile.o Makefile
