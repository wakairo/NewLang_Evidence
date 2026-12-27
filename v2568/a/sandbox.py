#!/usr/bin/env python3
"""1つの題材を、ネットワークの無い所で組み立てて試す。
  sandbox.py show  ITEM c|pank|move DIR      渡すファイルを DIR に作る（move：CからPankへ移す）
  sandbox.py check ITEM ARM DIR              組み立て、診断を出し、公開の試験を流す
  sandbox.py grade ITEM ARM DIR              隠した試験を流し、結果をJSONで出す
  sandbox.py self                            自分の確認：出発点、正しい版、注入した誤り
コンパイラは NEWLANGC。"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
ITEMS = HERE / "items"
SAN = "-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer"


def sh(cmd, cwd, limit=300):
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LC_ALL": "C", "HOME": "/tmp", "ASAN_OPTIONS": "detect_leaks=1:allocator_may_return_null=1", "UBSAN_OPTIONS": "print_stacktrace=1"}
    try:
        p = subprocess.run(["bash", "-c", cmd], cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit)
        return p.returncode, p.stdout.decode(errors="replace")
    except subprocess.TimeoutExpired as x:
        return 124, (x.stdout or b"").decode(errors="replace") + "\n(time limit)\n"


def trim(t, n=6000):
    return t if len(t) <= n else t[:n // 2] + "\n... (cut) ...\n" + t[-n // 2:]


def compile_pank(d):
    for f in ("port.c", "port.h"):
        (d / f).unlink(missing_ok=True)
    if not (d / "port.nl").exists():
        return 1, "port.nl does not exist"
    c = os.environ.get("NEWLANGC", "/opt/newlangc")
    if not os.access(c, os.X_OK):
        print(f"コンパイラが無い：{c}", file=sys.stderr); sys.exit(2)
    return sh(f"{c} --emit-c-library port port.nl", d, 100)


def build(item, arm, d, test, after, out, san=SAN):
    """渡されたファイルだけを写して組み立てる。試験とヘッダは、いつも手元の物を使う"""
    it = ITEMS / item
    t = out / item
    shutil.rmtree(t, ignore_errors=True)
    t.mkdir(parents=True)
    shutil.copy(ITEMS / "test.h", out)
    for f in it.glob("*.[ch]"):
        shutil.copy(f, t)
    names = ["unit.c"] + ([] if arm == "c" else ["port.c", "port.h"])
    for n in names:
        shutil.copy(d / n, t)
    c = " ".join(n for n in names if n.endswith(".c"))
    return t, sh(f"gcc-14 -std=gnu17 -g -O1 {san} -DAFTER={int(after)} -I. -Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc {test}.c {c} -o test", t)


def diagnose(arm, t):
    """静的解析。Pankから出たCも調べる"""
    out = []
    for f in ["unit.c"] + ([] if arm == "c" else ["port.c"]):
        out.append(sh(f"gcc-14 -std=gnu17 -O2 -Wall -Wextra -fanalyzer -c {f} -o /dev/null", t)[1])
        out.append(sh(f"clang-18 --analyze -Xanalyzer -analyzer-output=text {f}", t)[1])
    return "".join(out).replace(str(t), "")


def check(item, arm, d):
    out = []
    if arm != "c":
        rc, log = compile_pank(d)
        if rc:
            return False, "PANK COMPILER: refused\n" + trim(log)
        out.append("PANK COMPILER: accepted")
    with tempfile.TemporaryDirectory() as x:
        t, (rc, log) = build(item, arm, d, "public", arm != "move", pathlib.Path(x))
        out.append("BUILD: " + ("failed\n" + trim(log) if rc else "ok"))
        if rc:
            return False, "\n".join(out)
        out.append("ANALYZERS:\n" + (trim(diagnose(arm, t)) or "no warnings"))
        rc, log = sh("./test", t)
        rc = rc or not log.rstrip().endswith("tests passed")  # 途中で終わった物を、通ったことにしない
        out.append(f"TESTS: {'pass' if not rc else 'FAIL'}\n" + trim(log).replace(str(t), ""))
    return rc == 0, "\n".join(out)


def grade(item, arm, d):
    r = {"accepted": True, "built": False, "pass": False, "stop": "", "warnings": "", "log": ""}
    if arm != "c":
        rc, log = compile_pank(d)
        if rc:
            return r | {"accepted": False, "log": trim(log)}
    with tempfile.TemporaryDirectory() as x:
        t, (rc, log) = build(item, arm, d, "hidden", arm != "move", pathlib.Path(x))
        if rc:
            return r | {"log": trim(log)}
        r |= {"built": True, "warnings": trim(diagnose(arm, t), 3000)}
        rc, log = sh("./test", t)
        rc = rc or not log.rstrip().endswith("tests passed")  # 途中で終わった物を、通ったことにしない
        if not rc and item == "C":  # localeの試験。サニタイザー無しで、もう1回
            t, (rc, log) = build(item, arm, d, "hidden", arm != "move", pathlib.Path(x), "")
            if not rc:
                rc, log = sh("./test", t)
                rc = rc or not log.rstrip().endswith("tests passed")
        stop = "" if not rc else "sanitizer" if re.search(r"AddressSanitizer|LeakSanitizer|runtime error:", log) and "NEWLANG" not in log else "test" if "FAIL " in log else "pank" if arm != "c" and rc in (-6, 134) else "other"
        return r | {"pass": rc == 0, "stop": stop, "log": trim(log, 4000).replace(str(t), "")}


def show(item, arm, d):
    it = ITEMS / item
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(it / "unit.h", d)
    text = (it / "contract.md").read_text()
    (d / "CONTRACT.md").write_text(text.split("## The change")[0] if arm == "move" else text)  # 移す組には、変更の話をしない
    if arm == "pank":
        shutil.copy(it / "pank/port.nl", d)
        shutil.copy(it / "pank/unit.c", d)
    else:
        shutil.copy(it / "c/unit.c", d)


def put(d, item, arm, unit, port=None):
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(ITEMS / item / unit, d / "unit.c")
    if arm != "c":
        shutil.copy(ITEMS / item / port, d / "port.nl")


def self_test():
    ok = True
    with tempfile.TemporaryDirectory() as x:
        x = pathlib.Path(x)
        for i in "ABCDE":
            d = x / f"{i}c"; put(d, i, "c", "good/c.c"); a = grade(i, "c", d); w, _ = check(i, "c", d)
            e = x / f"{i}p"; put(e, i, "pank", "good/pank.c", "good/port.nl"); b = grade(i, "pank", e); v, _ = check(i, "pank", e)
            f = x / f"{i}m"; put(f, i, "move", "pank/unit.c", "pank/port.nl"); m = grade(i, "move", f); u, _ = check(i, "move", f)
            s = {}
            for arm in ("c", "pank"):
                g = x / f"{i}s{arm}"; show(i, arm, g); s[arm] = grade(i, arm, g)
            good = a["pass"] and b["pass"] and m["pass"] and w and v and u and not s["c"]["pass"] and not s["pank"]["pass"] and s["c"]["built"] and s["pank"]["built"]
            ok &= good
            print(f"{i} 正しいC {a['pass']}/{w}　正しいPank {b['pass']}/{v}　出発点のPank（変更の前の動き） {m['pass']}/{u}　出発点は変更後の試験に落ちる {not s['c']['pass']}/{not s['pank']['pass']}　{'よし' if good else 'だめ'}", flush=True)
            for r in (a, b, m):
                if not r["pass"]:
                    print(r["log"][-1200:])
                if r["warnings"]:
                    print("  正しい版への警告：", r["warnings"][:600])
    return ok


if __name__ == "__main__":
    k, *r = sys.argv[1:]
    if k == "self":
        sys.exit(not self_test())
    item, arm, d = r[0], r[1], pathlib.Path(r[2])
    if k == "show":
        show(item, arm, d)
    elif k == "check":
        ok, text = check(item, arm, d)
        print(text); sys.exit(not ok)
    elif k == "grade":
        print(json.dumps(grade(item, arm, d), ensure_ascii=False))
