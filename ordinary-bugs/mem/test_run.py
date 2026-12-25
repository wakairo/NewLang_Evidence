"""外へ送らずに run_mem.py を通す。python3 test_run.py"""
import collections, hashlib, http.server, json, os, pathlib, signal, subprocess, sys, tarfile, tempfile, threading, time
HERE = pathlib.Path(__file__).resolve().parent
every, KEY, seen, mode, lock = [], "sk-test-secret", [], {"m": "ok", "n": 0, "now": 0, "top": 0}, threading.Lock()
GOOD = '{"findings":[{"file":"a","function":"f","cause":"c","when":"w"}]}'


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["content-length"])))
        with lock:
            mode["n"] += 1; n = mode["n"]; mode["now"] += 1; mode["top"] = max(mode["top"], mode["now"])
        time.sleep(0.02)
        def out(code, o):
            with lock: mode["now"] -= 1
            d = json.dumps(o).encode()
            self.send_response(code); self.send_header("content-length", str(len(d))); self.end_headers(); self.wfile.write(d)
        m = mode["m"]
        if m == "slow": time.sleep(0.1)
        if m == "busy" and n % 7 == 0: return out(429, {"error": {"code": "rate_limit_exceeded", "message": "slow"}})
        if m == "busy" and n == 20:
            with lock: mode["now"] -= 1
            return self.connection.close()
        if m == "quota" and n > 40: return out(429, {"error": {"type": "insufficient_quota", "code": "insufficient_quota", "message": "x " + KEY}})
        if m == "cyber" and n > 50: return out(400, {"error": {"code": "cyber_policy", "message": "no"}})
        if m == "auth": return out(401, {"error": {"code": "invalid_api_key", "message": "bad " + KEY}})
        with lock: seen.append(b); every.append(b)
        t = "こわれた" if m == "busy" and n == 30 else GOOD
        o = {"model": "other" if m == "other" else b["model"], "status": "completed", "output": [{"type": "reasoning", "encrypted_content": "zzz"}, {"type": "message", "content": [{"type": "output_text", "text": t}]}], "usage": {"input_tokens": 1000, "output_tokens": 50}}
        if m == "busy" and n == 40: o |= {"status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"}, "output": []}
        if m == "heavy": o["usage"] = {"input_tokens": 80000, "output_tokens": 10000, "input_tokens_details": {"cache_write_tokens": 80000}}
        out(200, o)


class S(http.server.ThreadingHTTPServer):
    request_queue_size = 128
    def handle_error(self, *a): pass


s = S(("127.0.0.1", 0), H)
threading.Thread(target=s.serve_forever, daemon=True).start()
env = os.environ | {"PANK_PILOT_OPENAI_KEY": KEY, "MEM_TEST_SERVER": f"http://127.0.0.1:{s.server_port}"}
screen = ""
def run(out, m="ok", budget="1", stop=None):
    global screen
    mode.update(m=m, n=0, now=0, top=0); seen.clear()
    p = subprocess.Popen([sys.executable, HERE / "run_mem.py", "--out", d / out], env=env | {"MEM_TEST_BUDGET": budget}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if stop: time.sleep(stop); p.send_signal(signal.SIGINT)
    t = p.communicate(timeout=300)[0]; screen += t
    return p.returncode, t


res = []
def ok(name, c): print(("合格 " if c else "失敗 ") + name, flush=True); res.append(bool(c))
N = 144
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); n = lambda o: len(list((d / o / "runs").glob("*.json")))
    ok("鍵の誤りで止まる", run("x", "auth")[0] and n("x") == 0)
    ok("別のモデルで止まる", run("x", "other")[0] and n("x") == 0)
    c, t = run("a", "quota"); k = n("a")
    ok("残高切れで止まり、渡すファイルを作る", c and 20 < k < 70 and (d / "a.tar.gz").exists())
    before = {p.name: p.read_bytes() for p in (d / "a/runs").glob("*.json")}
    c, t = run("a", "slow", stop=0.45); k2 = n("a")
    ok("Ctrl+C で止まり、渡すファイルを作る", c and k <= k2 < N and "続きは同じコマンド" in t)
    c, t = run("a", "busy"); sent = list(seen)
    ok("続きから、混雑、切断、壊れた答え、途中切れを通す", c == 0 and n("a") == N and all((d / "a/runs" / x).read_bytes() == v for x, v in before.items()))
    want = {l.split()[0] for l in (HERE / "PROMPTS.sha256").read_text().splitlines()}
    ok("送った文が固定したもの", {hashlib.sha256(b["input"].encode()).hexdigest() for b in sent} <= want)
    kinds = {(b["model"], b["reasoning"]["effort"], b["max_output_tokens"], b["store"]) for b in every if "===== add.c" not in b["input"]}
    ok("設定", kinds == {("gpt-6-luna", "high", 64000, False), ("gpt-6.2-sol", "medium", 32000, False)})
    got = [json.loads(p.read_text()) for p in (d / "a/runs").glob("*.json")]
    ok("壊れた答えと途中切れを数える", collections.Counter(r["outcome"] for r in got) == {"答え": N - 2, "形が違う": 1, "途中で切れた": 1})
    with tarfile.open(d / "a.tar.gz") as t: names = t.getnames()
    ok("渡すファイルは1つで全部入り", len(names) == N + 2)
    ok("全部終わった後は何も送らない", run("a")[0] == 0 and not seen)
    c, t = run("c", "heavy", budget="0.12")
    used = {m: sum(1 for p in (d / "c/runs").glob(m + "*")) for m in ("luna", "sol")}
    spent = {"luna": used["luna"] * (80000 * 0.125e-6 + 10000 * 0.5e-6), "sol": used["sol"] * (80000 * 2.5e-6 + 10000 * 10e-6)}
    ok(f"予算を超えずに止まる（luna {used['luna']}回 ${spent['luna']:.2f}／0.48、sol {used['sol']}回 ${spent['sol']:.2f}／1.44）",
       c == 0 and 0 < used["luna"] < 103 and 0 < used["sol"] < 41 and spent["luna"] <= 0.48 and spent["sol"] <= 1.44 and "予算の上限" in t)
    c, t = run("p", "slow")
    ok(f"新しく始めて最後まで通る、並列（最大{mode['top']}）", c == 0 and n("p") == N and 8 < mode["top"] <= 30)
    c, t = run("e", "cyber")
    ok("断られたら全部を止める", c and n("e") < 90 and "断りました" in t)
    ok("鍵が画面と記録に残らない", KEY not in screen and not any(KEY.encode() in p.read_bytes() for p in d.rglob("*.json")))
print(f"{sum(res)}/{len(res)}"); sys.exit(not all(res))
