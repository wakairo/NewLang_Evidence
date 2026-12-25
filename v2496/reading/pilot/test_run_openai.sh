#!/bin/bash
# 外へ何も送らずに、run_openai.py を偽のサーバーで通す。./test_run_openai.sh > test_run_openai.txt
cd "$(dirname "$0")"; d=$(mktemp -d); p=8980; export PANK_PILOT_OPENAI_KEY=sk-secret-test-key
serve() { p=$((p+1)); : > $d/log; python3 fake_server.py $p $1 $d/log & s=$!; sleep 1; export PILOT_TEST_SERVER=http://127.0.0.1:$p; }
drop() { kill $s; wait $s 2>/dev/null; }
clean() { tee -a $d/screen | sed -E "s#$d#OUT#g; s/　[0-9.]+秒//"; }
run() { python3 run_openai.py "$@" 2>&1 | clean; }
for m in ogood ocredit oauth oother ocyber; do serve $m; echo "== probe：$m"; run probe --out $d/$m; drop; done
for m in ocredit ocyber oother; do serve $m; echo "== pilot：$m"; mkdir -p $d/p$m; cp $d/ogood/probe.json $d/p$m/; run pilot --out $d/p$m | grep -v '^  \['; echo "サーバーに届いた回数：$(wc -l < $d/log)"; drop; done
echo "== 20回で残高が尽き、足してから続ける"; serve olater; mkdir -p $d/l; cp $d/ogood/probe.json $d/l/; run pilot --out $d/l | grep -v '^  \['; echo "記録：$(ls $d/l/runs | wc -l)"; drop; serve ogood; run pilot --out $d/l | grep -v '^  \['; echo "記録：$(ls $d/l/runs | wc -l)　続きで届いた回数：$(wc -l < $d/log)"; drop
echo "== 54回（429が1回、拒否1、途中で切れた1）"; serve oflaky; mkdir -p $d/all; cp $d/ogood/probe.json $d/all/; run pilot --out $d/all | grep -v '答え'; run score --out $d/all | tail -9
python3 - "$d/log" <<'P'
import hashlib, json, sys
want = {x.split("  ")[0] for x in open("PROMPTS.sha256")}
rows = [json.loads(l) for l in open(sys.argv[1])]
h = lambda t: hashlib.sha256(t.encode()).hexdigest()
print("届いた回数：", len(rows), "　送った文が、固定した文と同じか：", len({h(x["body"]["input"]) for x in rows} & want), "／18　共通の指示も同じか：", {h(x["body"]["instructions"]) in want for x in rows})
print("設定：", {json.dumps({k: v for k, v in x["body"].items() if k not in ("instructions", "input")}) for x in rows})
P
drop; echo "鍵が、画面、記録、渡すファイルに残った数：$( (cat $d/screen; for t in $d/*.tar.gz; do tar xzOf $t; done; find $d -type f ! -name '*.gz' -exec cat {} +) | grep -c "$PANK_PILOT_OPENAI_KEY")"; rm -r $d
