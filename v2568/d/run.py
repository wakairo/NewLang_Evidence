#!/usr/bin/env python3
"""試験D：新しい要求4つを、安いモデルがPankで3回ずつ書く（12本）。「弱いモデルでも、数回の検査でコンパイルを通せるか」を見る。決まりは PLAN.md。

  python3 run.py                 何も送らない。足りない物と帳面を見る
  python3 run.py d --cards DIR   流す（送るのはオーナーだけ）
  python3 run.py c               同じ要求を、同じモデルにCで3回ずつ書かせる（対照。決まりは PLAN-C.md。送るのはオーナーだけ）
  python3 run.py report          終わった分の表を出す（何も送らない。Cは report-c）

TerraのC対照は plan-terra-c、terra-c、report-terra-c（TERRA-C-WSL.md）。
止めても（Ctrl+C）、同じコマンドで続きから（途中の本は、その本の最初から）。渡すファイルは ~/pank-d.tar.gz（Cは ~/pank-d-c.tar.gz）に、止まった時も作る。
額は ~/pank-ledger.jsonl に、試験AとBと通算で足す。鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけで、隔離した場所にもファイルにも渡さない。"""
import argparse, collections, hashlib, importlib.util, json, os, pathlib, random, re, subprocess, sys, tarfile, threading, zipfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
# 作業の場所、会話、頼む文の組み立ては、試験Bの物を使う。資料と頼む文は、この場所の物を読ませる
_s = importlib.util.spec_from_file_location("newdev", HERE / "../b/run.py")
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)
b.HERE, b.IMAGE, b.GATE_SECONDS = HERE, "pank-d", 60
wallet, Stop, KEY = b.wallet, b.Stop, b.base.KEY
MODEL, REPEATS = "gpt-6-luna", 3
TERRA_MODEL, TERRA_STAGE = "gpt-6.1-terra", "D-Terra"
TERRA_C_STAGE = "D-Terra-C"
TERRA_C_IMAGE = "pank-d-terra-c"
CARDS_D_SHA256 = "717b0cb1da8d00de3f3fbd9c5afc169910cc853fe127ad595ef04546b5013ae4"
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


def comparison(luna, terra, planned):
    print("\n| モデル | 結果あり／計画 | 隠した全試験が成功 | 検査5回以内に受理 | 拒否後にコードを変えた再検査 | 完了分 USD |")
    print("| --- | --- | --- | --- | --- | --- |")
    first_checks = {}
    for model, rows in ((MODEL, luna), (TERRA_MODEL, terra)):
        if not rows:
            print(f"| {model} | 0/{planned} | 未取得 | 未取得 | 未取得 | 未取得 |")
            continue
        initial = first_checks[model] = collections.Counter()
        repaired = 0
        for row in rows:
            compiles = row["compiles"]
            if not compiles:
                initial["検査なし"] += 1
            elif compiles[0]["refused"]:
                initial.update(set(compiles[0]["codes"]) or {"診断番号なし"})
            else:
                initial["初回受理"] += 1
            repaired += sum(a["refused"] and a["code"] != b["code"] for a, b in zip(compiles, compiles[1:]))
        completed = sum(row["grade"]["pass"] for row in rows)
        quick = sum((judge(row) or 99) <= MOST for row in rows)
        cost = sum(row["cost"] for row in rows)
        print(f"| {model} | {len(rows)}/{planned} | {completed}/{len(rows)} | {quick}/{len(rows)} | {repaired} | {cost:.4f} |")
    for model, initial in first_checks.items():
        print(f"\n{model} の初回検査：" + "、".join(f"{k} {n}" for k, n in initial.most_common()))


def verify_cards(path, archive):
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != CARDS_D_SHA256:
            sys.exit("固定した版と違う cards-d.zip です。")
    with zipfile.ZipFile(archive) as source:
        for name in ("draw.txt", "SHA256SUMS"):
            if source.read(name) != (path / name).read_bytes():
                sys.exit(f"展開した {name} が固定カードと異なります。setup.sh で照合してください。")
    subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=path, check=True)


