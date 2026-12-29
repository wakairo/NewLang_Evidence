"""run.py を、偽のサーバーと本物の箱で、練習用の題材1枚を3回流して最後まで通す。外へは何も送らない。
  1回目 1度断られてから通す　2回目 骨組みを先に通し、後で全部を書く　3回目 通らないまま道具を使い切る　続けて、もう1度流しても何も送らない"""
import http.server, importlib.util, json, os, pathlib, shutil, sys, tempfile, threading
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "../b"))
from variant import variant
good = variant((HERE / "../b/cards/shelf/good/shelf.nl").read_text(), 0)
bad, small = good + "\nfn z(n: usize) -> usize { n + usize(1) }\n", """export(c) fn run(nonnull in: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> i32 {
    store(used, usize(0));
    i32(1)
}
"""
w = lambda t: ("write", {"file": "port.nl", "text": t})
PLAY = [[("read", {"file": "../../../etc/passwd", "first": 1, "count": 5}), ("search", {"pattern": "HeapArray", "file": "GUIDE.md"}), w(bad), ("check", {}), w(good), ("check", {})],
        [w(small), ("try", {"input": [{"hex": "00", "times": 1}], "cap": 9, "fail_allocation": 0}), w(bad), ("try", {"input": [{"hex": "00", "times": 1}], "cap": 9, "fail_allocation": 0}), w(good), ("check", {})],
        [w(bad)]]
seen, lock = [], threading.Lock()


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        q = json.loads(s.rfile.read(int(s.headers["content-length"])))
        with lock:
            seen.append(q)
            if len(seen) == 2:
                s.send_response(503); s.end_headers(); return
            play = PLAY[now[0]]
        n = sum(x.get("type") == "function_call_output" for x in q["input"])
        out = [{"type": "reasoning", "id": "r", "encrypted_content": "x"}]
        out.append({"type": "function_call", "call_id": f"c{n}", "name": play[n][0], "arguments": json.dumps(play[n][1])} if n < len(play) else {"type": "message", "content": [{"type": "output_text", "text": "done"}]})
        r = json.dumps({"model": q["model"], "status": "completed", "output": out, "usage": {"input_tokens": 1000, "output_tokens": 100}}).encode()
        s.send_response(200); s.send_header("content-length", str(len(r))); s.end_headers(); s.wfile.write(r)

    def log_message(s, *a):
        pass


now = [0]
v = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=v.serve_forever, daemon=True).start()
os.environ |= {"CHANGE_TEST_SERVER": f"http://127.0.0.1:{v.server_port}", "PANK_PILOT_OPENAI_KEY": "test-key"}
spec = importlib.util.spec_from_file_location("run_d", HERE / "run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
run.b.IMAGE = os.environ.get("PANK_D_TEST_IMAGE", run.b.IMAGE)
run.b.GATE_SECONDS, run.WIDTH = 5, 1
x, ok = pathlib.Path(tempfile.mkdtemp()), True
(x / "cards").mkdir()
shutil.copytree(HERE / "../b/cards/shelf", x / "cards/shelf")
(x / "cards/draw.txt").write_text("shelf\n")
sys.argv = ["run.py", "d", "--cards", str(x / "cards"), "--out", str(x / "out"), "--ledger", str(x / "ledger.jsonl")]
real = run.one


def one(c, k, *a):
    now[0] = k - 1
    run.b.AUTHOR["calls"] = 6 if k == 3 else 60
    return real(c, k, *a)


run.one = one


def say(good, text):
    global ok
    ok &= bool(good)
    print("よし" if good else "だめ", text)


say(not run.main(), "3本を最後まで流せる")
r = [json.loads((x / f"out/shelf.{k}.json").read_text()) for k in (1, 2, 3)]
say([run.judge(q) for q in r] == [2, 3, None], "何回目の検査で通ったかを、正しく数える（骨組みは数えない）")
say([q["grade"]["pass"] for q in r] == [True, True, False], "隠した試験の結果が残る")
say(all("USIZE-ADDITION-PRECISION" in c["codes"] for q in r for c in q["compiles"] if c["refused"]), "断られた理由が残る")
said = json.dumps([q["input"] for q in seen], ensure_ascii=False)
say("no such file" in said, "外のファイルは読めない")
say(not any(t in said for t in ("by_name", "test-key", "shelf.nl", "cards/")), "隠した試験、鍵、題材の名前を渡さない")
n = len(seen)
say(not run.main() and len(seen) == n, "もう1度流しても、終わった物は流さない")
L = run.wallet.read(x / "ledger.jsonl")
say(abs(sum(e["usd"] for e in L.values() if e["state"] == "返事あり") - sum(q["cost"] for q in r)) < 1e-9 and {e["stage"] for e in L.values()} == {"D"}, "帳面の額と、結果の額が合う")
say(all(b"test-key" not in p.read_bytes() for p in x.rglob("*") if p.is_file()), "鍵がファイルに無い")
# Cの対照：1回目は正しい版、2回目は動くが答えが違う版、3回目は組み立たない版
C = variant((HERE / "../b/cards/shelf/good/shelf.c").read_text(), 0)
u = lambda t: [("write", {"file": "unit.c", "text": t}), ("write", {"file": "port.nl", "text": "x"}), ("check", {})]
T = lambda h, n=1: ("try", {"input": [{"hex": h, "times": n}], "cap": 9, "fail_allocation": 0})
PLAY[:] = [u(C)[:2] + [T("0g"), T("00", 1 << 40), T("00")] + u(C)[2:], u('#include "run.h"\n#include <stdint.h>\nint32_t run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used) { (void)in; (void)n; (void)out; (void)cap; *used = 0; return 1; }\n'), u("int x")]
sys.argv = ["run.py", "c", "--cards", str(x / "cards"), "--out", str(x / "out-c"), "--ledger", str(x / "ledger.jsonl")]
say(not run.main(), "Cの3本を最後まで流せる")
q = [json.loads((x / f"out-c/shelf.{k}.json").read_text()) for k in (1, 2, 3)]
say([(g["grade"]["built"], g["grade"]["pass"]) for g in q] == [(True, True), (True, False), (False, False)], "Cの結果を正しく分ける")
said = json.dumps([m["input"] for m in seen], ensure_ascii=False)
say("cannot be read" in said and "too long" in said and "returned " in said, "読めない試しの入力は、AIに返して続ける（全体を止めない）")
say(all(set(g["files"]) == {"unit.c"} for g in q), "CではPankのファイルを書けない")
n = len(seen)
print(f"\n{'全部よし。' if ok else 'だめな所があります。本番は流さずに、この画面を見せてください。'} 呼出し {n}回は、全部この中の偽のサーバーへ。外へは何も送っていません。")
sys.exit(not ok)
