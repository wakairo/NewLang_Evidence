#!/usr/bin/env python3
"""1つの題材を、ネットワークの無い所で組み立てて試す。
  sandbox.py show  ITEM bug|fixed DIR     渡すCのファイルを DIR に作る（名前は替えてある）
  sandbox.py check ITEM DIR [--c]         DIR のCとPankを組み込み、上流の既存のテストを流す（--c はCのまま書き直す組）
  sandbox.py grade ITEM DIR               隠した回帰テストを、サニタイザーつきで流す
  sandbox.py self  ITEM                   題材の確認：既存のテストは両方の版で通り、回帰テストは直す前だけ落ちる
組み立て済みの木は BENCH_TREES（既定 /trees）。木のテストは直した後の版で、対象のファイルだけを差し替える。
コンパイラは NEWLANGC。"""
import json, os, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
ITEMS = json.loads((HERE / "items.json").read_text())
TREES = pathlib.Path(os.environ.get("BENCH_TREES", "/trees"))
LICENSE = "/* (license text omitted) */\n"


def sh(cmd, cwd, env=None, limit=300):
    e = dict(os.environ, PATH=f"{HERE}:/usr/local/bin:/usr/bin:/bin", CC="gcc-14", LC_ALL="C", ASAN_OPTIONS="detect_leaks=0",
             UBSAN_OPTIONS="print_stacktrace=1", PKG_CONFIG_PATH="/opt/pfx/lib/pkgconfig", **(env or {}))
    try:
        p = subprocess.run(["bash", "-c", cmd], cwd=cwd, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit, start_new_session=True)
        return p.returncode, p.stdout.decode(errors="replace")
    except subprocess.TimeoutExpired as x:
        return 124, (x.stdout or b"").decode(errors="replace") + "\n(time limit)\n"


class Item:
    def __init__(s, name):
        s.name, s.d = name, ITEMS[name]
        s.tree = TREES / name / "bug"
        s.target = s.tree / s.d["file"]
        s.fix = s.d["fix"]

    def git(s, rev, path):
        return subprocess.run(["git", "-C", str(s.tree), "show", f"{rev}:{path}"], capture_output=True, check=True).stdout.decode("utf-8", "surrogateescape")

    def source(s, v):
        t = s.git(s.fix + ("^" if v == "bug" else ""), s.d["file"])
        if s.d.get("append"):  # 直した版に付いているテスト用の部分は渡さない
            t = t.replace(s.d["include"], "").split(s.d["append"])[0]
        return t

    # 名前の替え。元に戻せることを、作る時に必ず確かめる
    def swap(s, t, back=False):
        for a, b in s.d["names"]:
            a, b = (b, a) if back else (a, b)
            t = t.replace(a, b)
        return t

    def view(s, t):
        for a, b in s.d["names"]:
            if b in t:
                raise SystemExit(f"替えた後の名前 {b} が元からある")
        m = re.match(r"\s*/\*.*?\*/\n", t, re.S)
        body = LICENSE + t[m.end():] if m and re.search(r"copyright|license", m[0], re.I) else t
        out = s.swap(body)
        if s.swap(out, True) != body:
            raise SystemExit("名前が元に戻らない")
        return out

    def put(s, t):
        s.target.write_bytes(t.encode("utf-8", "surrogateescape"))

    def restore(s):
        s.put(s.git(s.fix + "^", s.d["file"]))

    def run(s, which, env=None):
        rc, log = sh(s.d["build"], s.tree, env)
        if rc:
            return False, "build", log
        rc, log = sh(s.d[which], s.tree, env)
        return rc == 0, "test", log


