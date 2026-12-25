#!/usr/bin/env python3
"""「調べなくてよい」と伝えると、読む費用がどれだけ減るか。計画は ../PLAN_COST.md の実験1。

  python3 run_saving.py check    何も送らない
  python3 run_saving.py luna     gpt-6-luna で300回（約$0.5）。止めても、同じコマンドで続きから
  python3 run_saving.py sol      gpt-6.2-sol で90回（約$1.3）
  python3 run_saving.py score    何も送らない。集計し、渡すファイルを作る

鍵は、環境変数 PANK_PILOT_OPENAI_KEY から読むだけ。記録は ~/pank-reading-saving に置く。"""
import argparse, collections, concurrent.futures, json, math, pathlib, random, statistics as st, sys, tarfile
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "pilot"), str(HERE.parent)]
import run, run_openai as o
from items import THEMES
from score import grade

# 名前: (モデル, 回数, 見積もりに使う入力の単価, 出力の単価, 費用の上限, 集計に使う入力の単価)。2026-12-25の一覧、100万トークンあたりのドル
MODELS = {"luna": ("gpt-6-luna", 10, .125, .5, 3, .1), "sol": ("gpt-6.2-sol", 3, 2.5, 10, 16, 2)}
CONDITIONS = ("none", "tools", "proved")
WHERE = {i["id"]: (t, i) for t in THEMES.values() for i in t["items"]}


def materials():
    want = dict(reversed(l.split("  ")) for l in (HERE / "PROMPTS.sha256").read_text().splitlines())
    if len(want) != 30 or any(run.sha((HERE / n).read_bytes()) != h for n, h in want.items()):
        sys.exit("渡す文が、固定したSHA-256と違います。取り直してください。")
    return {pathlib.Path(n).stem: (HERE / n).read_text() for n in want}


def plan(repeats):
    r, names, rows = random.Random(2512), sorted(materials()), []
    for k in range(repeats):
        r.shuffle(names)
        rows += [(n, k) for n in names]
    return rows


def send(out, name):
    model, repeats, price_in, price_out, limit, _ = MODELS[name]
    o.MODEL = model
    files, system, runs = materials(), run.materials()["SYSTEM.txt"], out / name
    runs.mkdir(parents=True, exist_ok=True)
    todo = [(n, k) for n, k in plan(repeats) if not (runs / f"{n}.{k}.json").exists()]
    top = sum(len(files[n] + system) * price_in + run.MAX_OUTPUT * price_out for n, _ in todo) / 1e6
    if top > limit:
        sys.exit(f"費用の上限が${limit}を超えるので、送りません。")
    print(f"{model}　残り {len(todo)}／{30 * repeats}回。全部が出力の上限まで行っても約${top:.1f}。いつ止めても（Ctrl+C）、続きから再開できます。", flush=True)

    def one(x):
        r = o.ask(files[x[0]], system) | {"item": x[0], "repeat": x[1]}
        run.save(runs / f"{x[0]}.{x[1]}.json", r)
        return r
    pool, refused = concurrent.futures.ThreadPoolExecutor(4), 0
    jobs = [pool.submit(one, x) for x in todo]
    try:
        for at, j in enumerate(concurrent.futures.as_completed(jobs), 1):
            r = j.result()
            o.show(f"[{at}/{len(todo)}]", r)
            refused += "refused" in r["message"]
            if refused >= 3:
                raise o.Stop("安全性の検査で3回断られました。ここで止めます。Track Vに知らせてください。")
    except o.Stop as e:
        pool.shutdown(wait=True, cancel_futures=True)
        sys.exit(f"止まりました。{e}\n直してから、同じコマンドで続けられます。")
    except KeyboardInterrupt:
        print("\n止めています。送った分が返るのを待ちます。", flush=True)
        pool.shutdown(wait=True, cancel_futures=True)
        sys.exit("止めました。続きは同じコマンドで。")
    print(f"終わりました。次は `python3 {sys.argv[0]} score` です。")


