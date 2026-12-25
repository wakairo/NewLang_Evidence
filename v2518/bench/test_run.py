"""run.py を、偽のサーバーと本物の隔離した場所で試す。外へは何も送らない。
  python3 test_run.py ITEM FILE.nl OLD_FILE NEW_FILE   決まった答え（調べる、わざと断られる、直す、試す、終わり）を返す"""
import http.server, json, os, pathlib, subprocess, sys, tempfile, threading
import importlib.util
HERE = pathlib.Path(__file__).resolve().parent
item, nl, old, new = sys.argv[1], *(pathlib.Path(p).read_text() for p in sys.argv[2:5])
f = json.loads((HERE / "items.json").read_text())[item]["show_as"]
steps = [("search", {"pattern": "port", "file": ""}), ("read", {"file": f, "first": 1, "count": 30}), ("read", {"file": "../../etc/passwd", "first": 1, "count": 5}),
         ("write", {"file": "port.nl", "text": "export(c) fn f(x: i32) -> i32 { y }\n"}), ("check", {}),
         ("write", {"file": "port.nl", "text": nl}), ("replace", {"file": f, "old": old, "new": new}),
         ("replace", {"file": f, "old": '#include "xstrndup.h"\n', "new": '#include "xstrndup.h"\n#include "port.h"\n'}), ("check", {})]
seen = []


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers["content-length"])))
        seen.append(b)
        k = sum(1 for x in b["input"] if x.get("type") == "function_call_output")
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
os.environ |= {"MIGRATE_TEST_SERVER": f"http://127.0.0.1:{v.server_port}", "PANK_PILOT_OPENAI_KEY": "test-key"}
spec = importlib.util.spec_from_file_location("run", HERE / "run.py")
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
d = pathlib.Path(tempfile.mkdtemp())
j = run.Job("pank", item, "bug", 1)
r = run.migrate(j, run.Work(j, d / "w"), run.Purse("luna", 1.0), threading.Event())
want = {"既存のテスト": r["existing"], "回帰テスト": (r["hidden"] or {}).get("pass"), "移植できた": r["portable"], "1度断られた記録": [c["refused"] for c in r["checks"]] == [True, False],
        "外のファイルは読めない": any("no such file" in x for l in r["log"] for x in l.get("results", [])), "考えた跡を送り返す": any(x.get("type") == "reasoning" for x in seen[-1]["input"]),
        "鍵が作業場所に無い": all(b"test-key" not in p.read_bytes() for p in d.rglob("*") if p.is_file())}
for k, x in want.items():
    print("よし" if x else "だめ", k)
sys.exit(not all(want.values()))