def trim(t, n=6000):
    return t if len(t) <= n else t[:n // 3] + "\n... (cut) ...\n" + t[-2 * n // 3:]


def compile_pank(d):
    c = os.environ.get("NEWLANGC", "/opt/newlangc")
    if not os.access(c, os.X_OK):
        print(f"コンパイラが無い：{c}", file=sys.stderr); sys.exit(2)
    for f in ("port.c", "port.h"):
        (d / f).unlink(missing_ok=True)
    return sh(f"{c} --emit-c-library port port.nl", d, limit=60)


def errors(log):
    k = [l for l in log.splitlines() if re.search(r"error|warning|undefined|Error|note:|^\s+\d* \|", l)]
    return "\n".join(k[-80:]) or log


def check(name, d, c_arm):
    it, out = Item(name), []
    if not c_arm:
        if not (d / "port.nl").exists():
            return False, "port.nl が無い"
        rc, log = compile_pank(d)
        if rc:
            return False, "PANK COMPILER: refused\n" + trim(log)
        out.append("PANK COMPILER: accepted")
    text = (d / it.d["show_as"]).read_bytes().decode("utf-8", "surrogateescape")
    env = {"PORT_TARGET": str(it.target.resolve()), "PORT_DIR": str(d.resolve())}
    if c_arm:
        env["ANALYZE"] = "-Wall -Wextra -fanalyzer"
    it.restore()
    it.put(it.swap(text, True))
    ok, stage, log = it.run("exist", env)
    log = it.swap(errors(log) if stage == "build" and not ok else log).replace(str(it.tree), "")
    out.append(f"BUILD: {'ok' if stage == 'test' else 'failed'}")
    if c_arm and (d / "analyze.txt").exists():
        out.append("ANALYZER:\n" + trim(it.swap((d / "analyze.txt").read_text())))
    if stage == "test":
        out.append(f"EXISTING TESTS: {'pass' if ok else 'FAIL'}")
    if not ok:
        out.append(trim(log))
    it.restore()
    return ok, "\n".join(out)


def grade(name, d, text=None, port=True):
    it = Item(name)
    if text is None:
        text = it.swap((d / it.d["show_as"]).read_bytes().decode("utf-8", "surrogateescape"), True)
    if it.d.get("append"):
        full = it.git(it.fix, it.d["file"])
        text = text.replace(it.d["after"], it.d["after"] + it.d["include"], 1) + "\n" + it.d["append"] + full.split(it.d["append"])[1]
    it.restore()
    it.put(text)
    env = {"PORT_TARGET": str(it.target.resolve()), "PORT_DIR": str(d.resolve())} if port and (d / "port.c").exists() else {}
    ok, stage, log = it.run("hidden", env)
    it.restore()
    return ok, stage, log


def self_test(name):
    it, ok = Item(name), True
    for v in ("bug", "fixed"):
        t = it.source(v)
        it.view(t)
        it.restore(); it.put(t)
        a, sa, la = it.run("exist")
        b, sb, lb = grade(name, HERE, t, False)
        skip = re.findall(r"^(?:SKIP: (\S+)|(ok \d+.*# SKIP.*))", la + "\n" + lb, re.M)  # 道具が無いと、試験は飛ばされて「通る」になる
        good = a and sb == "test" and b == (v == "fixed")
        ok &= good
        print(f"{name} {v}: 既存 {'通る' if a else '落ちる'}（{sa}）　回帰 {'通る' if b else '落ちる'}（{sb}）　{'よし' if good else 'だめ'}" + (f"　飛ばした試験 {len(skip)}：{', '.join(x or y for x, y in skip)[:300]}" if skip else ""), flush=True)
        if not good:
            print(trim(la if not a else lb, 1800))
    it.restore()
    return ok


if __name__ == "__main__":
    k, name, *r = sys.argv[1:]
    if k == "self":
        sys.exit(not self_test(name))
    d = pathlib.Path(r[-1] if k == "show" else r[0])
    if k == "show":
        it = Item(name)
        d.mkdir(parents=True, exist_ok=True)
        (d / it.d["show_as"]).write_bytes(it.view(it.source(r[0])).encode("utf-8", "surrogateescape"))
        for h in it.tree.rglob("*.h"):  # 型を見るためのヘッダ。生成物と、部品として取り込まれた別のプロジェクトは除く
            f = str(h.relative_to(it.tree))
            if re.match(r"(_b|subprojects|tests?|testsuite|testenv|gnulib|gnulib-tests|lib|m4|build-aux|pc|debuginfod)/", f) or h.stat().st_size > 400_000:
                continue
            to = d / "include" / it.swap(f).replace("/", "__")
            to.parent.mkdir(exist_ok=True)
            m = re.match(r"\s*/\*.*?\*/\n", t := h.read_text(errors="replace"), re.S)
            to.write_text(it.swap(LICENSE + t[m.end():] if m else t))
    elif k == "check":
        ok, text = check(name, d, "--c" in r)  # 道具の故障は 0 と 1 以外で終わり、断られた扱いにしない
        print(text); sys.exit(not ok)
    elif k == "grade":
        ok, stage, log = grade(name, d)
        print(json.dumps({"pass": ok, "stage": stage, "log": trim(log, 4000)}, ensure_ascii=False)); sys.exit(not ok)
