"""断られた82回を、原因ごとに、回数・場所・題材・追加のトークンと費用・最後の成否で並べる（#2568）。出すのは数だけ。外へは何も送らない。
  python3 causes.py A_DIR B_DIR CORPUS.json COMPILER
A_DIR、B_DIR は試験A、Bの記録を開いた所、CORPUS は corpus.py の出力（全12本。公開しない）。
追加の費用  断られた後、次の検査を頼むまで（無ければその段の終わりまで）の応答の合計。その間に、ほかの直しもしていれば、それも入る。
            試験Bの点検役と、直す役が最初の検査を頼むまでは入れない。一時チャットは、トークンの記録が無い
場所        同じ行（前の版から1文字も変わらない行）が同じ番号で続けて断られた分と、SAME に書いた組を、1つと数える"""
import collections, json, pathlib, re, sys
sys.dont_write_bytecode = True
import replay
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "v2568"))
import wallet
# 断られた順（A の8本、B の2、1、チャットの1、2）の番号から、原因へ。分け方は #2568 の82回の分類（issuecomment-8116876338）と同じ
KINDS = {
    "上限：証明の探索": [73, 74, 75],
    "上限：検査の大きさ（4096個の値）": [80, 81],
    "書き方：1つの式に演算子が2つ": [0, 1, 2, 16, 17, 19, 26, 27, 28, 29, 30, 31, 33, 34, 42],
    "書き方：assert の中の計算と len": [44, 45, 47, 68, 72],
    "書き方：bool どうしの ==": [15, 79],
    "書き方：! での否定": [14, 35],
    "書き方：nonnull の場所": [18, 57],
    "書き方：くり返しの入れ子": [20],
    "書き方：くり返しの終わり方": [13],
    "書き方：else if": [37],
    "書き方：let mut": [32],
    "書き方：要素の欄を直に読む": [78],
    "確かめが無い：和・差・積": [3, 5, 6, 8, 9, 10, 11, 36, 41, 62, 63, 64, 65, 67, 69, 70, 71, 76, 77],
    "確かめが無い：型の変換": [4, 7, 25, 66],
    "確かめが無い：配列の範囲と長さ": [12, 46],
    "コードの誤り": None,  # 残り
    "断ってよい：くり返しの中の割り算": [21, 22, 23, 24],
    "仕様で決められない：assert(false) の先": [61],
    "試験の道具": "EXTERN-HEADER",
}
SAME = [{21, 22, 23, 24}, {73, 74, 75}, {80, 81}]
CARD = {"B 1": "B1", "B 2": "B2", "chat 1": "B1", "chat 2": "B2"}  # 一時チャットは、試験Bと同じ要求


def words(text):
    """最初の診断に付く言葉の種類。fix は書ける形、needed は足りない条件の式"""
    head = text.split("error(")[1] if "error(" in text else ""
    return "fix" if re.search(r"note: (likely )?fix:", head) else "needed" if "note: needed here:" in head else "無し"


def spans(rec):
    """検査ごとに、その後の応答の (入力, 控え, 出力, 費用, 応答の数, 次の検査まで届いたか)"""
    out, now = [], None
    for e in rec["log"]:
        u = e["usage"]
        i, c, o = u["input_tokens"], u["input_tokens_details"].get("cached_tokens", 0), u["output_tokens"]
        if now is not None:
            now[0] += i; now[1] += c; now[2] += o; now[4] += 1
            now[3] += wallet.cost("gpt-6-luna", u)
        for r in e.get("results") or (["PANK COMPILER（終わる時の関門）"] if "gate" in e else []):
            if isinstance(r, str) and r.startswith("PANK COMPILER"):
                if now is not None:
                    now[5] = True
                now = [0, 0, 0, 0.0, 0, False]; out.append(now)
    return out


