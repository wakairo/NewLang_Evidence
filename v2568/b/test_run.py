"""run.py を、偽のサーバーと本物の隔離した場所で、2枚の要求の代わりに練習用の1枚で最後まで通す。外へは何も送らない。
  python3 test_run.py [変更の数]     既定は4。CとPankの1組、5段、点検役2人ずつ
偽のAIの筋書き：
  作る役     段0は、わざと誤りを入れた版を先に出し、関門に止められてから直す。段の終わりに、隠した誤りを残す段もある
  点検役1    誤りを残した段では、起こす入力を正しく挙げる。ほかの段では、間違った指摘を1つ出す
  点検役2    何も見つけない
  直す役     点検役の指摘を見て、正しい版に直す"""
import http.server, json, os, pathlib, re, shutil, sys, tempfile, threading
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
from variant import variant
CHANGES = int((sys.argv[1:] or ["4"])[0])
SRC = {"c": (HERE / "cards/shelf/good/shelf.c").read_text(), "pank": (HERE / "cards/shelf/good/shelf.nl").read_text()}
FILE = {"c": "unit.c", "pank": "port.nl"}
GATE = {"c": "leak", "pank": "stop"}  # 関門で止まる誤り
LEFT = {("c", 4): "over", ("pank", 1): "cap"}  # 関門を抜ける誤り
STAR = b"A\0\0\0\1aD\0\0\0\7aD\0\0\0\7*"
SHOW = {"c": {"input": [{"hex": STAR.hex(), "times": 1}], "cap": 99}, "pank": {"input": [{"hex": b"A\0\1a".hex(), "times": 1}], "cap": 7}}
seen, lock, problems = [], threading.Lock(), []


def answer(b):
    first = b["input"][0]["content"]
    arm = "pank" if "GUIDE.md" in first else "c"
    n = sum(x.get("type") == "function_call_output" for x in b["input"])
    text = json.dumps(b["input"], ensure_ascii=False)
    good = lambda k, bug="": ("write", {"file": FILE[arm], "text": variant(SRC[arm], k, bug)})
    notes = ("write", {"file": "NOTES.md", "text": "The hash chain unlinks tags that were taken away."})
    # 段は、渡された要求の中の「# Change N」の数で決まる。偽のAIも、道具で読んで知る
    if n == 0:
        return [("search", {"pattern": "^# Change", "file": "REQUIREMENTS.md"})]
    k = next(x["output"] for x in b["input"] if x.get("type") == "function_call_output").count("# Change")
    if "You are reviewing" in first:
        mine = LEFT.get((arm, k))
        tail = {"file": FILE[arm], "function": "run", "what": "x", "fail_allocation": 0, "cannot_run": False, "kind": "wrong answer"}
        second = "REVIEW-2" if b["reviewer"] == 2 else ""
        if n == 1:
            return [("read", {"file": "PROMISES.md", "first": 1, "count": 50}), ("read", {"file": "CHANGE.diff", "first": 1, "count": 50}), ("write", {"file": FILE[arm], "text": "x"}), ("try", SHOW[arm] | {"fail_allocation": 0})]
        if second:
            return [("report", {"findings": [], "promises": []})]
        return [("report", {"findings": [tail | (SHOW[arm] if mine else {"input": [{"hex": "", "times": 1}], "cap": 0})], "promises": [{"id": "G1", "affected": True, "how": "I read the code", "where": "run"}]})]
    if "REVIEW.json" in first:
        return [("read", {"file": "REVIEW.json", "first": 1, "count": 99}), good(k), ("check", {})] if n == 1 else []
    if n == 1:
        start = [("read", {"file": "GUIDE.md", "first": 1, "count": 9}), ("search", {"pattern": "HeapArray", "file": "SPEC.md"})] if arm == "pank" else []
        return start + [("read", {"file": "../../../etc/passwd", "first": 1, "count": 5}), notes, good(k, GATE[arm] if not k or arm == "pank" and k == 2 else LEFT.get((arm, k), ""))]
    if "The gate did not accept" in text and "corrected" not in text:
        return [good(k), ("write", {"file": "cases.txt", "text": "- 0 0 -  # corrected\n"}), ("check", {})]
    return []


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers["content-length"])))
        with lock:
            seen.append(b)
            if len(seen) == 3:
                s.send_response(503); s.end_headers(); return
        b["reviewer"] = 2 if threading_name(b) else 1
        calls = answer(b)
        out = [{"type": "reasoning", "id": "r", "encrypted_content": "x"}]
        out += [{"type": "function_call", "call_id": f"c{len(b['input'])}.{i}", "name": n, "arguments": json.dumps(a)} for i, (n, a) in enumerate(calls)]
        if not calls:
            out.append({"type": "message", "content": [{"type": "output_text", "text": "done"}]})
        r = json.dumps({"model": b["model"], "status": "completed", "output": out, "usage": {"input_tokens": 1000, "output_tokens": 100}}).encode()
        s.send_response(200); s.send_header("content-length", str(len(r))); s.end_headers(); s.wfile.write(r)

    def log_message(s, *a):
        pass


def threading_name(b):
    """2人目の点検役か：同じ頼む文の会話が、先に1つ終わっている"""
    if "You are reviewing" not in b["input"][0]["content"]:
        return False
    key = b["input"][0]["content"]
    with lock:
        done.setdefault(key, [])
        n = len(b["input"])
        if n == 1:
            done[key].append(0)
        return len(done[key]) % 2 == 0


