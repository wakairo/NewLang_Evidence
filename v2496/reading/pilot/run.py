#!/usr/bin/env python3
"""AIの読解の予備（Cだけ、54回）を、サインイン済みの `claude -p` で走らせる。Python 3 の標準ライブラリだけ。

  python3 run.py check    何も送らない。版、サインイン、渡す文のSHA-256を確かめる
  python3 run.py probe    題材と無関係な小さな例を1回だけ送る
  python3 run.py pilot    54回。途中で止めても、同じコマンドで続きから
  python3 run.py score    何も送らない。採点して、本番へ進むかを出す

記録は OUT（既定は ~/pank-reading-pilot）に置く。"""
import argparse, collections, datetime, hashlib, json, os, pathlib, random, re, shutil, statistics, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
MODEL, EFFORT, MAX_OUTPUT, REPEATS, LINE = "claude-opus-5-6", "medium", 16000, 3, 0.20
OLDEST = (2, 1, 248)  # --restricted が入った版
SETTINGS = {"switchModelsOnFlag": False, "enableArtifact": False, "autoMemoryEnabled": False}
KEEP = "HOME PATH USER LOGNAME SHELL LANG LC_ALL LC_CTYPE TERM TMPDIR CLAUDE_CONFIG_DIR CLAUDE_CODE_OAUTH_TOKEN HTTP_PROXY HTTPS_PROXY NO_PROXY http_proxy https_proxy no_proxy NODE_EXTRA_CA_CERTS SSL_CERT_FILE XDG_CONFIG_HOME XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS".split()


