#!/usr/bin/env python3
"""2つ目のモデル（OpenAI）の予備。計画は ../PLAN_OPENAI.md。題材、数え方、採点は run.py と同じものを使う。

  python3 run_openai.py check    何も送らない
  python3 run_openai.py probe    題材と無関係な小さな例を1回だけ送る（1円前後）
  python3 run_openai.py pilot    54回を4つずつ並べて送る。止めても、同じコマンドで続きから
  python3 run_openai.py score    何も送らない

鍵は、環境変数 PANK_PILOT_OPENAI_KEY から読むだけ。記録は ~/pank-reading-pilot-openai に置く。"""
import argparse, concurrent.futures, json, os, pathlib, sys, time, urllib.error, urllib.request
import run

MODEL, EFFORT = "gpt-6.2-sol", "medium"
IN, OUT, LIMIT = 2.5e-6, 10e-6, 15  # 2026-12-25の一覧（ドル）。入力は、キャッシュ書込みの高い方で数える
run.NOTE = "表の普通の単価で計算"
KEY = run.KEY = os.environ.get("PANK_PILOT_OPENAI_KEY", "").strip()
BASE = run.TEST or "https://api.openai.com"
run.cost = cost = lambda i, o: i * IN + o * OUT
run.usage = usage = lambda r: (r["message"]["usage"]["input_tokens"], r["message"]["usage"]["output_tokens"])


class Stop(Exception):
    """続けても同じ理由で断られる（鍵、残高、利用の制限）"""


def call(prompt, system):
    body = {"model": MODEL, "reasoning": {"effort": EFFORT}, "max_output_tokens": run.MAX_OUTPUT, "store": False, "instructions": system, "input": prompt}
    for n in range(5):
        q = urllib.request.Request(BASE + "/v1/responses", json.dumps(body, ensure_ascii=False).encode(), {"authorization": "Bearer " + KEY, "content-type": "application/json"}, method="POST")
        try:
            with run.OPENER.open(q, timeout=1200) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            try:
                err = json.loads(text)["error"]
            except (ValueError, KeyError, TypeError):
                err = {"code": None, "message": text[:300]}
            why = f"{e.code} {err.get('code')}：{err.get('message')}".replace(KEY, "（鍵）")
            if err.get("code") == "cyber_policy":
                return {"refused": why}
            if err.get("type") == "insufficient_quota" or str(err.get("code")).endswith(("_exhausted", "_limit_exceeded", "insufficient_quota")) and err.get("code") != "rate_limit_exceeded" or e.code not in (408, 429, 500, 502, 503, 504) or n == 4:
                raise Stop(why) from None
        except OSError as e:
            if n == 4:
                raise Stop(str(e).replace(KEY, "（鍵）")) from None
        time.sleep(min(60, run.WAIT * 2 ** n))


def judge(m):
    if "refused" in m:
        return {"state": "done", "outcome": "拒否", "answer": None, "message": m | {"usage": {"input_tokens": 0, "output_tokens": 0}}}
    if m["model"] != MODEL and not m["model"].startswith(MODEL + "-20"):  # 日付の付いた版の名前は、同じモデル
        raise Stop(f"別のモデルが答えた：{m['model']}")
    parts = [c for o in m["output"] if o["type"] == "message" for c in o["content"]]
    reason = (m.get("incomplete_details") or {}).get("reason")
    if any(c["type"] == "refusal" for c in parts) or reason == "content_filter":
        return {"state": "done", "outcome": "拒否", "answer": None, "message": m}
    if m["status"] == "incomplete":
        return {"state": "done", "outcome": "途中で切れた", "answer": None, "message": m}
    if m["status"] != "completed":
        raise Stop(f"サーバーの失敗：{m.get('error')}")
    answer = run.parse("".join(c["text"] for c in parts if c["type"] == "output_text"))
    return {"state": "done", "outcome": "答え" if answer else "形が違う", "answer": answer, "message": m}


def ask(prompt, system):
    at, t = run.now(), time.monotonic()
    return {"at": at, "prompt_sha256": run.sha(prompt.encode()), "system_sha256": run.sha(system.encode())} | judge(call(prompt, system)) | {"seconds": round(time.monotonic() - t, 1)}