def compare_terra_c(pank, c, jobs):
    """Publish aggregate numbers only. Card, prompt and program stay local."""
    planned = 4 * REPEATS
    paired = []
    for arm, rows in (("pank", pank), ("c", c)):
        if any(row.get("model") != TERRA_MODEL or row.get("arm", "pank") != arm for row in rows):
            sys.exit(f"{arm} のフォルダに別の系列の結果があります。")
        indexed = {(row["card"], row["repeat"]): row["grade"]["pass"] for row in rows}
        if len(indexed) != len(rows):
            sys.exit(f"{arm} の結果に重複した試行があります。")
        paired.append(indexed)

    print("\n| Terra系列 | 結果あり／計画 | 最終版の組み立て成功 | 隠し試験すべてに合格 | 完了分 USD |")
    print("| --- | --- | --- | --- | --- |")
    for arm, rows, built in (("Pank", pank, "accepted"), ("C", c, "built")):
        tried = len(rows)
        if tried:
            print(f"| {arm} | {tried}/{planned} | {sum(row['grade'][built] for row in rows)}/{tried} | "
                  f"{sum(row['grade']['pass'] for row in rows)}/{tried} | {sum(row['cost'] for row in rows):.4f} |")
        else:
            print(f"| {arm} | 0/{planned} | 未取得 | 未取得 | 未取得 |")

    pank_result, c_result = paired
    if (len(jobs) != planned or pank_result.keys() != jobs or c_result.keys() != jobs
            or sum(pank_result.values()) != 8):
        print("\n判定保留。固定カードの全12ペアと、既存Pank側の合格8/12を照合してください。")
        return
    pairs = collections.Counter((c_result[job], pank_result[job]) for job in jobs)
    print(f"\n双方合格 {pairs[True, True]}／Cのみ {pairs[True, False]}／"
          f"Pankのみ {pairs[False, True]}／双方不合格 {pairs[False, False]}")
    success = sum(c_result.values())
    if success < 8:
        print("事前の線では、この4題の標本でPankの合格数が多い。")
    elif success == 8:
        print("事前の線では、この4題の標本で合格数は同じ。")
    else:
        print("事前の線では、この4題の標本でCの合格数が多い。")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("stage", nargs="?", choices=["d", "c", "report", "report-c", "plan-terra", "terra", "report-terra",
                                               "plan-terra-c", "terra-c", "report-terra-c"])
    a.add_argument("--cards", type=pathlib.Path, default=pathlib.Path.home() / "pank-cards-d")
    a.add_argument("--out", type=pathlib.Path, help="結果の場所（d は ~/pank-d、c は ~/pank-d-c）")
    a.add_argument("--ledger", type=pathlib.Path, default=pathlib.Path.home() / "pank-ledger.jsonl")
    a.add_argument("--terra-cap", type=float, help="オーナーが設定するTerra分の上限（既存の通算と期限の内側）")
    a.add_argument("--cards-archive", type=pathlib.Path, help="照合用の固定 cards-d.zip（Terra本番で使用）")
    a.add_argument("--luna-out", type=pathlib.Path, default=pathlib.Path.home() / "pank-d")
    a.add_argument("--terra-pank-out", type=pathlib.Path, default=pathlib.Path.home() / "pank-d-terra")
    a = a.parse_args()
    terra_c = a.stage in ("plan-terra-c", "terra-c", "report-terra-c")
    terra = terra_c or a.stage in ("plan-terra", "terra", "report-terra")
    model = TERRA_MODEL if terra else MODEL
    ledger_stage = TERRA_C_STAGE if terra_c else TERRA_STAGE if terra else "D"
    if a.terra_cap is not None:
        if not terra or not 0 < a.terra_cap <= wallet.TOTAL:
            sys.exit(f"Terraの上限は0ドルより大きく、通算{wallet.TOTAL:g}ドル以下にしてください。")
        wallet.CAPS[ledger_stage] = a.terra_cap
    if a.stage in ("terra", "terra-c") and (a.terra_cap is None or a.cards_archive is None):
        sys.exit("本番には --terra-cap USD と --cards-archive PATH が必要です。")
    names = (a.cards / "draw.txt").read_text().split() if (a.cards / "draw.txt").exists() else []
    arm = "c" if terra_c or a.stage in ("c", "report-c") else "pank"
    output = {("pank", True): "pank-d-terra", ("pank", False): "pank-d", ("c", False): "pank-d-c",
              ("c", True): "pank-d-terra-c"}
    a.out = a.out or pathlib.Path.home() / output[arm, terra]
    if terra and a.out.resolve() == a.luna_out.resolve():
        sys.exit("Terra と Luna の出力先は別にしてください。")
    if terra_c and a.out.resolve() in (a.terra_pank_out.resolve(), (pathlib.Path.home() / "pank-d-c").resolve()):
        sys.exit("TerraのC対照の出力先は既存のPank・Cの結果と別にしてください。")
    show = report_c if arm == "c" else report
    jobs = [(c, k) for k in range(1, REPEATS + 1) for c in random.Random(f"2568 d {k}").sample(names, len(names))]
    def results(path):
        return [json.loads(p.read_text()) for p in sorted(path.glob("*.json"))]

    def done():
        rows = results(a.out)
        if terra and any(row.get("model") != model or row.get("arm", "pank") != arm for row in rows):
            sys.exit(f"{a.out} に別の系列の結果があります。専用の出力先を指定してください。")
        return rows

    if a.stage not in ("d", "c", "terra", "terra-c"):
        if a.stage == "report-terra-c":
            if a.cards_archive:
                verify_cards(a.cards, a.cards_archive)
            compare_terra_c(results(a.terra_pank_out), done(), set(jobs))
            return 0
        if a.stage == "report-terra":
            comparison(results(a.luna_out), done(), 4 * REPEATS)
        elif a.stage in ("plan-terra", "plan-terra-c"):
            cap = a.terra_cap if a.terra_cap is not None else "未設定"
            print(f"{model}　{'C' if terra_c else 'Pank'}、4題×{REPEATS}本、medium、道具{b.AUTHOR['calls']}回、出力{b.AUTHOR['out']}トークン\n"
                  f"固定カード：{len(names)}/4題　Terraの上限：{cap}　通算：{wallet.TOTAL:g}ドル\n出力：{a.out}")
            if a.cards_archive:
                verify_cards(a.cards, a.cards_archive)
                print("カードのSHA-256を確認しました。")
        elif a.stage:
            show(done(), len(jobs) - len(done()))
        else:
            print(f"{MODEL}　{len(jobs)}本。Dの上限 ${wallet.CAPS['D']:.0f}、通算 ${wallet.TOTAL:.0f} で自動で止まる\n要求：{'あり' if names else 'まだ'}\n鍵：{'あり' if KEY else 'まだ'}")
        print(wallet.table(a.ledger) if a.ledger.exists() else "帳面：まだ1度も送っていません", "\n今は何も送っていません。")
        return 0
    if not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    if not names:
        sys.exit("要求がありません。先に setup.sh を流してください。")
    if terra:
        if len(names) != 4 or len(set(names)) != 4:
            sys.exit("試験Dで固定した4題が必要です。")
        verify_cards(a.cards, a.cards_archive)
        if arm == "pank" and b.guide().read_bytes() != (HERE / "GUIDE.md").read_bytes():
            sys.exit("手引きが試験Dで固定した版と異なります。")
    if terra_c and (not a.ledger.is_file() or not any(row["stage"] == TERRA_STAGE for row in wallet.read(a.ledger).values())):
        sys.exit("既存の共通帳面とTerraのPank系列の記録が必要です。")
    if terra_c:
        b.IMAGE = TERRA_C_IMAGE
    a.out.mkdir(parents=True, exist_ok=True)
    if done() and not a.ledger.exists():
        sys.exit(f"前の結果はあるのに、帳面 {a.ledger} がありません。通算が分からないので止めます。")
    purse, halt, why, lock = wallet.Wallet(ledger_stage, model, a.ledger), threading.Event(), [], threading.Lock()
    if purse.used(ledger_stage) + 1e-9 < sum(r["cost"] for r in done()):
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
                if terra:
                    r["model"] = model
                if terra_c:
                    r["arm"] = arm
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
    if terra_c:
        compare_terra_c(results(a.terra_pank_out), done(), set(jobs))
    elif terra:
        comparison(results(a.luna_out), done(), len(jobs))
    else:
        show(done(), len(jobs) - len(done()))
    print("\n" + wallet.table(a.ledger) + f"\n渡すファイル：{to}")
    if why:
        print(f"止まりました。{why[0]}")
    return bool(why)


if __name__ == "__main__":
    sys.exit(main())
