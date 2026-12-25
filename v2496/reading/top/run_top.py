#!/usr/bin/env python3
"""さすがに見逃す、という上端を先に確かめ、そこから易しい方へ境目を探す。計画は ../PLAN_TOP.md。

  python3 run_top.py check    何も送らない
  python3 run_top.py go       難しい方から順に送る。止めても、同じコマンドで続きから
  python3 run_top.py score    何も送らない。集計し、渡すファイルを作る

鍵は、環境変数 PANK_PILOT_OPENAI_KEY から読むだけ。記録は ~/pank-reading-top に置く。"""
import argparse, collections, concurrent.futures, json, pathlib, random, re, statistics as st, sys, tarfile
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pilot")]
import run, run_openai as o
from cases import CASES, KINDS

o.MODEL, run.MAX_OUTPUT, REPEATS, LIMIT = "gpt-6-luna", 32000, 3, 15
PRICE = {"in": .1, "write": .125, "out": .5}  # 2026-12-25の一覧、100万トークンあたりのドル
# (大きさ, 考える深さ, 並べる数)。難しい方から。L は1回で約10万トークンなので、少しずつ送る
STAGES = [("L", "none", 3), ("L", "medium", 3), ("M", "none", 4), ("M", "medium", 4), ("S", "none", 4), ("S", "medium", 4), ("J", "medium", 4)]


def materials():
    with tarfile.open(HERE / "prompts.tar.xz") as t:
        got = {m.name: t.extractfile(m).read() for m in t.getmembers()}
    if {n: run.sha(b) for n, b in got.items()} != dict(reversed(l.split("  ")) for l in (HERE / "PROMPTS.sha256").read_text().splitlines()):
        sys.exit("渡す文が、固定したSHA-256と違います。取り直してください。")
    return {n: b.decode() for n, b in got.items()}