def show(name, r):
    i, o = usage(r)
    print(f"  {name}　{r['outcome']}　入力 {i:,}　出力 {o:,}　{r['seconds']}秒", flush=True)


def check(out):
    files = run.materials()
    n = sum(len(v) + len(files["SYSTEM.txt"]) for k, v in files.items() if k.startswith("prompts/")) * run.REPEATS
    print("渡す文：18個と、共通の指示1個。SHA-256は、固定したものと同じ（Claudeに渡すものと同じ文）。")
    print(f"モデル：{MODEL}　費用の上限：約${cost(n, run.MAX_OUTPUT * 54):.1f}。ふつうは${cost(n, 4000 * 54):.0f}前後の見込み")
    print("鍵（PANK_PILOT_OPENAI_KEY）：", "あり" if KEY else "まだ")
    print("ここまで、何も送っていません。")


def probe(out):
    r = ask((run.HERE / "PROBE.txt").read_text(), run.materials()["SYSTEM.txt"])
    run.save(out / "probe.json", r)
    show("小さな例", r)
    if not r["answer"]:
        sys.exit(f"合格していません。{out / 'probe.json'} をTrack Vに渡してください。")
    print(f"合格。次は `python3 {sys.argv[0]} pilot` です。")


def pilot(out):
    files, runs = run.materials(), out / "runs"
    if not (out / "probe.json").exists() or not json.loads((out / "probe.json").read_text()).get("answer"):
        sys.exit(f"先に `python3 {sys.argv[0]} probe` を通してください。")
    runs.mkdir(exist_ok=True)
    todo = [(n, k) for n, k in run.plan() if not (runs / f"{n}.{k}.json").exists()]
    top = cost(sum(len(files[f"prompts/{n}.txt"] + files["SYSTEM.txt"]) for n, _ in todo), run.MAX_OUTPUT * len(todo))
    if top > LIMIT:
        sys.exit(f"費用の上限が${LIMIT}を超えるので、送りません。")
    print(f"残り {len(todo)}／54回。費用は多くても約${top:.1f}。いつ止めても（Ctrl+C）、続きから再開できます。", flush=True)

    def one(x):
        r = ask(files[f"prompts/{x[0]}.txt"], files["SYSTEM.txt"]) | {"item": x[0], "repeat": x[1]}
        run.save(runs / f"{x[0]}.{x[1]}.json", r)
        return r
    pool = concurrent.futures.ThreadPoolExecutor(4)
    jobs = [pool.submit(one, x) for x in todo]
    try:
        refused = 0
        for at, j in enumerate(concurrent.futures.as_completed(jobs), 1):
            r = j.result()
            show(f"[{at}/{len(todo)}]", r)
            refused += "refused" in r["message"]
            if refused >= 3:
                raise Stop("安全性の検査で3回断られました。組織の利用が制限されないよう、ここで止めます。Track Vに知らせてください。")
    except Stop as e:
        pool.shutdown(wait=True, cancel_futures=True)
        sys.exit(f"止まりました。{e}\n送れなかった回は数えていません。直してから、同じコマンドで続けられます。")
    except KeyboardInterrupt:
        print("\n止めています。送った分が返るのを待ちます（もう一度 Ctrl+C で、待たずに終わる）。", flush=True)
        pool.shutdown(wait=True, cancel_futures=True)
        sys.exit("止めました。続きは同じコマンドで。")
    print(f"54回が終わりました。次は `python3 {sys.argv[0]} score` です。")


def score(out):
    run.score(out)
    print("この「判定」は参考です。本番の大きさは、Claudeの予備だけで決めます（../PLAN_OPENAI.md）。")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", "probe", "pilot", "score"])
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-reading-pilot-openai")
    a = a.parse_args()
    if a.what in ("probe", "pilot") and not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    a.out.mkdir(parents=True, exist_ok=True)
    try:
        {"check": check, "probe": probe, "pilot": pilot, "score": score}[a.what](a.out)
    except Stop as e:
        sys.exit(f"送れませんでした。{e}")