def main(a, b, corpus, compiler):
    a, b = pathlib.Path(a), pathlib.Path(b)
    runs = json.loads(pathlib.Path(corpus).read_text())
    bs = dict(zip(("B 2", "B 1"), [q for q in sorted(b.glob("b/*")) if ".pank." in q.name]))
    items, final, n = [], {}, 0
    for r in runs:
        nm, snaps = r["name"], r["snaps"]
        if nm.startswith("A"):
            d = json.loads((a / (nm[2:] + ".json")).read_text())
            sp = spans(d)
            final[nm] = d["final"]["pass"]
            total = d["cost"]
        elif nm in bs:
            ds = [json.loads((bs[nm] / f"0.{w}.json").read_text()) for w in ("author", "fix")]
            sp = [s for d in ds for s in spans(d)]
            final[nm] = False  # 段0で組み立たず停止
            total = sum(d["cost"] for d in ds)
        else:
            sp, final[nm], total = [None] * len(snaps), True, None
        assert len(sp) == len(snaps), (nm, len(sp), len(snaps))
        back = replay.steps([s["src"] for s in snaps])
        prev = None
        for j, s in enumerate(snaps):
            if s["ok"]:
                continue
            code = (re.findall(r"error\(\w+\)\[([\w-]+)\]", s["was"]) or ["?"])[0]
            kind = next((k for k, v in KINDS.items() if v == code or isinstance(v, list) and n in v), "コードの誤り")
            line = (replay.diags(s["was"]) or [(None, None)])[0][0]
            same = prev and prev["kind"] == kind and prev["run"] == nm and (any({n, prev["n"]} <= g for g in SAME) or code == prev["code"] and (line is None or back[j].get(line) == prev["line"] and prev["j"] == j - 1))
            it = {"n": n, "j": j, "run": nm, "kind": kind, "code": code, "line": line, "cost": sp[j], "place": prev["place"] if same else n, "total": total}
            now = replay.run(compiler, s["src"])
            here = [d[1] for d in now["diags"] if d[0] == line]
            it["now"] = ("対象外" if kind == "試験の道具" else "丸ごと通る" if now["ok"] else "まだ断る" if not line or code in here or code.replace("-SOURCE", "") in here
                         else "別の理由" if here else "その行は通る")
            it["code2"] = now["diags"][:1]
            it["words"] = words(replay.run(compiler, s["src"], "--errors=some", text=True)["text"]) if it["now"] in ("まだ断る", "別の理由") else ""
            items.append(it); prev = it; n += 1
    assert n == 82
    card = lambda nm: CARD.get(nm) or nm.split(".")[1]
    print("| 原因 | 回数 | 場所 | 本 | 要求 | 応答 | 入力 | うち控え | 出力 | 費用ドル | 最後に通った本 | 今は：丸ごと | その行 | 別の理由 | まだ | まだ断る分の文 |")
    groups = [(k, [i for i in items if i["kind"] == k]) for k in KINDS]
    groups += [("合計：" + p, [i for i in items if i["kind"].startswith(p)]) for p in ("上限", "書き方", "確かめが無い")] + [("合計", items)]
    for k, g in groups:
        bk = sorted({i["run"] for i in g}); c = [i["cost"] for i in g if i["cost"]]
        t = [sum(x[q] for x in c) for q in range(5)]
        w = collections.Counter(i["now"] for i in g)
        print("|", " | ".join(map(str, (k, len(g), len({i["place"] for i in g}), len(bk), len({card(x) for x in bk}), t[4], t[0], t[1], t[2], f"{t[3]:.4f}", f"{sum(final[x] for x in bk)}/{len(bk)}", w["丸ごと通る"], w["その行は通る"], w["別の理由"], w["まだ断る"], dict(collections.Counter(i["words"] for i in g if i.get("words")))))), "|", "" if len(c) == len(g) else f"費用の記録が無い {len(g) - len(c)}回")
    print("最後の成否", final); tot = {i["run"]: i["total"] for i in items}
    print("本ごとの費用", {k: v and round(v, 4) for k, v in tot.items()}, "合計", sum(v for v in tot.values() if v))
    print("次の検査まで届かなかった回", [(i["run"], i["kind"]) for i in items if i["cost"] and not i["cost"][5]])
    last = {i["run"]: i for i in items}
    print("通らなかった本の、最後の拒否", {k: last[k]["kind"] for k in final if not final[k]})
    real = [i for i in items if i["kind"] != "試験の道具"]
    print("道具を除く回と場所", len(real), len({i["place"] for i in real}), "もう断らない回と場所", *(lambda g: (len(g), len({i["place"] for i in g})))([i for i in real if i["now"] in ("丸ごと通る", "その行は通る")]))
    print("場所の組", [[i["n"] for i in items if i["place"] == p] for p in sorted({i["place"] for i in items}) if sum(i["place"] == p for i in items) > 1])
    for i in items:
        if i["now"] == "まだ断る" and i["kind"][:2] in ("上限", "書き"):
            print("まだ断る", i["n"], i["kind"], i["code2"])


if __name__ == "__main__":
    main(*sys.argv[1:])
