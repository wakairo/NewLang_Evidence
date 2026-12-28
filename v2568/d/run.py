#!/usr/bin/env python3
"""試験D：新しい要求4つを、安いモデルがPankで3回ずつ書く（12本）。「弱いモデルでも、数回の検査でコンパイルを通せるか」を見る。決まりは PLAN.md。

  python3 run.py                 何も送らない。足りない物と帳面を見る
  python3 run.py d --cards DIR   流す（送るのはオーナーだけ）
  python3 run.py c               同じ要求を、同じモデルにCで3回ずつ書かせる（対照。決まりは PLAN-C.md。送るのはオーナーだけ）
  python3 run.py report          終わった分の表を出す（何も送らない。Cは report-c）

止めても（Ctrl+C）、同じコマンドで続きから（途中の本は、その本の最初から）。渡すファイルは ~/pank-d.tar.gz（Cは ~/pank-d-c.tar.gz）に、止まった時も作る。
額は ~/pank-ledger.jsonl に、試験AとBと通算で足す。鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけで、隔離した場所にもファイルにも渡さない。"""
import argparse, collections, importlib.util, json, os, pathlib, random, re, sys, tarfile, threading

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
# 作業の場所、会話、頼む文の組み立ては、試験Bの物を使う。資料と頼む文は、この場所の物を読ませる
_s = importlib.util.spec_from_file_location("newdev", HERE / "../b/run.py")
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)
b.HERE, b.IMAGE, b.GATE_SECONDS = HERE, "pank-d", 60
wallet, Stop, KEY = b.wallet, b.Stop, b.base.KEY
MODEL, REPEATS = "gpt-6-luna", 3
# 同時に2本。大きいコードの検査は1つで約2.4GBを使うので、メモリが6GBより少なければ1本ずつ（結果の数え方は同じ）
WIDTH = 2 if os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") >= 6e9 else 1
MOST, LINE = 5, 10  # 検査5回以内に通る本が、10本以上で合格
DIAG = re.compile(r"error\(\w+\)\[([\w-]+)\]")


class Box(b.Box):
    """コンパイラを動かした回を、check、try、終わりの関門のどれでも、順に全部残す"""
    def __init__(s, *a):
        s.compiles = []
        super().__init__(*a)

    def sandbox(s, verb, *more, d=None):
        ok, text = super().sandbox(verb, *more, d=d)
        if verb in ("check", "try"):
            s.compiles.append({"by": verb, "refused": text.startswith("PANK COMPILER: refused"), "codes": DIAG.findall(text), "code": s.files().get("port.nl", "")})
        return ok, text


def one(card, k, cards, root, purse, halt, arm="pank"):
    d = root / f"{card}.{k}"
    d.mkdir(parents=True, exist_ok=True)
    box = Box(d / "author", cards, card, 0, arm, True)
    ask = b.prompt("author", arm, task="Write the function from nothing.", calls=b.AUTHOR["calls"])
    r = b.talk(box, ask, b.WRITERS, b.AUTHOR, purse, halt, True)
    files = box.files()
    r |= {"card": card, "repeat": k, "files": files, "compiles": box.compiles, "checks": box.checks}
    r["grade"] = json.loads(box.sandbox("grade")[1])  # 隠した試験。モデルには見せない
    return r


def lines(t):
    return sum(bool(x.strip()) and not x.strip().startswith("//") for x in t.splitlines())


def judge(r):
    """何回目の検査で通ったか。終わりの版の半分より短い版は、骨組みだけなので数えない。終わりの版が通らなければ、通っていない"""
    end = lines(r["files"].get("port.nl", ""))
    if not r["grade"]["accepted"]:
        return None
    return next((n for n, c in enumerate(r["compiles"], 1) if not c["refused"] and 2 * lines(c["code"]) >= end), None)


def report_c(rs, todo):
    """Cの対照。通るかは、終わりの版の隠した試験だけで決める（PLAN.md）"""
    print("\n| 本 | 組み立て | 隠した試験 | 行 | check | 道具 | ドル |\n| --- | --- | --- | --- | --- | --- | --- |")
    for r in rs:
        g = r["grade"]
        print(f"| {r['card']}.{r['repeat']} | {'できる' if g['built'] else 'できない'} | {'通る' if g['pass'] else '落ちる'} | {lines(r['files'].get('unit.c', ''))} | {len(r['compiles'])} | {r['calls']} | {r['cost']:.4f} |")
    print(f"\n隠した試験に全部通った本：{sum(r['grade']['pass'] for r in rs)}／{len(rs)}" + (f"（残り {todo}本）" if todo else ""))


