"""run.py を、偽のサーバーと本物の隔離した場所で試す。外へは何も送らない。
  python3 test_run.py      3つの組それぞれで、決まった答え（読む、わざと誤る、直す、試す、終わり）を返す"""
import http.server, importlib.util, json, os, pathlib, sys, tempfile, threading
HERE = pathlib.Path(__file__).resolve().parent
B = HERE / "items/B"
text = lambda p: (B / p).read_text()
fix = ' && s < len(to)'
STEPS = {
    "c": [("search", {"pattern": "speed", "file": ""}), ("read", {"file": "../../etc/passwd", "first": 1, "count": 5}), ("write", {"file": "unit.h", "text": "x"}),
          ("write", {"file": "unit.c", "text": text("good/c.c").replace("speed < n)", "speed < left)")}), ("check", {}), ("replace", {"file": "unit.c", "old": "speed < left)", "new": "speed < n)"}), ("check", {})],
    "pank": [("read", {"file": "SPEC.md", "first": 8290, "count": 30}), ("read", {"file": "port.nl", "first": 1, "count": 99}), ("write", {"file": "port.nl", "text": text("good/port.nl").replace(fix, "")}), ("check", {}),
             ("replace", {"file": "port.nl", "old": "s < left", "new": "s < left" + fix}), ("check", {})],
    "move": [("read", {"file": "CONTRACT.md", "first": 1, "count": 99}), ("write", {"file": "port.nl", "text": text("pank/port.nl")}), ("write", {"file": "unit.c", "text": text("pank/unit.c")}), ("check", {})]}
seen, now = [], []


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers["content-length"])))
        seen.append(b)
        k, steps = sum(1 for x in b["input"] if x.get("type") == "function_call_output"), STEPS[now[0]]
        if len(seen) == 2:
            s.send_response(503); s.end_headers(); return
        out = [{"type": "reasoning", "id": "r", "encrypted_content": "x"}]
        out.append({"type": "function_call", "call_id": f"c{k}", "name": steps[k][0], "arguments": json.dumps(steps[k][1])} if k < len(steps)
                   else {"type": "message", "content": [{"type": "output_text", "text": "done"}]})
        r = json.dumps({"model": b["model"], "status": "completed", "output": out, "usage": {"input_tokens": 1000, "output_tokens": 100}}).encode()
        s.send_response(200); s.send_header("content-length", str(len(r))); s.end_headers(); s.wfile.write(r)

    def log_message(s, *a):
        pass


v = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=v.serve_forever, daemon=True).start()
os.environ |= {"CHANGE_TEST_SERVER": f"http://127.0.0.1:{v.server_port}", "PANK_PILOT_OPENAI_KEY": "test-key"}
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("run", HERE / "run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
ok = True
for arm in STEPS:
    now[:] = [arm]; seen.clear(); seen.append(0) if arm != "c" else None
    d = pathlib.Path(tempfile.mkdtemp())
    j = run.Job(arm, "B", 1)
    r = run.job(j, run.Work(j, d / "w"), run.wallet.Wallet("A", run.MODEL, d / "ledger"), threading.Event())
    said = [x for l in r["log"] for x in l.get("results", [])]
    want = {"最後の採点": r["final"]["pass"], "合図の前後で分けた費用": all(r["parts"][k]["cost"] > 0 for k in ("read", "edit", "retry")), "鍵が作業場所に無い": all(b"test-key" not in p.read_bytes() for p in d.rglob("*") if p.is_file()),
            "隠した試験や答えを見せない": not any(x in t for t in said for x in ("hidden", "上流")), "考えた跡を送り返す": any(x.get("type") == "reasoning" for x in seen[-1]["input"])}
    if arm == "c":
        want |= {"最初の提出はサニタイザーで止まる": r["first"]["stop"] == "sanitizer", "外のファイルは読めない": "no such file" in said, "unit.h は書けない": "that file cannot be changed" in said}
    if arm == "pank":
        want |= {"言語の資料の量を数える": r["docs"] > 0, "最初の提出は断られる": not r["first"]["accepted"], "断られた記録": [c["refused"] for c in r["checks"]] == [True, False], "確認の数": r["edge"]["asserts"] == 1, "入口は同じ": not r["edge"]["exports_gone"]}
    if arm == "move":
        want |= {"変更の話を見せない": not any("The change" in t for t in said), "入口が1つ増えた": len(r["edge"]["exports_new"]) == 1}
    for k, x in want.items():
        print(arm, "よし" if x else "だめ", k)
        ok &= bool(x)

# ここから、止まり方と帳面。題材は使わず、呼出しだけを試す
W, X = run.wallet, run.wallet.PRICES[run.MODEL][0]
mode = [None]
body = {"model": run.MODEL, "max_output_tokens": 1000, "input": []}


def reply(s):
    s.rfile.read(int(s.headers["content-length"])); seen.append(1)
    if mode[0] in (401, 429, 503):
        s.send_response(mode[0]); s.end_headers(); s.wfile.write(b'{"error":"insufficient_quota test-key"}' if mode[0] == 429 else b"test-key"); return
    if mode[0] == "cut":
        s.connection.close(); return
    r = json.dumps({"model": run.MODEL, "output": [], "usage": {"input_tokens": 1000, "input_tokens_details": {"cached_tokens": 600, "cache_write_tokens": 300}, "output_tokens": 100, "output_tokens_details": {"reasoning_tokens": 40}}}).encode()
    s.send_response(200); s.send_header("content-length", str(len(r))); s.end_headers(); s.wfile.write(r)


H.do_POST = reply


def call(m, path, **k):
    mode[0] = m; seen.clear(); w = W.Wallet("A", run.MODEL, path, **k)
    try:
        run.post(body, w, threading.Event(), "t"); e = ""
    except run.Stop as x:
        e = str(x)
    w.guard.close()
    return e, w.used(), len(seen)


d = pathlib.Path(tempfile.mkdtemp())
L = d / "l"
most = W.worst(run.MODEL, len(json.dumps(body)), 1000)
e, u, n = call("ok", L)
real = (100 * X[0] + 600 * X[1] + 300 * X[2] + 100 * X[3]) / 1e6
want = {"返事の額をそのまま足す": not e and abs(u - real) < 1e-12}
e, u, n = call(401, L)
want |= {"鍵の失敗は1回で止まる。0円": e.startswith("401") and n == 1 and abs(u - real) < 1e-12, "画面に鍵を出さない": "test-key" not in e}
e, u, n = call(429, L)
want["残高なしは1回で止まる"] = n == 1 and "insufficient_quota" in e
e, u, n = call("cut", L)
want["返事が無い8回は、最大額で8回足す"] = n == 8 and abs(u - real - 8 * most) < 1e-9
e, u, n = call("ok", L, caps={"A": u + most / 2})
want["Aの上限を超えうる時は送らない"] = n == 0 and "A の上限" in e
e, u, n = call("ok", L, total=u + most / 2)
want["通算の上限を超えうる時は送らない"] = n == 0 and "通算の上限" in e
w = W.Wallet("B", run.MODEL, L); w.begin("x", 0.5, 1); w.guard.close()  # 送ってから電源が落ちた形
w = W.Wallet("A", run.MODEL, L)
want |= {"ほかの段と、返事待ちの分も通算に入る": abs(w.used() - u - 0.5) < 1e-9 and abs(w.used("A") - u) < 1e-9, "帳面に鍵が無い": "test-key" not in L.read_text(), "表が出る": "通算" in W.table(L)}
was, W.LAST = W.LAST, W.datetime.datetime.now(W.datetime.timezone.utc)
try:
    w.begin("x", 0.0, 1); want["期限の後は送らない"] = False
except W.Over:
    want["期限の後は送らない"] = True
W.LAST = was
want["長い入力は高い単価で数える"] = abs(W.cost(run.MODEL, {"input_tokens": 300000, "output_tokens": 1000}) - (300000 * 0.2 + 1000 * 0.75) / 1e6) < 1e-9
for k, x in want.items():
    print("帳面", "よし" if x else "だめ", k); ok &= bool(x)
print("\n全部よし。お金はかかっていません。" if ok else "\nだめな所があります。本番は流さずに、この画面を見せてください。", "外へは何も送っていません。")
sys.exit(not ok)
