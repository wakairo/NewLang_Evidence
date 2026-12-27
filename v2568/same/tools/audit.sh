#!/bin/bash
# bash audit.sh ROOT：監査役2人の作業場所を作る（作者の報告は入れない）。FACTS.md は別に置く
set -e
H=$(cd "$(dirname "$0")/.." && pwd); R=$1
for L in c pank; do
  E=c; [ $L = pank ] && E=nl; D=$R/audit-$L; mkdir -p $D/tmp
  for v in 0 1 2; do cp $R/$L/out/$v-shelf.$E $D; done
  (cd $D; diff -u 0-shelf.$E 1-shelf.$E > alpha.diff || true; diff -u 1-shelf.$E 2-shelf.$E > beta.diff || true)
  cp $H/base/run.h $H/GUARANTEES.md $H/changes/*.md $D
  [ $L = pank ] && cp $H/../b/GUIDE.md $H/../b/SPEC.md $R/pank/proof/annotate.py $R/pank/proof/stubs.h $D
  cat > $D/gate <<X
#!/bin/bash
cd $D; PATH=/usr/bin:\$PATH LOG=$R/log/audit-$L.jsonl python3 $H/tools/gate.py "\$1" "\$2"
X
  cat > $D/log <<X
#!/bin/bash
eval \$(opam env --switch=fc 2>/dev/null)
exec python3 $H/tools/run.py $R/log/audit-$L.jsonl $D/run.h "\$@"
X
  cat > $D/step <<X
#!/bin/bash
python3 -c "import json,time,sys;print(json.dumps({'at':time.time(),'tool':'step','name':sys.argv[1]}))" "\$1" >> $R/log/audit-$L.jsonl; date -u +%H:%M:%S
X
  chmod +x $D/{gate,log,step}
done
