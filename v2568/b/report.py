#!/usr/bin/env python3
"""run.py の結果をまとめる。  report.py DIR（例：~/pank-new/main）
良し悪しは決めない。数を並べ、人が読んで決める所を挙げる。"""
import collections, json, pathlib, statistics, sys

WHAT = {"memory": "メモリ", "leak": "解放漏れ", "result": "結果", "stop": "止まる", "time": "時間", "cut": "途中で打ち切り"}


def load(root):
    out = collections.defaultdict(dict)
    for p in sorted(root.glob("*/[0-9]*.json")):
        k, w = p.name.split(".")[:2]
        out[tuple(p.parent.name.rsplit(".", 2))][int(k), w] = json.loads(p.read_text())
    return out


def score(g):
    """残った誤り：種類ごとに、落ちた試験の名前の数。誤りの数そのものではない"""
    if not g:
        return "無し"
    if not g.get("built"):
        return "断られた" if not g.get("accepted") else "組み立たない"
    # ASan の回は、範囲外の後の結果の食い違いも出す。同じ誤りを2度数えないよう、種類は並べるだけにする
    return "、".join(f"{WHAT.get(k, k)}{len(v)}" for k, v in sorted(g["by_name"].items())) or "0"


def main(root):
    runs = load(root)
    whole = {j: r for j, r in runs.items() if any(w == "speed" for _, w in r)}
    print(f"# {root.name}：最後まで終わった {len(whole)}本／始めた {len(runs)}本\n")
    print("| 要求 | 組 | 回 | 段 | 初稿 | 関門の後 | 点検の後 | 関門に出した回数 | 指摘（本当／違う／要求の外／人が読む） | 作る・変える $ | 点検 $ | 直す $ |\n| --- | --- | --- | ---: | --- | --- | --- | ---: | --- | ---: | ---: | ---: |")
    total, read = collections.defaultdict(lambda: collections.defaultdict(float)), []
    for (card, arm, rep), r in sorted(runs.items()):
        for k in sorted({k for k, _ in r}):
            g = lambda w: r.get((k, w), {})
            a, f = g("author"), g("fix")
            said = collections.Counter(c["answer"] for c in g("confirm") or [])
            c1, c2, c3 = a.get("cost", 0), sum(g(f"review{n}").get("cost", 0) for n in (1, 2)), f.get("cost", 0)
            print(f"| {card} | {arm} | {rep} | {k} | {score(g('score_first'))} | {score(g('score_gate'))} | {score(g('score_end'))} | {len(a.get('checks', []))} | {said['true']}／{said['false']}／{said['outside']}／{said['read']} | {c1:.2f} | {c2:.2f} | {c3:.2f} |")
            if (card, arm, rep) in whole:
                t = total[card, arm]
                t["最初に作る" if not k else "変える"] += c1; t["点検"] += c2; t["点検の後に直す"] += c3; t["資料（KB）"] += sum(g(w).get("manual_bytes", 0) for w in ("author", "review1", "review2", "fix")) / 1000
            e = g("score_end")
            if e and not e.get("pass"):
                read.append(f"- {card}.{arm}.{rep} 段{k}：点検の後に残った。{score(e)}　例：{', '.join(sorted({n for v in e.get('by_name', {}).values() for n in v})[:4])}")
            for n, q in enumerate(g("confirm") or []):
                if q["answer"] == "read":
                    read.append(f"- {card}.{arm}.{rep} 段{k}：指摘{n + 1}は、流して決められない（{q['text'][:60]}）")
    print("\n## 費用（最後まで終わった本。要求ごと、組ごとの合計、ドル）\n")
    keys = ("最初に作る", "変える", "点検", "点検の後に直す", "資料（KB）")
    print("| 要求 | 組 | " + " | ".join(keys) + " | 合計 |\n| --- | --- |" + " ---: |" * (len(keys) + 1))
    for (card, arm), t in sorted(total.items()):
        print(f"| {card} | {arm} | " + " | ".join(f"{t[k]:.2f}" for k in keys) + f" | {sum(t[k] for k in keys[:4]):.2f} |")
    print("\n## 点検役が、契約ごとに答えた事（点検役2人、全部の段。「この変更で壊れえた」と答えた物だけ）\n")
    hows = ("a tool refuses a violation", "the program checks it when it runs", "tests only", "I read the code", "I could not decide")
    print("| 組 | 道具が断る | 動かした時に確かめる | 試験だけ | 読んだ | 決められない |\n| --- |" + " ---: |" * 5)
    for arm in ("c", "pank"):
        n = collections.Counter(q["how"] for (_, x, _), r in runs.items() if x == arm for (_, w), v in r.items() if w.startswith("review") for q in v.get("promises") or [] if q["affected"])
        print(f"| {arm} | " + " | ".join(str(n[h]) for h in hows) + " |")
    print("\n**これは点検役の自己申告。** 本当に道具が断るかは、契約を1つずつ壊して確かめる（PLAN.md の5）。")
    print("\n## 速さとメモリ（最後の版、-O3、Pank÷C）\n")
    for (card, arm, rep), r in sorted(whole.items()):
        if arm != "c" or (card, "pank", rep) not in whole:
            continue
        a, b = (next(v for (_, w), v in x.items() if w == "speed") for x in (r, whole[card, "pank", rep]))
        rows = [f"{cc} {n}：時間 {b[cc][n]['ns'] / v['ns']:.2f}、メモリ {b[cc][n]['bytes'] / max(1, v['bytes']):.2f}" for cc in a if cc in b for n, v in a[cc].items() if v["ns"] and b[cc].get(n, {}).get("ns")]
        print(f"- {card}.{rep}　" + ("／".join(rows) or "比べられない（どちらかが動かない）"))
    print("\n## 人が読んで決める所\n\n「残った誤り」の列は、落ちた試験の名前の数。**1つの誤りが何件も落とすので、誤りの数は、2人が別々に読んでまとめる。**\n")
    print("\n".join(read) or "無し")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).expanduser())
