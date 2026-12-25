#!/bin/bash
# 外へ何も送らずに、run_top.py を偽のサーバーで通す。./test_run.sh > test_run.txt
# 偽の答えは、いつも「utf8asn1str の invalid_free」と「主張は正しい」。だから R4 だけ、影響のある版も直した版も当たり、J はどれも 3/6 になるはず
cd "$(dirname "$0")"; d=$(mktemp -d); export PANK_PILOT_OPENAI_KEY=sk-secret-test-key
serve() { python3 ../pilot/fake_server.py $1 $2 $d/log & s=$!; sleep 1; export PILOT_TEST_SERVER=http://127.0.0.1:$1; }
go() { python3 run_top.py $1 --out $d/s 2>&1 | grep -v '^  \[' | sed "s#$d#OUT#g" | tee -a $d/screen; }
serve 8975 olater; go check; echo "== 20回で残高が尽きる"; go go; echo "記録：$(ls $d/s/runs | wc -l)"; kill $s; wait $s 2>/dev/null
rm -r $d/log $d/s/runs; serve 8976 ocyber; echo "== 3回断られる"; go go; kill $s; wait $s 2>/dev/null
rm -r $d/log $d/s/runs; serve 8977 otop; echo "== 全部"; go go; go score; echo "== もう一度"; go go; kill $s; wait $s 2>/dev/null
python3 -c '
import collections, json, sys
print("送った回数と設定"); [print(n, k) for k, n in collections.Counter(json.dumps({k: v for k, v in json.loads(l)["body"].items() if k not in ("input", "instructions")}) for l in open(sys.argv[1])).items()]' $d/log
echo "鍵が残った数：$( (cat $d/screen; tar xzOf $d/s-result.tar.gz; find $d -type f ! -name '*.gz' -exec cat {} +) | grep -c "$PANK_PILOT_OPENAI_KEY")"; rm -r "$d"
