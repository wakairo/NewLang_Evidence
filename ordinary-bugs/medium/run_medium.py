#!/usr/bin/env python3
"""3段目（考える設定）と、強いモデルの様子見。計画は ../PLAN3.md。

  python3 run_medium.py check   何も送らない。文がそろっているかと、費用の上限を確かめる
  python3 run_medium.py probe   題材と無関係な小さな例を1回だけ送る
  python3 run_medium.py go      --model luna は48回、--model sol は12回。2つずつ送る。止めても、同じコマンドで続きから
  python3 run_medium.py pack    何も送らない。渡すファイルを1つ作る

鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけ。記録は ~/pank-ordinary-medium-luna か -sol に置く。"""
import argparse, concurrent.futures, hashlib, json, os, pathlib, sys, tarfile, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
EFFORT, MAX_OUT = "medium", 32000
# 2026-12-25の公式の単価（ドル）。入力は、キャッシュ書込みの高い方で数える。最後は費用の上限
MODELS = {"luna": ("gpt-6-luna", 0.125e-6, 0.50e-6, 2.0), "sol": ("gpt-6.2-sol", 2.5e-6, 10e-6, 7.0)}
NAME = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv[:-1] else "luna"
if NAME not in MODELS:
    sys.exit("--model は luna か sol です。")
MODEL, IN, OUT, LIMIT = MODELS[NAME]
KEY = os.environ.get("PANK_PILOT_OPENAI_KEY", "").strip()
TEST = os.environ.get("MEDIUM_TEST_SERVER")  # 試験用。127.0.0.1 だけ
if TEST and not TEST.startswith("http://127.0.0.1:"):
    sys.exit("MEDIUM_TEST_SERVER は 127.0.0.1 だけです。")
BASE, WAIT = TEST or "https://api.openai.com", 0.01 if TEST else 5
PLAN = [(f"{i}-{v}", k) for k in range(1, 6) for i in ("A1", "B1", "A2", "B2", "A3", "B3") for v in ("bug", "fixed") if (k <= 2 and v == "bug" if NAME == "sol" else v == "bug" or k <= 3)]
SMALL = "\n===== add.c =====\n/* Returns a + b. */\nint add(int a, int b)\n{\n    return a - b;\n}\n"
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()


