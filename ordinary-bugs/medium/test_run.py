"""外へ送らずに run_medium.py を通す。python3 test_run.py luna|sol"""
import hashlib, http.server, json, os, pathlib, subprocess, sys, tempfile, threading
HERE = pathlib.Path(__file__).resolve().parent
MODEL = sys.argv[1]
FULL, N = {"luna": ("gpt-6-luna", 48), "sol": ("gpt-6.2-sol", 12)}[MODEL]
KEY, seen, mode = "sk-test-secret", [], {"m": "ok", "n": 0}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["content-length"])))
        mode["n"] += 1
        seen.append(b)
        def out(code, o):
            d = json.dumps(o).encode()
            self.send_response(code); self.send_header("content-length", str(len(d))); self.end_headers(); self.wfile.write(d)
        m = mode["m"]
        if m == "busy" and mode["n"] % 5 == 0: return out(429, {"error": {"code": "rate_limit_exceeded", "message": "slow"}})
        if m == "quota" and mode["n"] > 10: return out(429, {"error": {"type": "insufficient_quota", "code": "insufficient_quota", "message": "x " + KEY}})
        if m == "cyber" and mode["n"] > 3: return out(400, {"error": {"code": "cyber_policy", "message": "no"}})
        if m == "auth": return out(401, {"error": {"code": "invalid_api_key", "message": "bad " + KEY}})
        t = '{"findings":[{"file":"a","function":"f","cause":"c","when":"w"}]}'
        if m == "busy" and mode["n"] == 8: t = "こわれた"
        out(200, {"model": "other" if m == "other" else FULL, "status": "completed", "output": [{"type": "message", "content": [{"type": "output_text", "text": t}]}], "usage": {"input_tokens": 1000, "output_tokens": 50}})


s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=s.serve_forever, daemon=True).start()
env = os.environ | {"PANK_PILOT_OPENAI_KEY": KEY, "MEDIUM_TEST_SERVER": f"http://127.0.0.1:{s.server_port}"}
screen = ""
def run(what, out, m="ok"):
    global screen
    mode.update(m=m, n=0)
    r = subprocess.run([sys.executable, HERE / "run_medium.py", what, "--model", MODEL, "--out", out], env=env, capture_output=True, text=True)
    screen += r.stdout + r.stderr
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1]


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); n = lambda o: len(list((o / "runs").glob("*.json")))
    ok = lambda name, c: (print(("合格 " if c else "失敗 ") + name), c)[1]
    res = [ok("check", run("check", d / "a")[0] == 0 and not seen), ok("probeの前は送らない", run("go", d / "a")[0] != 0 and not seen)]
    res += [ok("鍵の誤り", run("probe", d / "x", "auth")[0] != 0), ok("別のモデル", run("probe", d / "x", "other")[0] != 0), ok("probe", run("probe", d / "a")[0] == 0)]
    res += [ok("残高切れで止まる", run("go", d / "a", "quota")[0] != 0 and n(d / "a") == 10)]
    before = {p.name: p.read_bytes() for p in (d / "a/runs").glob("*.json")}; seen.clear()
    res += [ok("続きから、混雑と壊れた答えを通す", run("go", d / "a", "busy")[0] == 0 and n(d / "a") == N and all((d / "a/runs" / k).read_bytes() == v for k, v in before.items()))]
    want = {l.split()[0] for l in (HERE / "PROMPTS.sha256").read_text().splitlines()}
    res += [ok("送った文と設定が固定したとおり", {hashlib.sha256(b["input"].encode()).hexdigest() for b in seen} <= want and {json.dumps({k: v for k, v in b.items() if k != "input"}, sort_keys=True) for b in seen} == {'{"max_output_tokens": 32000, "model": "' + FULL + '", "reasoning": {"effort": "medium"}, "store": false}'})]
    run("probe", d / "c")
    res += [ok("断られたら止まる", run("go", d / "c", "cyber")[0] != 0 and n(d / "c") < 10)]
    code, last = run("pack", d / "a"); res += [ok("pack", code == 0 and (d / f"a/ordinary-medium-{MODEL}.tar.gz").exists())]
    res += [ok("鍵が画面と記録に残らない", KEY not in screen and not any(KEY.encode() in p.read_bytes() for p in d.rglob("*.json")))]
    print(f"{sum(res)}/{len(res)}"); sys.exit(not all(res))
