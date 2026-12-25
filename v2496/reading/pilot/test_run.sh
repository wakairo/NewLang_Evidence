#!/bin/bash
# 外へ何も送らずに、run.py を偽のサーバーで通す。./test_run.sh > test_run.txt
cd "$(dirname "$0")"; d=$(mktemp -d); p=8950
serve() { p=$((p+1)); python3 fake_server.py $p $1 $d/log & s=$!; sleep 1; export PILOT_TEST_SERVER=http://127.0.0.1:$p; }
drop() { kill $s; wait $s 2>/dev/null; }
clean() { sed -E "s#$d#OUT#g; s/ [0-9.]+秒/ 秒/; s/　[0-9.]+秒/　秒/"; }
for m in good fence bad_json refusal cut limit auth other_model; do serve $m; echo "== $m"; python3 run.py probe --out $d/$m 2>&1 | sed 1d | clean; drop; done
echo "== 54回（途中で上限が1回、拒否が1回）"; serve flaky; python3 run.py probe --out $d/all | sed 1d | clean
python3 run.py pilot --out $d/all 2>&1 | clean | tail -2; python3 run.py score --out $d/all | tail -1
python3 run.py pilot --out $d/all 2>&1 | clean | sed -n '1p;$p'; python3 run.py score --out $d/all | clean
echo "記録の数：$(ls $d/all/runs | wc -l)　サーバーに届いた回数：$(wc -l < $d/log)"
echo "送った文が、固定した文と同じか：$(python3 - "$d/log" <<'P'
import hashlib, json, sys
want = {x.split("  ")[0] for x in open("PROMPTS.sha256")}
seen = {hashlib.sha256(json.loads(l)["body"]["messages"][0]["content"].encode()).hexdigest() for l in open(sys.argv[1]) if isinstance(json.loads(l)["body"]["messages"][0]["content"], str)}
print(len(seen & want), "／18")
P
)"; drop; rm -r $d