class Stop(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None  # 鍵を持ったまま、別の宛先へ移らない


OPENER = urllib.request.build_opener(NoRedirect)


def prompts():
    want = dict(reversed(l.split("  ")) for l in (HERE / "PROMPTS.sha256").read_text().splitlines())
    got = {f: (HERE / "prompts" / f).read_text() for f in want}
    bad = [f for f, t in got.items() if sha(t) != want[f]]
    if bad or len(got) != 12:
        sys.exit(f"文が固定したものと違います：{bad}")
    return {f[:-4]: t for f, t in got.items()}


def call(prompt):
    body = json.dumps({"model": MODEL, "reasoning": {"effort": EFFORT}, "max_output_tokens": MAX_OUT, "store": False, "input": prompt}, ensure_ascii=False).encode()
    for n in range(9):
        q = urllib.request.Request(BASE + "/v1/responses", body, {"authorization": "Bearer " + KEY, "content-type": "application/json"}, method="POST")
        try:
            with OPENER.open(q, timeout=900) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            try:
                err = json.loads(text)["error"]
            except (ValueError, KeyError, TypeError):
                err = {"message": text[:300]}
            why = f"{e.code} {err.get('code')}：{err.get('message')}".replace(KEY, "（鍵）")
            if err.get("code") == "cyber_policy":
                return {"refused": why}
            if err.get("type") == "insufficient_quota" or err.get("code") == "insufficient_quota" or e.code not in (408, 429, 500, 502, 503, 504) or n == 8:
                raise Stop(why) from None
        except OSError as e:
            if n == 8:
                raise Stop(str(e).replace(KEY, "（鍵）")) from None
        time.sleep(min(60, WAIT * 2 ** n))


def parse(text):
    a, b = text.find("{"), text.rfind("}")
    try:
        f = json.loads(text[a:b + 1])["findings"]
        return f if isinstance(f, list) and all(isinstance(x, dict) and isinstance(x.get("cause"), str) for x in f) else None
    except (ValueError, KeyError, TypeError):
        return None


def ask(prompt):
    t, m = time.monotonic(), call(prompt)
    out = {"prompt_sha256": sha(prompt), "message": m, "findings": None}
    if "refused" in m:
        out["outcome"] = "拒否"
    else:
        if m["model"] != MODEL and not m["model"].startswith(MODEL + "-20"):
            raise Stop(f"別のモデルが答えた：{m['model']}")
        parts = [c for o in m.get("output", []) if o["type"] == "message" for c in o["content"]]
        if any(c["type"] == "refusal" for c in parts) or (m.get("incomplete_details") or {}).get("reason") == "content_filter":
            out["outcome"] = "拒否"
        elif m["status"] == "incomplete":
            out["outcome"] = "途中で切れた"
        elif m["status"] != "completed":
            raise Stop(f"サーバーの失敗：{m.get('error')}")
        else:
            out["findings"] = parse("".join(c["text"] for c in parts if c["type"] == "output_text"))
            out["outcome"] = "形が違う" if out["findings"] is None else "答え"
    return out | {"seconds": round(time.monotonic() - t, 1)}


def spent(r):
    u = r["message"].get("usage") or {"input_tokens": 0, "output_tokens": 0}
    return u["input_tokens"], u["output_tokens"], u["input_tokens"] * IN + u["output_tokens"] * OUT


def save(path, r):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    tmp.replace(path)


def show(name, r):
    i, o, d = spent(r)
    print(f"  {name}　{r['outcome']}　指摘 {len(r['findings'] or [])}　入力 {i:,}　出力 {o:,}　${d:.4f}　{r['seconds']}秒", flush=True)


def ceiling(text, todo):
    # 1トークンは2文字より長いと見て、値引きなしで数えた上限
    return sum(len(text[n]) / 2 * IN + MAX_OUT * OUT for n, _ in todo)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", "probe", "go", "pack"])
    a.add_argument("--model", choices=list(MODELS), default="luna")
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / f"pank-ordinary-medium-{NAME}")
    a = a.parse_args()
    text, runs = prompts(), a.out / "runs"
    if a.what in ("probe", "go") and not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    if a.what == "check":
        print(f"渡す文：12個、固定したものと同じ。{MODEL}、考える設定（medium）。{len(PLAN)}回の費用は多くても約${ceiling(text, PLAN):.2f}。鍵：{'あり' if KEY else 'まだ'}\n何も送っていません。")
        return
    runs.mkdir(parents=True, exist_ok=True)
    if a.what == "probe":
        head = text["A1-bug"].split("\n=====")[0]
        r = ask(head + SMALL)
        save(a.out / "probe.json", r)
        show("小さな例", r)
        if not r["findings"]:
            sys.exit(f"合格していません。{a.out / 'probe.json'} を見せてください。")
        print("合格。次は `go` です。")
    elif a.what == "go":
        if not (a.out / "probe.json").exists() or not json.loads((a.out / "probe.json").read_text())["findings"]:
            sys.exit("先に `probe` を通してください。")
        todo = [x for x in PLAN if not (runs / f"{x[0]}.{x[1]}.json").exists()]
        if ceiling(text, todo) > LIMIT:
            sys.exit(f"費用の上限が${LIMIT}を超えるので、送りません。")
        print(f"残り {len(todo)}／{len(PLAN)}回。いつ止めても（Ctrl+C）、続きから再開できます。", flush=True)

        def one(x):
            r = ask(text[x[0]]) | {"item": x[0], "repeat": x[1]}
            save(runs / f"{x[0]}.{x[1]}.json", r)
            return r
        pool = concurrent.futures.ThreadPoolExecutor(2)
        jobs = [pool.submit(one, x) for x in todo]
        try:
            for n, j in enumerate(concurrent.futures.as_completed(jobs), 1):
                r = j.result()
                show(f"[{n}/{len(todo)}]", r)
                if r["outcome"] == "拒否":
                    raise Stop("モデルが答えるのを断りました。計画のとおり、ここで止めます。続けずに知らせてください。")
        except (Stop, KeyboardInterrupt) as e:
            pool.shutdown(wait=True, cancel_futures=True)
            sys.exit(f"止まりました。{e}" if isinstance(e, Stop) else "止めました。続きは同じコマンドで。")
        print(f"{len(PLAN)}回が終わりました。次は `pack` です。")
    else:
        got = [json.loads(p.read_text()) for p in sorted(runs.glob("*.json"))]
        kinds = {}
        for r in got:
            kinds[r["outcome"]] = kinds.get(r["outcome"], 0) + 1
        out = a.out / f"ordinary-medium-{NAME}.tar.gz"
        with tarfile.open(out, "w:gz") as t:
            for p in [a.out / "probe.json", *sorted(runs.glob("*.json"))]:
                if p.exists():
                    t.add(p, p.relative_to(a.out))
        print(f"{len(got)}／{len(PLAN)}回　{kinds}　費用 約${sum(spent(r)[2] for r in got):.2f}（値引きなしの計算）\n渡すファイル：{out}")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        sys.exit(f"送れませんでした。{e}")
