#!/bin/bash
# 外へ何も送らずに、run_luna.py を偽のサーバーで通す。./test_run_luna.sh > test_run_luna.txt
cd "$(dirname "$0")"; d=$(mktemp -d); export PANK_PILOT_OPENAI_KEY=sk-secret-test-key PILOT_TEST_SERVER=http://127.0.0.1:8971
python3 fake_server.py 8971 ogood $d/log & s=$!; sleep 1
for c in check probe pilot score; do echo "== $c"; python3 run_luna.py $c --out $d/luna 2>&1 | grep -v '^  \[' | sed -E "s#$d#OUT#g; s/　[0-9.]+秒//"; done | tee $d/screen
kill $s; wait $s 2>/dev/null
python3 - "$d/log" <<'P'
import hashlib, json, sys
want = {x.split("  ")[0] for x in open("PROMPTS.sha256")}
rows = [json.loads(l)["body"] for l in open(sys.argv[1])]
h = lambda t: hashlib.sha256(t.encode()).hexdigest()
print("届いた回数：", len(rows), "　固定した文と同じ：", len({h(x["input"]) for x in rows} & want), "／18　設定：", {json.dumps({k: v for k, v in x.items() if k not in ("instructions", "input")}) for x in rows})
P
echo "鍵が残った数：$( (cat $d/screen; tar xzOf $d/luna-result.tar.gz; find $d -type f ! -name '*.gz' -exec cat {} +) | grep -c "$PANK_PILOT_OPENAI_KEY")"; rm -r "$d"
