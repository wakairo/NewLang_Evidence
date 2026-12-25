"""外へ送らずに run_grid.py を通す。python3 test_run.py"""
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
        if m == "quota" and n > 100: return out(429, {"error": {"type": "insufficient_quota", "code": "insufficient_quota", "message": "x " + KEY}})
        if m == "cyber" and n > 50: return out(400, {"error": {"code": "cyber_policy", "message": "no"}})
        if m == "auth": return out(401, {"error": {"code": "invalid_api_key", "message": "bad " + KEY}})
        with lock: seen.append(b); every.append(b)
        t = "こわれた" if m == "busy" and n == 30 else GOOD
        o = {"model": "other" if m == "other" else b["model"], "status": "completed", "output": [{"type": "reasoning", "encrypted_content": "zzz"}, {"type": "message", "content": [{"type": "output_text", "text": t}]}], "usage": {"input_tokens": 1000, "output_tokens": 50}}
        if m == "busy" and n == 40: o |= {"status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"}, "output": []}
        out(200, o)


class S(http.server.ThreadingHTTPServer):
    request_queue_size = 128
    def handle_error(self, *a): pass


s = S(("127.0.0.1", 0), H)
threading.Thread(target=s.serve_forever, daemon=True).start()
env = os.environ | {"PANK_PILOT_OPENAI_KEY": KEY, "GRID_TEST_SERVER": f"http://127.0.0.1:{s.server_port}"}
screen = ""
def run(out, m="ok", budget="1", stop=None, home="none"):
    global screen
    mode.update(m=m, n=0, now=0, top=0); seen.clear()
    p = subprocess.Popen([sys.executable, HERE / "run_grid.py", "--out", d / out, "--old", d / home], env=env | {"GRID_TEST_BUDGET": budget}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if stop: time.sleep(stop); p.send_signal(signal.SIGINT)
    t = p.communicate(timeout=300)[0]; screen += t
    return p.returncode, t


res = []
def ok(name, c): print(("合格 " if c else "失敗 ") + name, flush=True); res.append(bool(c))
N = 585
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); n = lambda o: len(list((d / o / "runs").glob("*.json")))
    ok("鍵の誤りで止まる", run("x", "auth")[0] and n("x") == 0)
    ok("別のモデルで止まる", run("x", "other")[0] and n("x") == 0)
    c, t = run("a", "quota"); k = n("a")
    ok("残高切れで止まり、渡すファイルを作る", c and 50 < k < 130 and (d / "a.tar.gz").exists())
    before = {p.name: p.read_bytes() for p in (d / "a/runs").glob("*.json")}
    c, t = run("a", "slow", stop=1.3); k2 = n("a")
    ok("Ctrl+C で止まり、渡すファイルを作る", c and k <= k2 < N and "続きは同じコマンド" in t)
    c, t = run("a", "busy"); sent = list(seen)
    ok("続きから、混雑、切断、壊れた答え、途中切れを通す", c == 0 and n("a") == N and all((d / "a/runs" / x).read_bytes() == v for x, v in before.items()))
    ok(f"並列（最大{mode['top']}）", 8 < mode["top"] <= 30)
    want = {l.split()[0] for l in (HERE / "PROMPTS.sha256").read_text().splitlines()}
    ok("送った文が固定したもの", {hashlib.sha256(b["input"].encode()).hexdigest() for b in sent} <= want)
    kinds = {(b["model"], b["reasoning"]["effort"], b["max_output_tokens"], b["store"]) for b in every if "===== add.c" not in b["input"]}
    if kinds != {("gpt-6-luna", "none", 8000, False), ("gpt-6-luna", "low", 32000, False), ("gpt-6-luna", "medium", 32000, False), ("gpt-6-luna", "high", 64000, False), ("gpt-6-luna", "xhigh", 64000, False), ("gpt-6.2-sol", "medium", 32000, False)}: print(kinds)
    ok("設定", kinds == {("gpt-6-luna", "none", 8000, False), ("gpt-6-luna", "low", 32000, False), ("gpt-6-luna", "medium", 32000, False), ("gpt-6-luna", "high", 64000, False), ("gpt-6-luna", "xhigh", 64000, False), ("gpt-6.2-sol", "medium", 32000, False)})
    got = [json.loads(p.read_text()) for p in (d / "a/runs").glob("*.json")]
    ok("壊れた答えと途中切れを数える", collections.Counter(r["outcome"] for r in got) == {"答え": N - 2, "形が違う": 1, "途中で切れた": 1})
    with tarfile.open(d / "a.tar.gz") as t: names = t.getnames()
    ok("渡すファイルは1つで全部入り", len(names) == N + 2)
    ok("全部終わった後は何も送らない", run("a")[0] == 0 and not seen)
    old = d / "home/pank-ordinary-medium-luna/runs"; old.mkdir(parents=True)
    for i in ("A1", "B3"):
        for v, n_ in (("bug", 5), ("fixed", 3)):
            for r in range(1, n_ + 1):
                p = (HERE / "prompts" / f"{i}.M.{v}.txt").read_text()
                (old / f"{i}-{v}.{r}.json").write_text(json.dumps({"item": f"{i}-{v}", "repeat": r, "prompt_sha256": hashlib.sha256(p.encode()).hexdigest(), "outcome": "答え", "findings": [], "message": {"model": "gpt-6-luna", "output": [], "usage": {"input_tokens": 1, "output_tokens": 1}}}))
    c, t = run("b", home="home")
    ok("先に走らせた medium の段を使う", c == 0 and "16回を使います" in t and n("b") == N and len(seen) == N - 16 + 2)
    c, t = run("c", budget="0.01")
    used = {m: sum(1 for p in (d / "c/runs").glob(m + "*")) for m in ("luna", "sol")}
    ok(f"予算で止まる（luna {used['luna']}、sol {used['sol']}回）", c == 0 and used["luna"] < 561 and used["sol"] == 0 and "予算の上限" in t)
    c, t = run("e", "cyber")
    ok("断られたら全部を止める", c and n("e") < 90 and "断りました" in t)
    ok("鍵が画面と記録に残らない", KEY not in screen and not any(KEY.encode() in p.read_bytes() for p in d.rglob("*.json")))
print(f"{sum(res)}/{len(res)}"); sys.exit(not all(res))
