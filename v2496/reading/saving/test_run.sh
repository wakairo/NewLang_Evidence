#!/bin/bash
# 外へ何も送らずに、run_saving.py を偽のサーバーで通す。./test_run.sh > test_run.txt
cd "$(dirname "$0")"; d=$(mktemp -d); export PANK_PILOT_OPENAI_KEY=sk-secret-test-key PILOT_TEST_SERVER=http://127.0.0.1:8973
serve() { python3 ../pilot/fake_server.py $1 $2 $d/log & s=$!; sleep 1; export PILOT_TEST_SERVER=http://127.0.0.1:$1; }
go() { python3 run_saving.py $1 --out $d/s 2>&1 | grep -v '^  \[' | sed "s#$d#OUT#g" | tee -a $d/screen; }
serve 8973 olater; go check; echo "== 20回で残高が尽きる"; go luna; echo "記録：$(ls $d/s/luna | wc -l)"; kill $s; wait $s 2>/dev/null
rm $d/log; serve 8974 ogood; echo "== 続き"; go luna; echo "届いた回数：$(wc -l < $d/log)"; go sol; go score; kill $s; wait $s 2>/dev/null
python3 -c '
import collections, json, sys
print(collections.Counter(json.dumps({k: v for k, v in json.loads(l)["body"].items() if k not in ("input", "instructions")}) for l in open(sys.argv[1])))' $d/log
echo "鍵が残った数：$( (cat $d/screen; tar xzOf $d/s-result.tar.gz; find $d -type f ! -name '*.gz' -exec cat {} +) | grep -c "$PANK_PILOT_OPENAI_KEY")"; rm -r "$d"
