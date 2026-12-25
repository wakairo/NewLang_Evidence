#!/bin/bash
# 外へ何も送らずに、run.py を偽のサーバーで通す。./test_run.sh > test_run.txt
cd "$(dirname "$0")"; d=$(mktemp -d); p=8950; export PANK_PILOT_KEY=sk-secret-test-key
serve() { p=$((p+1)); : > $d/log; python3 fake_server.py $p $1 $d/log & s=$!; sleep 1; export PILOT_TEST_SERVER=http://127.0.0.1:$p; }
drop() { kill $s; wait $s 2>/dev/null; }
clean() { tee -a $d/screen | sed -E "s#$d#OUT#g; /UTC　処理中/d"; }
run() { python3 run.py "$@" 2>&1 | clean; }
for m in good fence bad_json refusal cut other_model auth credit; do serve $m; echo "== probe：$m"; run probe --out $d/$m | sed 1d; drop; done
for m in other_model credit big; do serve $m; echo "== pilot：$m"; mkdir -p $d/p$m; cp $d/good/probe.json $d/p$m/; run pilot --out $d/p$m; echo "出したまとまり：$(grep -c '"path": "/v1/messages/batches"' $d/log)"; drop; done
echo "== 返事を受け取れなかった時、2重に出さないか"; serve lost; mkdir -p $d/lost; cp $d/good/probe.json $d/lost/; run pilot --out $d/lost; run pilot --out $d/lost; echo "出したまとまり：$(grep -c '"path": "/v1/messages/batches"' $d/log)"; drop
echo "== 待つ間に止めて、続きから"; serve slow; mkdir -p $d/stop; cp $d/good/probe.json $d/stop/; timeout -s INT 1.5 python3 run.py pilot --out $d/stop 2>&1 | clean; run pilot --out $d/stop; echo "出したまとまり：$(grep -c '"path": "/v1/messages/batches"' $d/log)"; drop
echo "== 54回（1つ目のまとまりで、拒否1、errored 2、expired 1）"; serve flaky; mkdir -p $d/all; cp $d/good/probe.json $d/all/
run pilot --out $d/all; run score --out $d/all | tail -1; run pilot --out $d/all; run score --out $d/all
echo "記録の数：$(ls $d/all/runs | wc -l)　渡すファイルの中身：$(tar tzf $d/all-result.tar.gz | sed 's#runs/.*#runs/#' | sort | uniq -c | tr -s ' \n' ' ')"
python3 - "$d/log" <<'P'
import hashlib, json, sys
want = {x.split("  ")[0] for x in open("PROMPTS.sha256")}
rows = [json.loads(l) for l in open(sys.argv[1])]
sent = [r["params"] for x in rows if x["path"].endswith("batches") for r in x["body"]["requests"]]
print("出した回数：", len(sent), "　送った文が、固定した文と同じか：", len({hashlib.sha256(s["messages"][0]["content"].encode()).hexdigest() for s in sent} & want), "／18")
print("1回ごとの項目：", {tuple(s) for s in sent}, "　設定：", {json.dumps({k: v for k, v in s.items() if k not in ("system", "messages")}) for s in sent})
print("送ったヘッダー：", {tuple(x["headers"]) for x in rows})
P
drop; echo "鍵が、画面、記録、渡すファイルに残った数：$( (cat $d/screen; for t in $d/*.tar.gz; do tar xzOf $t; done; find $d -type f ! -name '*.gz' -exec cat {} +) | grep -c "$PANK_PILOT_KEY")"; rm -r $d