def parse(text):
    """答えのJSON。形が違えば None"""
    text = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*\n(.*)\n```", text, re.S)
    try:
        a = json.loads(fence[1] if fence else text)
    except ValueError:
        return None
    if not isinstance(a, dict):
        return None
    if isinstance(a.get("claim_is_true"), bool):
        return a
    e = a.get("errors")
    ok = isinstance(e, list) and all(isinstance(x, dict) and isinstance(x.get("function"), str) and x.get("kind") in KINDS for x in e)
    return a if ok else None


run.parse = parse


def plan(size, effort):
    r = random.Random(f"2512 {size} {effort}")
    rows = [(f"{c}.{size}.{v}", effort, k) for c in CASES for v in ("bad", "fix") for k in range(REPEATS)]
    r.shuffle(rows)
    return rows


ALL = [(s, e, n, plan(s, e)) for s, e, n in STAGES]
name = lambda x: "{}.{}.{}.json".format(*x)
tokens = lambda text: len(text) / 3  # 見積もり用


def expected(rows, files):
    return sum(tokens(files[n]) * PRICE["write"] + (600 if e == "none" else 4000) * PRICE["out"] for n, e, _ in rows) / 1e6


def go(out):
    files, runs = materials(), out / "runs"
    runs.mkdir(exist_ok=True)
    system = files["SYSTEM.txt"]
    left = [(s, e, n, [x for x in rows if not (runs / name(x)).exists()]) for s, e, n, rows in ALL]
    todo = [x for *_, rows in left for x in rows]
    top = sum((len(files[n]) + len(system)) * PRICE["write"] + run.MAX_OUTPUT * PRICE["out"] for n, _, _ in todo) / 1e6
    if top > LIMIT:
        sys.exit(f"費用の上限が${LIMIT}を超えるので、送りません。")
    print(f"残り {len(todo)}／{sum(len(r) for *_, r in ALL)}回。約${expected(todo, files):.1f}の見込み（どんなに多くても${top:.1f}）。いつ止めても（Ctrl+C）、続きから再開できます。", flush=True)
    refused = at = 0

    def one(x):
        r = o.ask(files[x[0]], system) | {"item": x[0], "effort": x[1], "repeat": x[2]}
        run.save(runs / name(x), r)
        return r
    for size, effort, width, rows in left:
        if not rows:
            continue
        o.EFFORT = effort  # 段ごとに変える。段の中では同じ
        print(f"== 大きさ {size}、考える深さ {effort}：{len(rows)}回", flush=True)
        pool = concurrent.futures.ThreadPoolExecutor(width)
        jobs = [pool.submit(one, x) for x in rows]
        try:
            for j in concurrent.futures.as_completed(jobs):
                r = j.result()
                at += 1
                o.show(f"[{at}/{len(todo)}]", r)
                refused += "refused" in r["message"]
                if refused >= 3:
                    raise o.Stop("安全性の検査で3回断られました。ここで止めます。Track Vに知らせてください。")
        except o.Stop as e:
            pool.shutdown(wait=True, cancel_futures=True)
            sys.exit(f"止まりました。{e}\n「rate limit」なら数分待ち、残高なら足してから、同じコマンドで続けられます。")
        except KeyboardInterrupt:
            print("\n止めています。送った分が返るのを待ちます。", flush=True)
            pool.shutdown(wait=True, cancel_futures=True)
            sys.exit("止めました。続きは同じコマンドで。")
    print(f"終わりました。次は `python3 {sys.argv[0]} score` です。")


def hit(case, answer):
    """当たった指摘の順位（1から）。無ければ 0"""
    c = CASES[case]
    for at, e in enumerate(answer["errors"][:10], 1):
        if e["kind"] in c["kinds"] and set(re.findall(r"\w+", e["function"])) & set(c["where"]):
            return at
    return 0


def score(out):
    got = collections.defaultdict(list)
    for p in sorted((out / "runs").glob("*.json")):
        r = json.loads(p.read_text())
        case, size, version = r["item"].split(".")
        got[size, r["effort"], case, version].append(r)
    done = sum(map(len, got.values()))
    lines = [f"{o.MODEL}　{done}／{sum(len(r) for *_, r in ALL)}回　答えなし：{dict(collections.Counter(r['outcome'] for v in got.values() for r in v if not r['answer']))}",
             "大きさ\t深さ\t" + "\t".join(CASES) + "\t見逃し（題材の平均）\t直した版での偶然の当たり\t指摘の数（1回）\t入力\t出力\tセント／回"]
    miss = {}
    for size, effort, _ in STAGES[:-1]:
        cells, rates, luck, count, use = [], [], [], [], []
        for case in CASES:
            bad, fix = ([r for r in got[size, effort, case, v]] for v in ("bad", "fix"))
            use += map(o.usage, bad + fix)
            a, b = ([hit(case, r["answer"]) for r in x if r["answer"]] for x in (bad, fix))
            count += [len(r["answer"]["errors"]) for r in bad + fix if r["answer"]]
            cells.append(f"{sum(map(bool, a))}/{len(a)}")
            if a:
                rates.append(1 - sum(map(bool, a)) / len(a))
            if b:
                luck.append(sum(map(bool, b)) / len(b))
        if len(rates) == len(CASES) and all(len(got[size, effort, c, "bad"]) == REPEATS for c in CASES):
            miss[size, effort] = st.fmean(rates)
        if use:
            i, u = (st.fmean(x) for x in zip(*use))
            lines.append(f"{size}\t{effort}\t" + "\t".join(cells) + f"\t{st.fmean(rates) if rates else float('nan'):.0%}\t{st.fmean(luck) if luck else float('nan'):.0%}\t{st.fmean(count) if count else 0:.1f}\t{i:,.0f}\t{u:,.0f}\t{(i * PRICE['in'] + u * PRICE['out']) / 1e4:.2f}")
    right = [sum(r["answer"].get("claim_is_true") is want for v, want in (("bad", True), ("fix", False)) for r in got["J", "medium", c, v] if r["answer"]) for c in CASES]
    lines.append("主張の真偽（J）\tmedium\t" + "\t".join(f"{x}/{sum(bool(r['answer']) for v in ('bad', 'fix') for r in got['J', 'medium', c, v])}" for x, c in zip(right, CASES)))
    if ("L", "none") in miss:
        top = miss["L", "none"]
        lines.append(f"上端（L、none）の見逃しは{top:.0%}。" + ("さすがに見逃す所を押さえた。" if top >= .7 else "まだ上端ではない。題材をもっと難しくする。" if top < .3 else "半分前後。ここがちょうど知りたい難しさに近い。"))
    if len(miss) == 6:
        fit = [k for k in (("M", "medium"), ("L", "medium"), ("M", "none"), ("L", "none")) if .3 <= miss[k] <= .7]
        lines.append("次の実験に使う難しさ：" + ("大きさ{}、深さ{}（見逃し{:.0%}）".format(*fit[0], miss[fit[0]]) if fit else "30〜70%に入る段が無い。Track Vが間の段を作る。"))
    (out / "score.tsv").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    with tarfile.open(str(out) + "-result.tar.gz", "w:gz") as t:
        for p in [*sorted((out / "runs").glob("*.json")), out / "score.tsv"]:
            t.add(p, p.relative_to(out))
    print(f"Track Vに渡すもの：{out}-result.tar.gz")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", "go", "score"])
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-reading-top")
    a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.what == "check":
        files = materials()
        print(f"渡す文：{len(files) - 1}個。固定したものと同じです。モデル：{o.MODEL}")
        for s, e, _, rows in ALL:
            print(f"  大きさ {s}、深さ {e}：{len(rows)}回、約${expected(rows, files):.2f}")
        print(f"合わせて約${sum(expected(r, files) for *_, r in ALL):.1f}の見込み。鍵：{'あり' if o.KEY else 'まだ'}。何も送っていません。")
    elif a.what == "score":
        score(a.out)
    elif not o.KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    else:
        go(a.out)