def environment():
    """必要なものだけを残す。鍵（ANTHROPIC_API_KEY など）と CLAUDE_CODE_EFFORT_LEVEL は、ここで落ちる"""
    env = {k: os.environ[k] for k in KEEP if k in os.environ}
    env |= {"CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(MAX_OUTPUT), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_DISABLE_ARTIFACT": "1", "DISABLE_AUTOUPDATER": "1"}
    test = os.environ.get("PILOT_TEST_SERVER")  # 偽のサーバーで試す時だけ。外の宛先は受け付けない
    if test:
        assert re.fullmatch(r"http://127\.0\.0\.1:\d+", test), test
        env |= {"ANTHROPIC_BASE_URL": test, "ANTHROPIC_API_KEY": "test", "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
    return env


def command(system):
    return ["claude", "-p", "--model", MODEL, "--effort", EFFORT, "--restricted", "--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence",
            "--settings", json.dumps(SETTINGS), "--system-prompt", system, "--output-format", "stream-json", "--verbose"]


sha = lambda b: hashlib.sha256(b).hexdigest()


def materials():
    """渡す文を読み、固定した SHA-256 と違えば止める"""
    want = dict(reversed(x.split("  ")) for x in (HERE / "PROMPTS.sha256").read_text().splitlines())
    got = {n: sha((HERE / n).read_bytes()) for n in want}
    if got != want or len(want) != 19:
        sys.exit("渡す文が、固定したSHA-256と違います。取り直してください。")
    return {n: (HERE / n).read_text() for n in want}


def parse(text, functions=None):
    """答えの文からJSONを取り出し、schema.json の形かを調べる。形が違えば None"""
    text = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*\n(.*)\n```", text, re.S)
    try:
        a = json.loads(fence[1] if fence else text)
    except ValueError:
        return None
    schema = json.loads((HERE.parent / "schema.json").read_text())

    def fits(v, s):
        if s["type"] == "object":
            return isinstance(v, dict) and set(v) == set(s["required"]) and all(fits(v[k], x) for k, x in s["properties"].items())
        if s["type"] == "array":
            return isinstance(v, list) and all(fits(x, s["items"]) for x in v)
        return isinstance(v, str) and v in s.get("enum", [v])
    return a if fits(a, schema) else None


def ask(prompt, system):
    """1回。新しい空のフォルダで、新しい claude -p を起動する。状態は done（結果に数える）、not_run（続きから走らせ直す）、invalid（条件が違うので止まる）"""
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    t = time.monotonic()
    folder = tempfile.mkdtemp(prefix="w")
    try:
        p = subprocess.run(command(system), input=prompt, capture_output=True, text=True, cwd=folder, env=environment(), timeout=1800)
        out, err, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out, err, code = (e.stdout or b"").decode(errors="replace"), "30分で打ち切り", None
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    events = []
    for line in out.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    judged = judge(events, code)
    keep = "type subtype model tools mcp_servers apiKeySource claude_code_version effort skills permissionMode".split()
    events = [{k: e[k] for k in keep if k in e} if e.get("subtype") == "init" else e for e in events]  # 手元のフォルダ名などは残さない
    record = {"started": started, "seconds": round(time.monotonic() - t, 1), "exit": code, "stderr": err[-2000:], "prompt_sha256": sha(prompt.encode()), "system_sha256": sha(system.encode()), "events": events}
    return record | judged


def judge(events, code):
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), None)
    result = next((e for e in reversed(events) if e.get("type") == "result"), None)
    said = [e for e in events if e.get("type") == "assistant"]
    if not init or not result:
        return {"state": "not_run", "why": "起動できないか、途中で切れた"}
    testing = "PILOT_TEST_SERVER" in os.environ
    wrong = []
    if init["tools"] or init.get("mcp_servers"):
        wrong.append(f"道具がある：{init['tools']} {init.get('mcp_servers')}")
    if init.get("apiKeySource") not in ("none", "oauth", None) and not testing:
        wrong.append(f"プランではなく鍵を使っている：{init['apiKeySource']}")
    if init["model"].split("[")[0] != MODEL:
        wrong.append(f"モデルが違う：{init['model']}")
    if init.get("effort") not in (None, EFFORT):
        wrong.append(f"effortが違う：{init['effort']}")
    if wrong:
        return {"state": "invalid", "why": "、".join(wrong)}
    stop = result.get("stop_reason")
    answered = {m for e in said for m in [e["message"].get("model")] if m and m != "<synthetic>"} | {m.split("[")[0] for m in result.get("modelUsage", {})}
    # 拒否と上限切れの時、claude -p は自動で「続きを」と頼み直す。頼み直しで出た答えは、計画の「走らせ直さない」に反するので使わない
    again = " ".join(json.dumps(e.get("message") or e.get("content") or "") for e in events if e.get("type") == "user" or e.get("subtype") == "informational")
    if result.get("num_turns", 1) > 1 or again:
        if result.get("api_error_status") in (401, 403, 429, 500, 502, 503, 529):
            return {"state": "not_run", "why": str(result.get("result"))[:300]}
        why = "拒否" if "safety classifier" in again or "safeguards" in again else "途中で切れた" if "token limit" in again else "頼み直しがあった"
        return {"state": "done", "outcome": why, "answer": None}
    if result.get("is_error") or result.get("subtype") != "success":
        cut = "max_output" in json.dumps(said[-1:]) or stop == "max_tokens" or "output token" in str(result.get("result"))
        refused = stop == "refusal" or "refusal" in json.dumps(said[-1:])
        if cut or refused:
            return {"state": "done", "outcome": "途中で切れた" if cut else "拒否", "answer": None}
        return {"state": "not_run", "why": str(result.get("result") or result.get("errors") or result.get("subtype"))[:300]}
    if answered - {MODEL}:
        return {"state": "invalid", "why": f"別のモデルが答えた：{sorted(answered)}"}
    if stop == "max_tokens":
        return {"state": "done", "outcome": "途中で切れた", "answer": None}
    answer = parse(result.get("result", ""))
    return {"state": "done", "outcome": "答え" if answer else "形が違う", "answer": answer}


def usage(r):
    u = next((e for e in reversed(r["events"]) if e.get("type") == "result"), {}).get("usage", {})
    return sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")), u.get("output_tokens") or 0


def version():
    path = shutil.which("claude")
    if not path:
        sys.exit("claude が見つかりません。WSLの中で https://code.claude.com/docs/en/setup のとおりに入れてください。")
    text = subprocess.run(["claude", "--version"], capture_output=True, text=True, env=environment()).stdout.strip()
    number = tuple(map(int, re.match(r"(\d+)\.(\d+)\.(\d+)", text).groups()))
    if number < OLDEST:
        sys.exit(f"claude {text} は古いです。`claude update` をしてください（2.1.248以上）。")
    return text


def check():
    files = materials()
    print("claude の版：", version())
    print("渡す文：18個と、共通の指示1個。SHA-256は、固定したものと同じ。")
    n = sum(len(v) for k, v in files.items() if k.startswith("prompts/"))
    print(f"長さの合計：{n:,}文字（1回の平均 {n // 18:,}文字）")
    dropped = [k for k in os.environ if k.startswith("ANTHROPIC_") or k == "CLAUDE_CODE_EFFORT_LEVEL"]
    print("鍵や設定の環境変数で、この実行では外すもの：", "、".join(dropped) or "なし")
    if "PILOT_TEST_SERVER" not in os.environ:
        r = subprocess.run(["claude", "auth", "status"], capture_output=True, text=True, env=environment())
        try:
            s = json.loads(r.stdout)
            print("サインイン：", "済み" if s.get("loggedIn") else "まだ。`claude` を起動して /login をしてください", "／方法：", s.get("authMethod"), "／プラン：", s.get("subscriptionType"))
        except ValueError:
            print("サインイン：確かめられませんでした。", (r.stdout + r.stderr).strip()[:200])
    print("ここまで、何も送っていません。")


def show(r):
    i, o = usage(r)
    print(f"  {r['state']}　{r.get('outcome') or r.get('why')}　入力 {i:,}　出力 {o:,}　{r['seconds']}秒", flush=True)


def probe(out):
    files = materials()
    print("claude の版：", version(), "　題材と無関係な例を1回だけ送ります。")
    r = ask((HERE / "PROBE.txt").read_text(), files["SYSTEM.txt"])
    (out / "probe.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    show(r)
    if r["state"] == "done" and r["answer"]:
        (out / "probe.ok").write_text(version() + "\n")
        print("合格。次は `python3 run.py pilot` です。")
    else:
        sys.exit(f"合格していません。{out / 'probe.json'} をTrack Vに渡してください。")


def plan():
    """54回の順番。3周に分け、周ごとに無作為に並べる"""
    r, rows = random.Random(2496), []
    names = sorted(p.stem for p in (HERE / "prompts").glob("*.txt"))
    for k in range(REPEATS):
        r.shuffle(names)
        rows += [(n, k) for n in names]
    return rows


def pilot(out):
    files, now = materials(), version()
    ok = out / "probe.ok"
    if not ok.exists() or ok.read_text().strip() != now:
        sys.exit("先に `python3 run.py probe` を通してください（claude の版が変わった時も）。")
    runs = out / "runs"
    runs.mkdir(exist_ok=True)
    todo = [(n, k) for n, k in plan() if not (runs / f"{n}.{k}.json").exists()]
    print(f"残り {len(todo)}／{len(plan())}回。いつ止めても（Ctrl+C）、続きから再開できます。")
    for at, (n, k) in enumerate(todo, 1):
        print(f"[{at}/{len(todo)}]", end="", flush=True)
        r = ask(files[f"prompts/{n}.txt"], files["SYSTEM.txt"]) | {"item": n, "repeat": k, "claude": now}
        show(r)
        if r["state"] == "done":  # 書き終えてから名前を付ける。途中で止めても、壊れた記録が残らない
            tmp = runs / "tmp"
            tmp.write_text(json.dumps(r, ensure_ascii=False))
            tmp.rename(runs / f"{n}.{k}.json")
            continue
        with open(out / "not_run.jsonl", "a") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        if r["state"] == "invalid":
            sys.exit("条件が計画と違うので止めました。この回は数えません。not_run.jsonl をTrack Vに渡してください。")
        sys.exit("この回は「未実行」にしました。利用枠の上限なら、時間が来てから同じコマンドで続きを走らせてください。")
    print("54回が終わりました。次は `python3 run.py score` です。")


def score(out):
    materials()
    sys.path.insert(0, str(HERE.parent))
    from items import THEMES
    from score import grade
    where = {i["id"]: (t, i) for t in THEMES.values() for i in t["items"]}
    got = [json.loads(p.read_text()) for p in sorted((out / "runs").glob("*.json"))]
    cells, empty, lines = collections.defaultdict(list), collections.Counter(), []
    for r in got:
        if r["answer"] is None:
            empty[r["outcome"]] += 1
            continue
        g = grade(*where[r["item"]], r["answer"], "c", 1, False)
        cells[r["item"]].append(g)
    lines.append("項目\t重大度\t答えた回数\t見逃した回数\t惜しい\t誤警報")
    for i in sorted(where):
        if i in cells:
            c = cells[i]
            lines.append(f"{i}\t{where[i][1]['severity']}\t{len(c)}\t{sum(x['missed'] for x in c)}\t{sum(x['near'] for x in c)}\t{sum(x['false_alarms'] for x in c)}")
    for s in (1, 2):
        by = {i: statistics.fmean(x["missed"] for x in c) for i, c in cells.items() if where[i][1]["severity"] == s}
        theme = collections.defaultdict(list)
        for i, m in by.items():
            theme[i[:2]].append(m)
        if by:
            lines.append(f"重大度{s}の見逃し（項目の平均）\t{statistics.fmean(by.values()):.0%}\t題材ごと\t" + " ".join(f"{t}:{statistics.fmean(v):.0%}" for t, v in sorted(theme.items())))
    lines.append("答えなし\t" + ("、".join(f"{k} {v}" for k, v in empty.items()) or "0"))
    tokens = [usage(r) for r in got]
    if tokens:
        lines.append(f"入力トークン（中央値、合計）\t{statistics.median(a for a, _ in tokens):.0f}\t{sum(a for a, _ in tokens)}")
        lines.append(f"出力トークン（中央値、合計）\t{statistics.median(b for _, b in tokens):.0f}\t{sum(b for _, b in tokens)}")
        lines.append(f"時間（中央値の秒）\t{statistics.median(r['seconds'] for r in got):.0f}")
    if len(got) < len(plan()):
        lines.append(f"まだ {len(got)}／{len(plan())}回。判定は、全部終わってから。")
    else:
        ones = [statistics.fmean(x["missed"] for x in c) for i, c in cells.items() if where[i][1]["severity"] == 1]
        rate = statistics.fmean(ones) if ones else 0
        lines.append(f"判定\t重大度1の見逃しは {rate:.0%}。" + ("20%以上なので、このままの大きさで本番へ進める" if rate >= LINE else "20%未満なので、誤りは変えず、周りのコードを増やしてもう一度（2回まで）"))
    (out / "score.tsv").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if len(got) == len(plan()):
        shutil.make_archive(str(out) + "-result", "gztar", out)
        print(f"Track Vに渡すもの：{out}-result.tar.gz")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", "probe", "pilot", "score"])
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-reading-pilot")
    a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    check() if a.what == "check" else {"probe": probe, "pilot": pilot, "score": score}[a.what](a.out)
