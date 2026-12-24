#!/usr/bin/env python3
"""作業時間の実験の道具。参加者が使うのは start、check、done の3つ。

  exp.py start 番号 c|pank   作業フォルダを作り、時計を始める
  exp.py check               コンパイル、解析、試験をまとめて行う（何度でも）
  exp.py done                終わりにする。時計を止め、今のファイルを保存する
  exp.py score 番号 c|pank   採点（主催者だけ。organizer/ が要る）

環境変数 NEWLANGC にPankのコンパイラを指定する。記録は work/<番号>-<言語>/log.jsonl。"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path(os.environ.get("EXP_WORK", ROOT / "work"))
LIMIT = 30 * 60
FILES = {"c": ["list.h", "list.c", "client.c", "check.h"], "pank": ["list.nl", "client.nl"]}
ORDER = ["A1 A2 A3 F2 F3 F1", "N1", "A1 N2 F1", "A1 A2 N3 F2 F1"]
WARN = ["gcc-14", "-std=c17", "-Wall", "-Wextra"]
WRAP = ["-Wl,--wrap=malloc,--wrap=free"]


def run(cmd, **env):
    try:
        r = subprocess.run([str(x) for x in cmd], capture_output=True, text=True, errors="replace", timeout=120, env=os.environ | env)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "時間切れ（止まらない処理）"


def orders(program):
    """確保失敗0〜3回目で動かし、（終了コード、確保と解放の順）が契約と違うものを返す"""
    bad = []
    for n, want in enumerate(ORDER):
        code, out, err = run([program], P2429_FAIL=str(n))
        if code or out.split() != want.split():
            bad.append((n, code, out.strip(), want, err.strip()))
    return bad


def say(bad):
    when = "確保が全部成功" if bad[0] == 0 else f"{bad[0]}回目の確保が失敗"
    return f"[試験] {when}のとき：終了コード {bad[1]}、順番 {bad[2] or '（なし）'}、期待 {bad[3]} {bad[4]}"


def examine_c(src, tmp, analyze=True):
    """src の C 一式を調べ、(組み立てられたか, 見つかった問題, 契約と違った失敗回) を返す"""
    units, notes = [src / "list.c", src / "client.c"], []
    one = tmp / "one.c"
    one.write_text("".join(f'#include "{u}"\n' for u in units))
    code, _, err = run([*WARN, "-O2", *units, ROOT / "kit/trace.c", *WRAP, "-o", tmp / "x"])
    if code:
        return False, [err], []
    if err:
        notes.append("[警告]\n" + err)
    if analyze:
        for o in ("-O0", "-O1", "-O2"):
            err = run([*WARN, o, "-fanalyzer", "-c", one, "-o", tmp / "o"])[2]
            if err:
                notes.append(f"[-fanalyzer {o}]\n" + err)
                break
    wrong = orders(tmp / "x")
    notes += map(say, wrong)
    code, _, err = run([*WARN, "-g", "-DCHECK_CONTINUE", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined", *units, ROOT / "kit/fail_nth.c", "-Wl,--wrap=malloc", "-o", tmp / "s"])
    assert code == 0, err
    seen = {w[0] for w in wrong}
    for n in range(4):
        code, _, err = run([tmp / "s"], FAIL_AT=str(n), ASAN_OPTIONS="detect_leaks=1")
        if code:
            seen.add(n)
            notes.append(f"[ASan、{n}回目の確保を失敗]\n" + "\n".join(err.splitlines()[:25]))
    return True, notes, sorted(seen)


def examine_pank(src, tmp, analyze=True):
    del analyze
    newlangc = os.environ["NEWLANGC"]
    whole = tmp / "program.nl"
    lib = (src / "list.nl").read_text().rstrip("\n") + "\n\n"
    whole.write_text(lib + (src / "client.nl").read_text())
    code, out, err = run([newlangc, "--check", whole])
    if code:
        return False, [f"（client.nl の行番号は {lib.count(chr(10))} を引く）\n" + out + err], []
    code, out, err = run([newlangc, "--emit-c17-to", tmp / "o.c", whole])
    if code:
        return False, [out + err], []
    code, _, err = run([*WARN, "-O2", "-Werror", tmp / "o.c", ROOT / "kit/trace.c", *WRAP, "-o", tmp / "x"])
    if code:
        return False, ["道具の不具合です。主催者を呼んでください。\n" + err], []
    wrong = orders(tmp / "x")
    return True, [say(w) for w in wrong], [w[0] for w in wrong]


EXAMINE = {"c": examine_c, "pank": examine_pank}


def log(folder, **what):
    with open(folder / "log.jsonl", "a") as f:
        f.write(json.dumps({"time": time.time()} | what, ensure_ascii=False) + "\n")


def read(folder):
    return [json.loads(x) for x in (folder / "log.jsonl").read_text().splitlines()]


def current():
    here = pathlib.Path.cwd()
    if not (here / "log.jsonl").exists():
        sys.exit("start が作った作業フォルダの中で実行してください。")
    if any(x["event"] == "done" for x in read(here)):
        sys.exit("この課題は終わっています。")
    return here, here.name.rsplit("-", 1)[1]


def save(folder, lang, name):
    (folder / "saved" / name).mkdir(parents=True)
    for f in FILES[lang]:
        shutil.copy(folder / f, folder / "saved" / name / f)


def start(who, lang):
    folder = WORK / f"{who}-{lang}"
    if folder.exists():
        sys.exit(f"{folder} は既にあります。")
    if lang == "pank" and not os.access(os.environ.get("NEWLANGC", ""), os.X_OK):
        sys.exit("NEWLANGC にPankのコンパイラを指定してください。")
    folder.mkdir(parents=True)
    for f in FILES[lang]:
        shutil.copy(ROOT / "kit" / lang / f, folder / f)
    tool = hashlib.sha256(pathlib.Path(os.environ["NEWLANGC"]).read_bytes()).hexdigest() if lang == "pank" else run(["gcc-14", "--version"])[1].splitlines()[0]
    log(folder, event="start", tool=tool)
    print(f"時計を始めました（30分）。\n  cd {folder}")


def check():
    folder, lang = current()
    spent = time.time() - read(folder)[0]["time"]
    if spent > LIMIT:
        print("30分になりました。ここで終わりです。")
        return done()
    with tempfile.TemporaryDirectory() as t:
        built, notes, wrong = EXAMINE[lang](folder, pathlib.Path(t))
    n = sum(x["event"] == "check" for x in read(folder)) + 1
    save(folder, lang, f"check{n}")
    log(folder, event="check", n=n, built=built, clean=built and not notes, wrong=wrong)
    print("\n".join(notes) if notes else "問題は見つかりませんでした。終わりなら done を実行してください。")
    print(f"（{int(spent // 60)}分経過）")


def done():
    folder, lang = current()
    save(folder, lang, "done")
    log(folder, event="done")
    print("保存しました。お疲れさまでした。")


def score(who, lang):
    """残った誤りを6項目で数える。CとPankで同じ項目。組み立てられなければ「未完成」"""
    folder, ref, table = WORK / f"{who}-{lang}", ROOT / "organizer" / lang, {}
    mine = folder / "saved/done"
    lib, client = (["list.h", "list.c"], "client.c") if lang == "c" else (["list.nl"], "client.nl")

    def mix(library, user, change=None):
        with tempfile.TemporaryDirectory() as t:
            src, out = pathlib.Path(t, "src"), pathlib.Path(t, "out")
            src.mkdir(), out.mkdir()
            for f in lib:
                shutil.copy(library / f, src / f)
            shutil.copy(user, src / client)
            shutil.copy(ROOT / "kit/c/check.h", src / "check.h")
            if change:
                p = src / lib[-1]
                assert p.read_text().count(change[0]) == 1
                p.write_text(p.read_text().replace(*change))
            built, notes, wrong = EXAMINE[lang](src, out, analyze=False)
            return (built, wrong, notes)

    own = mix(mine, mine / client)
    events = read(folder)
    begin, end = events[0]["time"], events[-1]["time"]
    clean = next((x["time"] for x in events if x.get("clean")), None)
    table |= {"番号": who, "言語": lang, "終了までの分": round((min(end - begin, LIMIT)) / 60, 1), "初めて問題なしになった分": round((clean - begin) / 60, 1) if clean else None, "checkの回数": sum(x["event"] == "check" for x in events)}
    if not own[0]:
        return table | {"残った誤り": "未完成", "内訳": own[1]}
    skip = {"c": ("    e->payload = payload;\n    insert", "    (void)payload;\n    insert"), "pank": ("    let w = ref_from_ptr(write, e, s);\n    store(w@payload, payload);\n    insque", "    insque")}
    stay = {"c": ("    insert_after(e, pred);\n}\n", "    (void)pred;\n}\n"), "pank": ("    insque(e, pred, s)\n}\n", "    unit\n}\n")}
    # 移さない版は、切離しもしない
    stay = {"c": ("    unlink_node(e);\n    e->payload = payload;\n" + stay["c"][0], "    e->payload = payload;\n" + stay["c"][1]),
            "pank": ("    remque(e, s);\n    let w = ref_from_ptr(write, e, s);\n    store(w@payload, payload);\n" + stay["pank"][0], "    let w = ref_from_ptr(write, e, s);\n    store(w@payload, payload);\n" + stay["pank"][1])}
    a, c = mix(mine, ref / client), mix(ref, mine / client)
    more = [mix(mine, ref / f"extra{n}.{client.split('.')[1]}") for n in range(1, 6)]
    d, e = mix(ref, mine / client, skip[lang]), mix(ref, mine / client, stay[lang])
    # 組み合わせると組み立てられないもの。誤りか道具の都合かを、主催者が読んで決める
    manual = {n: x[2] for n, x in {"本体": a, "利用者": c, "値": d, "移動": e, **{f"移動{i}": x for i, x in enumerate(more, 1)}}.items() if not x[0]}
    items = {
        "本体：依頼した移動で誤る": bool(a[1]),
        "本体：ほかの移動で誤る": any(x[1] for x in more),
        "利用者：確保が成功したときの後始末": 0 in c[1],
        "利用者：確保が失敗したときの後始末": bool(set(c[1]) - {0}),
        "利用者：値が変わらなくても気付かない": d[0] and 0 not in d[1],
        "利用者：場所が変わらなくても気付かない": e[0] and 0 not in e[1],
    }
    return table | {"残った誤り": sum(items.values()), "内訳": [k for k, v in items.items() if v], "手で採点する": manual}


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] in ("start", "score") and a[1].isalnum() and a[2] in FILES:
        r = globals()[a[0]](a[1], a[2])
        if r:
            print(json.dumps(r, ensure_ascii=False))
    elif a in (["check"], ["done"]):
        globals()[a[0]]()
    else:
        sys.exit(__doc__)
