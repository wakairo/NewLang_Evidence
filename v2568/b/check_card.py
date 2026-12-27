"""要求を作った担当の物を、使う前に機械で確かめる。中身は画面に出さず、番号と、よし・だめだけを出す。AIは呼ばない。
  docker run --rm --network none -v "$PWD":/bench:ro -v CARDS:/bench/cards:ro pank-b python3 /bench/check_card.py NAME [--show]
見る物：形、変更の数、契約の一覧、例と隠した試験が要求の許す入力か、段ごとに答えが変わるか、
        解（solutions/0.c〜4.c と、ほかの人の other/0.c〜4.c）が通るか、わざと誤った版（wrong/）と前の段の版が落ちるか"""
import json, pathlib, shutil, sys, tempfile
sys.dont_write_bytecode = True
import sandbox
HERE = pathlib.Path(__file__).resolve().parent


def main(card, show=False):
    c, ok = HERE / "cards" / card, True

    def say(good, what, more=""):
        nonlocal ok
        ok &= bool(good)
        print("よし" if good else "だめ", what, more if show and not good else "", flush=True)

    need = [f"{k}.md" for k in range(5)] + ["model.py", "promises.tsv"] + [f"solutions/{k}.c" for k in range(5)]
    lost = [f for f in need if not (c / f).exists()]
    say(not lost, "要る物がそろっている", lost)
    if lost:
        return False
    rows = [l.split("\t") for l in (c / "promises.tsv").read_text().splitlines()[1:] if l.strip()]
    good = all(len(r) == 5 and r[2].isdigit() and (r[3] == "-" or r[3].isdigit() and int(r[2]) <= int(r[3]) <= 4) and int(r[2]) <= 4 for r in rows)
    say(good and len({r[0] for r in rows}) == len(rows) and 5 <= len(rows) <= 15, "契約の一覧の形と数（5から15）")
    say(good and any(int(r[2]) > 0 for r in rows), "変更で増える契約がある")
    m = sandbox.model(card)
    big = 1 << 24
    for k in range(5):
        public, hidden = list(m.public(k)), list(m.hidden(k, 1, 300))
        say(3 <= len(public) <= 12 and len(hidden) >= 310, f"段{k} 例は3から12、隠した試験は手で書いた物が10以上")
        outside = [t for t, i in public + hidden if not m.allowed(k, i, big)]
        say(not outside, f"段{k} 試す入力は、要求が許す物だけ", outside[:5])
        codes = {m.run(k, i, big)[0] for _, i in hidden}
        say(codes <= {0, 1, 2, 3} and {0, 1} <= codes, f"段{k} 答えは0から3で、正しい入力も壊れた入力もある", codes)
        rep = {t for t, i in public if m.run(k, i, big) != m.run(k, i, big)}
        say(not rep, f"段{k} 模型は、いつも同じ答え")
        if k:
            say(any(m.run(k, i, big) != m.run(k - 1, i, big) for _, i in hidden), f"段{k} 前の段と答えが違う入力がある（速くするだけの変更なら、だめでよい）")
    with tempfile.TemporaryDirectory() as x:
        x = pathlib.Path(x)

        def put(f, tag):
            d = x / tag; d.mkdir(); shutil.copy(f, d / "unit.c"); return d

        for who in ("solutions", "other"):
            for f in sorted((c / who).glob("[0-4].c")) if (c / who).exists() else []:
                k = int(f.stem); d = put(f, f"{who}{k}")
                gate, text = sandbox.check(card, k, "c", d, 10)
                g = sandbox.grade(card, k, "c", d)
                say(gate and g["pass"], f"段{k} 正しい解（{who}）が通る", (text[-1500:], json.dumps(g, ensure_ascii=False)[:3000]))
                if who == "solutions" and k < 4 and (c / f"solutions/{k + 1}.c").exists():
                    g = sandbox.grade(card, k + 1, "c", d, n=300)
                    say(not g["pass"], f"段{k + 1} 前の段の解は落ちる（速くするだけの変更なら、だめでよい）")
        if not (c / "other").exists():
            print("まだ ほかの人が書いた解（other/）が無い。正しい答えを落とさないかは、分からない")
        wrong = sorted((c / "wrong").glob("[0-4].*.c")) if (c / "wrong").exists() else []
        say(len(wrong) >= 5, "わざと誤った版が5つ以上")
        for n, f in enumerate(wrong, 1):
            g = sandbox.grade(card, int(f.name[0]), "c", put(f, f"w{n}"))
            say(g["built"] and not g["pass"], f"わざと誤った版 {n} が落ちる", f.name)
    print("\n全部よし。" if ok else "\nだめな所があります。", "外へは何も送っていません。")
    return ok


if __name__ == "__main__":
    sys.exit(not main(sys.argv[1], "--show" in sys.argv))