done = {}
v = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=v.serve_forever, daemon=True).start()
x = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(HERE / "cards", x / "cards")
(x / "cards/draw.txt").write_text("shelf\n")
(x / "GUIDE.md").write_text("(a stand-in for the guide)\n")
os.environ |= {"CHANGE_TEST_SERVER": f"http://127.0.0.1:{v.server_port}", "PANK_PILOT_OPENAI_KEY": "test-key", "NEW_GUIDE": str(x / "GUIDE.md")}
import run
run.GATE_SECONDS = 5
run.STAGES["b"] = ("B", "gpt-6-luna", 1, CHANGES, 1, 1.0)
sys.argv = ["run.py", "b", "--cards", str(x / "cards"), "--out", str(x / "out"), "--ledger", str(x / "ledger.jsonl")]
ok = not run.main()
r = {}
for p in (x / "out/b").glob("*/*.json"):
    if p.parent.name.count(".") == 2:
        r[p.parent.name.split(".")[1], int(p.name.split(".")[0]), p.name.split(".")[1]] = json.loads(p.read_text())


def say(good, text):
    global ok
    ok &= bool(good)
    print("よし" if good else "だめ", text)


first_asks = [b["input"][0]["content"] for b in seen]
said = json.dumps([b["input"] for b in seen], ensure_ascii=False)
for arm in "c", "pank":
    g = lambda k, w: r.get((arm, k, w), {})
    say(all(g(k, "score_end").get("pass") for k in range(CHANGES + 1)), f"{arm} どの段も、終わりの版は隠した試験を通る")
    say(not g(0, "score_first").get("pass") and g(0, "score_gate").get("pass"), f"{arm} 段0の初稿は落ち、関門の後は通る")
    say([c["ok"] for c in g(0, "author").get("checks", [])] == [False, True, True], f"{arm} 関門に止められて、同じ作業の中で直した")
    k = 4 if arm == "c" else 1
    if k <= CHANGES:
        say(not g(k, "score_gate").get("pass") and [c["answer"] for c in g(k, "confirm")] == ["true"], f"{arm} 段{k} 関門を抜けた誤りを、点検役の入力で確かめた")
    say([c["answer"] for c in g(0, "confirm")] == ["false"], f"{arm} 段0の間違った指摘は、誤った警報")
    say(all(g(k, w).get("cost", 0) > 0 for k in range(CHANGES + 1) for w in ("author", "review1", "review2")), f"{arm} 費用が作業ごとに残る")
    say(all(t["ns"] for c in g(CHANGES, "speed").values() for t in c.values()) and len(g(CHANGES, "speed")) == 2, f"{arm} 速さを2つのコンパイラで測った")
    say((g(0, "author").get("manual_bytes", 0) > 0) == (arm == "pank"), f"{arm} 言語の資料を読んだ量")
say(all("Tools do not show a wrong answer." in t for t in first_asks if "You are writing" in t), "点検の要点を、両方の組に同じ文で渡す")
say("that file cannot be changed" in said, "点検役は、コードを書けない")
say(run.CODE["pank"] == ("port.nl",) and not any("unit.c" in b["input"][0]["content"] for b in seen if "GUIDE.md" in b["input"][0]["content"]), "Pankの組に、Cを混ぜてよいと言わない")
say("no such file" in said, "外のファイルは読めない")
say(not any(t in said for t in ("score_", "star, compared", '"by_name"', "test-key", "Track", "shelf.c", "shelf.nl", "cards/")), "隠した試験、採点、鍵、題材の名前を渡さない")
first = [b["input"][0]["content"] for b in seen]
say(not any("Pank" in t for t in first if "GUIDE.md" not in t), "Cの組に、Pankの話をしない")
early = [json.dumps(b["input"]) for b in seen if "change 1)" in b["input"][0]["content"]]
say(early and not any("# Change 2" in t for t in early), "先の変更を見せない")
n = len(seen)
say(not run.main() and len(seen) == n, "もう1度流しても、終わった物は流さない")
L = run.wallet.read(x / "ledger.jsonl")
kept = sum(v.get("cost", 0) for k, v in r.items() if k[2] in ("author", "review1", "review2", "fix"))
say(abs(sum(e["usd"] for e in L.values() if e["state"] == "返事あり") - kept) < 1e-9 and {e["stage"] for e in L.values()} == {"B"}, "帳面の額と、結果の額が合う")
say("S3" in json.dumps(early, ensure_ascii=False) or "**S3**" in said, "点検役に、重要な契約の一覧を渡す")
say(not any("PROMISES" in json.dumps(b["input"], ensure_ascii=False) for b in seen if "You are writing" in b["input"][0]["content"]), "作る役には、契約の一覧を見せない")
say(r["c", 0, "review1"]["promises"][0]["id"] == "G1", "契約ごとの答えが残る")
# 段0で組み立てられない時は、先へ進まない
SRC["pank"] = "fn broken("
n = len(seen)
sys.argv = ["run.py", "b", "--cards", str(x / "cards"), "--out", str(x / "out2"), "--ledger", str(x / "ledger.jsonl")]
run.AUTHOR["calls"] = run.FIX["calls"] = 8
say(run.main() and len(seen) > n and not list((x / "out2/b").glob("*/1.*")), "段0で組み立てられなければ、変更へ進まずに止まる")
say(all(b"test-key" not in p.read_bytes() for p in x.rglob("*") if p.is_file()), "鍵がファイルに無い")
print(f"\n{'全部よし。' if ok else 'だめな所があります。本番は流さずに、この画面を見せてください。'} 呼出し {n}回は、全部この中の偽のサーバーへ。外へは何も送っていません。\n結果：{x}")
sys.exit(not ok)