def compare(cells, a, b, value):
    """項目ごとの b÷a の比を、題材ごとに平均（対数）。題材を引き直した95%の幅"""
    by = collections.defaultdict(list)
    for item in {i for i, _ in cells}:
        x, y = (st.fmean(value(r) for r in cells[item, c]) for c in (a, b))
        by[item[:2]].append(math.log(y / x))
    themes = [st.fmean(v) for _, v in sorted(by.items())]
    r = random.Random(2512)
    draws = sorted(st.fmean(r.choices(themes, k=len(themes))) for _ in range(4000))
    return math.exp(st.fmean(themes)), math.exp(draws[100]), math.exp(draws[3899]), " ".join(f"{t}:{math.exp(st.fmean(v)):.2f}" for t, v in sorted(by.items()))


def score(out):
    lines = []
    for name, (model, repeats, _, price_out, _, price_in) in MODELS.items():
        got = [json.loads(p.read_text()) for p in sorted((out / name).glob("*.json"))]
        if not got:
            continue
        lines.append(f"== {model}　{len(got)}／{30 * repeats}回　答えなし {sum(r['answer'] is None for r in got)}")
        got = [r for r in got if r["answer"]]
        cells = collections.defaultdict(list)
        for r in got:
            item, c = r["item"].split(".")
            cells[item, c].append(r)
        if len(cells) < 30:
            lines.append("まだ足りない項目があります。")
            continue
        think = lambda r: r["message"]["usage"]["output_tokens_details"]["reasoning_tokens"] + 1
        dollar = lambda r: (o.usage(r)[0] * price_in + o.usage(r)[1] * price_out) / 1e6  # キャッシュの値引きは入れない
        lines.append("条件\t考えた（項目の平均の中央値）\t出力\t1回の費用\t誤りの見逃し\t正しい変更を止めた\t正しい変更への指摘")
        for c in CONDITIONS:
            of = lambda f: st.median(st.fmean(f(r) for r in v) for (_, k), v in cells.items() if k == c)
            bad = [grade(*WHERE[i], r["answer"], "c", 1, False) for (i, k), v in cells.items() if k == c and not WHERE[i][1]["correct"] for r in v]
            good = [grade(*WHERE[i], r["answer"], "c", 1, False) for (i, k), v in cells.items() if k == c and WHERE[i][1]["correct"] for r in v]
            lines.append(f"{c}\t{of(think):.0f}\t{of(lambda r: o.usage(r)[1]):.0f}\t{of(dollar) * 100:.3f}セント\t{sum(x['missed'] for x in bad)}/{len(bad)}\t{sum(x['wrong_decision'] for x in good)}/{len(good)}\t{sum(x['false_alarms'] for x in good)}")
        lines.append("比べ方\t何を\t比\t題材を単位にした95%の幅\t題材ごと")
        for a, b in (("none", "proved"), ("none", "tools"), ("tools", "proved")):
            for label, f in (("考えたトークン", think), ("費用", dollar)):
                m, lo, hi, each = compare(cells, a, b, f)
                lines.append(f"{b}÷{a}\t{label}\t{m:.2f}\t{lo:.2f}〜{hi:.2f}\t{each}")
    (out / "score.tsv").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    with tarfile.open(str(out) + "-result.tar.gz", "w:gz") as t:
        for p in [*sorted(out.glob("*/*.json")), out / "score.tsv"]:
            t.add(p, p.relative_to(out))
    print(f"Track Vに渡すもの：{out}-result.tar.gz")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", *MODELS, "score"])
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-reading-saving")
    a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.what == "check":
        print(f"渡す文：{len(materials())}個。固定したものと同じです。鍵：{'あり' if o.KEY else 'まだ'}。何も送っていません。")
    elif a.what == "score":
        score(a.out)
    elif not o.KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    else:
        send(a.out, a.what)
