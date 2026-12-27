#!/bin/bash
# bash setup.sh ROOT：作者2人の作業場所を作る。記録は ROOT/log/ に残る
set -e
H=$(cd "$(dirname "$0")/.." && pwd); R=$1; mkdir -p $R/log
for L in c pank; do
  D=$R/$L; mkdir -p $D/out $D/tmp
  cp $H/base/run.h $H/GUARANTEES.md $H/changes/REQUIREMENTS-*.md $D
  if [ $L = c ]; then F=shelf.c; else F=shelf.nl; cp $H/../b/GUIDE.md $H/../b/SPEC.md $D; fi
  cp $H/base/$F $D
  cat > $D/gate <<X
#!/bin/bash
cd $D; PATH=/usr/bin:\$PATH LOG=$R/log/$L.jsonl python3 $H/tools/gate.py $F "\$1"
X
  cat > $D/log <<X
#!/bin/bash
[ $L = c ] && eval \$(opam env --switch=fc 2>/dev/null)
exec python3 $H/tools/run.py $R/log/$L.jsonl $D/$F "\$@"
X
  cat > $D/step <<X
#!/bin/bash
cd $D; case "\$1" in base|end);; alpha) cp $H/changes/ALPHA.md .;; beta) cp $H/changes/BETA.md .;; *) echo "base, alpha, beta or end"; exit 1;; esac
python3 -c "import json,time,sys;print(json.dumps({'at':time.time(),'tool':'step','name':sys.argv[1],'src':open('$F').read()}))" "\$1" >> $R/log/$L.jsonl; date -u +%H:%M:%S
case "\$1" in alpha|beta) echo "The change is in \$(echo \$1 | tr a-z A-Z).md";; esac
X
done
cat > $R/c/prove <<X
#!/bin/bash
cd $R/c; exec ./log frama-c -machdep gcc_x86_64 -cpp-extra-args=-I. -wp -wp-rte -wp-prover alt-ergo,z3,cvc5 -wp-timeout 10 -wp-par 2 "\$@" shelf.c
X
cat > $R/pank/check <<X
#!/bin/bash
cd $R/pank; exec ./log ${PANK:-/tmp/pank-m19} --errors=some --emit-c-library port shelf.nl
X
chmod +x $R/*/{gate,log,step} $R/c/prove $R/pank/check