def report(rs, todo):
    print("\n| 本 | 通った検査 | 断られた回数 | 隠した試験 | 行 | assert | unchecked | 道具 | ドル |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    codes = collections.Counter()
    for r in rs:
        n, t = judge(r), re.sub(r"//.*", "", r["files"].get("port.nl", ""))
        bad = [c for c in r["compiles"] if c["refused"]]
        codes.update(k for c in bad for k in set(c["codes"]) or {"（番号なし）"})
        print(f"| {r['card']}.{r['repeat']} | {n or '通らない'} | {len(bad)} | {'通る' if r['grade']['pass'] else '落ちる'} | {lines(t)} | {len(re.findall(r'\bassert\b', t))} | {len(re.findall(r'\bunchecked\b', t))} | {r['calls']} | {r['cost']:.4f} |")
    good = sum((judge(r) or 99) <= MOST for r in rs)
    print("\n断られた理由（回数）：" + ("、".join(f"{k} {v}" for k, v in codes.most_common(12)) or "なし"))
    print(f"\n検査{MOST}回以内に通った本：{good}／{len(rs)}" + (f"（残り {todo}本）" if todo else f"　→ {'合格' if good >= LINE else '不合格'}（線は{LINE}本以上）"))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("stage", nargs="?", choices=["d", "c", "report", "report-c"])
    a.add_argument("--cards", type=pathlib.Path, default=pathlib.Path.home() / "pank-cards-d")
    a.add_argument("--out", type=pathlib.Path, help="結果の場所（d は ~/pank-d、c は ~/pank-d-c）")
    a.add_argument("--ledger", type=pathlib.Path, default=pathlib.Path.home() / "pank-ledger.jsonl")
    a = a.parse_args()
    names = (a.cards / "draw.txt").read_text().split() if (a.cards / "draw.txt").exists() else []
    arm = "c" if a.stage in ("c", "report-c") else "pank"
    a.out = a.out or pathlib.Path.home() / ("pank-d-c" if arm == "c" else "pank-d")
    show = report_c if arm == "c" else report
    jobs = [(c, k) for k in range(1, REPEATS + 1) for c in random.Random(f"2568 d {k}").sample(names, len(names))]
    done = lambda: [json.loads(p.read_text()) for p in sorted(a.out.glob("*.json"))]
    if a.stage not in ("d", "c"):
        if a.stage:
            show(done(), len(jobs) - len(done()))
        else:
            print(f"{MODEL}　{len(jobs)}本。Dの上限 ${wallet.CAPS['D']:.0f}、通算 ${wallet.TOTAL:.0f} で自動で止まる\n要求：{'あり' if names else 'まだ'}\n鍵：{'あり' if KEY else 'まだ'}")
        print(wallet.table(a.ledger) if a.ledger.exists() else "帳面：まだ1度も送っていません", "\n今は何も送っていません。")
        return 0
    if not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    if not names:
        sys.exit("要求がありません。先に setup.sh を流してください。")
    a.out.mkdir(parents=True, exist_ok=True)
    if done() and not a.ledger.exists():
        sys.exit(f"前の結果はあるのに、帳面 {a.ledger} がありません。通算が分からないので止めます。")
    purse, halt, why, lock = wallet.Wallet("D", MODEL, a.ledger), threading.Event(), [], threading.Lock()
    if purse.used("D") + 1e-9 < sum(r["cost"] for r in done()):
        sys.exit("帳面の額が、前の結果の額より少ないです。通算が分からないので止めます。")
    todo = collections.deque(j for j in jobs if not (a.out / f"{j[0]}.{j[1]}.json").exists())
    print(f"残り {len(todo)}／{len(jobs)}本　今までの通算 ${purse.used():.2f}", flush=True)

    def work():
        while not halt.is_set():
            with lock:
                if not todo:
                    return
                c, k = todo.popleft()
            try:
                r = one(c, k, a.cards, a.out, purse, halt, *([arm] if arm == "c" else []))
                p = a.out / f"{c}.{k}.json"
                p.with_suffix(".tmp").write_text(json.dumps(r, ensure_ascii=False, indent=1))
                p.with_suffix(".tmp").replace(p)
                print(f"  {c}.{k}　{'' if arm == 'c' else f"通った検査 {judge(r) or 'なし'}　"}隠した試験 {'通る' if r['grade']['pass'] else '落ちる'}　通算 ${purse.used():.2f}", flush=True)
            except Stop as e:
                why.extend([str(e)] if str(e) else [])
                halt.set()
            except Exception as e:
                why.append(f"思わぬ失敗：{c}.{k} {type(e).__name__} {e}".replace(KEY, "（鍵）"))
                halt.set()

    ts = [threading.Thread(target=work, daemon=True) for _ in range(WIDTH)]
    try:
        for t in ts:
            t.start()
        for t in ts:
            while t.is_alive():
                t.join(0.5)
    except KeyboardInterrupt:
        halt.set()
        why.append("止めました。続きは同じコマンドで")
    to = a.out.with_suffix(".tar.gz")
    with tarfile.open(to, "w:gz") as t:
        t.add(a.ledger, "ledger.jsonl")
        for p in sorted(a.out.rglob("*")):
            if p.is_file() and not p.is_symlink() and p.name not in ("SPEC.md", "GUIDE.md"):
                t.add(p, p.relative_to(a.out))
    show(done(), len(jobs) - len(done()))
    print("\n" + wallet.table(a.ledger) + f"\n渡すファイル：{to}")
    if why:
        print(f"止まりました。{why[0]}")
    return bool(why)


if __name__ == "__main__":
    sys.exit(main())
