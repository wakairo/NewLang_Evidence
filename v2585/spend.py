"""断られた後の費用を、「今は断らない」「前の回でもう知らせられる」「残る」に分ける（#2568、第19回）。出すのは数だけ
  python3 spend.py A_DIR B_DIR CORPUS.json COMPILER     （引数は causes.py と同じ）
知らせられる  その行が前の版にもう有り、候補が --errors=some で、前の版でその行を指した物。作者が全部1度で直せた時に減る分で、上限"""
import collections, json, pathlib, sys
sys.dont_write_bytecode = True
import causes, replay
PUBLIC = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 25, 36]  # 公開の試験Aの「確かめが無い」


def main(a, b, corpus, compiler):
    a, b = pathlib.Path(a), pathlib.Path(b)
    bs = dict(zip(("B 2", "B 1"), [q for q in sorted(b.glob("b/*")) if ".pank." in q.name]))
    t, n, rows = collections.defaultdict(lambda: [0, 0, 0.0]), 0, []
    for r in json.loads(pathlib.Path(corpus).read_text()):
        nm, S = r["name"], r["snaps"]
        ds = [json.loads((a / (nm[2:] + ".json")).read_text())] if nm[0] == "A" else [json.loads((bs[nm] / f"0.{w}.json").read_text()) for w in ("author", "fix")] if nm in bs else []
        sp = [s for d in ds for s in causes.spans(d)] or [None] * len(S)
        said = [replay.run(compiler, s["src"], "--errors=some") for s in S]
        back = replay.steps([s["src"] for s in S])
        for j, s in enumerate(S):
            if s["ok"]:
                continue
            code = causes.re.findall(r"error\(\w+\)\[([\w-]+)\]", s["was"])[0]
            kind = next((k for k, v in causes.KINDS.items() if v == code or isinstance(v, list) and n in v), "コードの誤り")
            line = (replay.diags(s["was"]) or [(None, 0)])[0][0]
            l, i, told, old = line, j, False, False
            while line and i and l in back[i]:
                l, i, old = back[i][l], i - 1, True
                told |= l in {d[0] for d in said[i]["diags"]}
            one = replay.run(compiler, s["src"])  # causes.py と同じく、1つだけ返す時で見る
            now = kind != "試験の道具" and (one["ok"] or line is not None and line not in {d[0] for d in one["diags"]})
            how = "道具" if kind == "試験の道具" else "今は断らない" if now else "前に知らせられる" if told else "残る"
            if n in PUBLIC:
                rows.append((n, nm, j + 1, "元からの行" if old else "書いたばかりの行", how, sp[j] and round(sp[j][3], 5), sp[j] and sp[j][2]))
            for k in (kind.split("：")[0], "合計"):
                for h in (how, "全部"):
                    x = t[k, h]; x[0] += 1
                    if sp[j]:
                        x[1] += sp[j][2]; x[2] += sp[j][3]
            n += 1
    ks = list(dict.fromkeys(k for k, _ in t))
    print("| 種類 | " + " | ".join(("全部", "今は断らない", "前に知らせられる", "残る", "道具")) + " |（回数／出力トークン／ドル）")
    for k in ks:
        print("|", k, "|", " | ".join("{}／{}／{:.4f}".format(*t[k, h]) for h in ("全部", "今は断らない", "前に知らせられる", "残る", "道具")), "|")
    for x in rows:
        print(x)


if __name__ == "__main__":
    main(*sys.argv[1:])
