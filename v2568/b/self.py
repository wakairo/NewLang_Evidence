"""自分の確認。AIは呼ばない。
  self.py [CARD]    模型の解（段0〜4、CとPank）が関門と隠した試験を通り、入れた誤りと、前の段の版が落ちること
入れた誤りは cards/CARD/bugs.txt：段 組 名前 期待する種類（/ の左）。関門で見つかるべき物は gate、抜けるべき物は pass"""
import json, pathlib, sys, tempfile
sys.dont_write_bytecode = True
import sandbox
from variant import variant
HERE = pathlib.Path(__file__).resolve().parent


def put(card, stage, arm, d, bug=""):
    d.mkdir(parents=True, exist_ok=True)
    f, to = ("c", "unit.c") if arm == "c" else ("nl", "port.nl")
    (d / to).write_text(variant((HERE / f"cards/{card}/good/{card}.{f}").read_text(), stage, bug))
    return d


def main(card):
    ok = True
    def say(good, *a):
        nonlocal ok
        ok &= bool(good)
        print("よし" if good else "だめ", *a, flush=True)
    with tempfile.TemporaryDirectory() as x:
        x = pathlib.Path(x)
        for arm in "c", "pank":
            for k in range(5):
                d = put(card, k, arm, x / f"{arm}{k}")
                c, text = sandbox.check(card, k, arm, d, 3)
                g = sandbox.grade(card, k, arm, d)
                say(c and g["pass"], f"正しい版 {arm} 段{k}　関門 {c}　隠した試験 {g['pass']}（{g['cases']}件）　警告 {'あり' if g.get('warnings') else '無し'}")
                if not (c and g["pass"]):
                    print(text[-1500:], json.dumps(g, ensure_ascii=False)[:3000])
                if k:
                    g = sandbox.grade(card, k, arm, x / f"{arm}{k - 1}", n=100)
                    say(g["built"] and not g["pass"], f"前の段の版は落ちる {arm} 段{k}　{g['kinds']}")
        for l in (HERE / f"cards/{card}/bugs.txt").read_text().splitlines():
            stage, arm, bug, kind, gate = l.split()
            d = put(card, int(stage), arm, x / f"{arm}{stage}{bug}", bug)
            c, text = sandbox.check(card, int(stage), arm, d, 10)
            g = sandbox.grade(card, int(stage), arm, d)
            say(any(q.startswith(kind + "/") for q in g["kinds"]) and c == (gate == "pass"), f"入れた誤り {arm} 段{stage} {bug}　関門 {'通る' if c else '止まる'}　{g['kinds']}")
        # Cを混ぜたPankは、関門でも採点でも落ちる
        for what, more in ("飾りのPankと、Cの正しい解", {"port.nl": "export(c) fn unused(x: u32) -> u32 {\n    x\n}\n"}), ("正しいPankに、使わないC", {}), ("PankからCを呼ぶ", {"port.nl": "unchecked extern(c) fn part(x: u32) -> u32;\n"}):
            d = put(card, 0, "pank", x / f"mix{len(what)}")
            if "port.nl" in more:
                (d / "port.nl").write_text(more["port.nl"])
            if "extern" not in more.get("port.nl", ""):
                put(card, 0, "c", d)
            c, text = sandbox.check(card, 0, "pank", d, 3)
            g = sandbox.grade(card, 0, "pank", d)
            say(not c and not g["built"] and "must be Pank" in text, f"Cを混ぜると落ちる：{what}")
    print("\n全部よし。" if ok else "\nだめな所があります。", "外へは何も送っていません。")
    return ok


if __name__ == "__main__":
    sys.exit(not main(*(sys.argv[1:] or ["shelf"])))
