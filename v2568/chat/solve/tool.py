"""check.pyz の中身。チャットの中で動く。外へは何も送らない。
  python3 check.pyz                    port.nl を検査する（40回まで。毎回の port.nl と答えを log/ に残し、result.zip を作り直す）
  python3 check.pyz try HEX [CAP] [K]  最後に組み立った物を、1つの入力で動かす（数えない）。K：何回目の確保を失敗させるか"""
import json, os, pathlib, random, re, shutil, struct, subprocess, sys, tempfile, time, zipfile
MOST = 40
HOME = pathlib.Path(sys.argv[0]).resolve().parent
LOG = HOME / "log"
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free,--wrap=aligned_alloc"
SANS = ("-g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all", "-g -O1 -fsanitize=undefined -fno-sanitize-recover=all", "-g -O1")
CC = ("gcc-14", "gcc", "gcc-15", "clang", "clang-18", "clang-17")
ENV = {k: v for k, v in os.environ.items() if k != "LD_PRELOAD"} | {"ASAN_OPTIONS": "detect_leaks=0:allocator_may_return_null=1"}  # 解放漏れは drive.c が数える


def trim(t, n=6000):
    return t if len(t) <= n else t[:n * 2 // 3] + "\n[…]\n" + t[-n // 3:]


def sh(cmd, d, limit=60):
    try:
        p = subprocess.run(cmd.split(), cwd=d, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit)
        return p.returncode, p.stdout.decode(errors="replace")
    except subprocess.TimeoutExpired:
        return 124, f"no answer in {limit} seconds"


def part(name):
    with zipfile.ZipFile(sys.argv[0]) as z:
        return z.read(name)


def how(d):
    """この機械で動く、一番強いサニタイザーと、Cコンパイラを1度だけ選ぶ"""
    f = LOG / "cc.json"
    if not f.exists():
        (d / "a.c").write_text("#include <stdlib.h>\n#if defined __GNUC__ && !defined __clang__ && (__GNUC__ < 14 || __GNUC__ == 14 && __GNUC_MINOR__ < 2)\n#error old\n#endif\nint main(void) { char *p = malloc(3); int r = !p; free(p); return r; }\n")
        for san in SANS:
            for c in CC:
                if shutil.which(c) and not sh(f"{c} -std=gnu17 {san} a.c -o a", d)[0] and not sh("./a", d)[0]:
                    f.write_text(json.dumps([c, san]))
                    return c, san
        sys.exit("no C compiler that can be used (GCC 14.2 or later, or Clang)")
    return json.loads(f.read_text())


def tests(f, text):
    out, x = [], lambda t: b"" if t == "-" else bytes.fromhex(t)
    for i, l in enumerate(text.splitlines(), 1):
        l = l.split("#")[0].split()
        if l:
            try:
                out.append((f"{f}:{i}", (x(l[0]), min(int(l[1]), 1 << 26), 0, (int(l[2]), x(l[3])))))
            except (ValueError, IndexError):
                raise ValueError(f"{f}:{i}: a line is `input cap returned output`, with input and output in hexadecimal, or - when empty")
    return out


def drive(d, cases, limit):
    with open(d / "cases", "wb") as f:
        for data, cap, fail, want in cases:
            code, out = want or (0, b"")
            f.write(struct.pack("=6Q", len(data), cap, fail, want is not None, code, len(out)) + data + out)
    bad, answers, first, end = {}, [], 0, time.time() + limit
    while first < len(cases) and len(bad) < 5 and time.time() < end:
        (d / "progress").unlink(missing_ok=True)
        rc, log = sh(f"./test cases {first} progress", d, max(1, end - time.time()))
        for m in re.finditer(r"(?m)^BAD (\d+) (\w+) (.*)$", log):
            bad.setdefault(int(m[1]), []).append(f"{m[2]}: {m[3]}")
        answers += re.findall(r"(?m)^ANSWER (.*)$", log)
        if re.search(r"(?m)^END ", log):
            break
        now = int((d / "progress").read_text()) if (d / "progress").exists() else first
        bad.setdefault(now, []).append(("time: " if rc in (124, -14) else "stop: ") + trim(re.sub(r"(?m)^(ANSWER|BAD) .*\n?", "", log)[-2500:], 1500))
        first = now + 1
    return bad, answers


def build(d, src="port.nl"):
    """(断られた, 組み立てられない, 文)"""
    for n in ("run.h", "drive.c", "pankc"):
        (d / n).write_bytes(part(n))
    (d / "pankc").chmod(0o755)
    f = HOME / src
    if not f.exists():
        return True, False, "port.nl does not exist"
    shutil.copy(f, d / "port.nl")
    if re.search(r"\bextern\s*\(\s*c\b", re.sub(r"//.*", "", f.read_text(errors="replace"))):
        return True, False, "the whole program must be Pank: only port.nl is built, and it cannot call functions written in C"
    rc, t = sh("./pankc --emit-c-library port port.nl", d)
    if rc:
        return True, False, trim(t)
    c, san = how(d)
    rc, t = sh(f"{c} -std=gnu17 {san} -I. {WRAP} drive.c port.c -o test", d)
    return False, bool(rc), trim(t) if rc else ""


def look(d):
    refused, broken, t = build(d)
    if refused:
        return "refused", "PANK COMPILER: refused\n" + t
    out = ["PANK COMPILER: accepted"]
    if broken:
        return "not built", "\n".join(out + ["BUILD: failed", t])
    out.append("BUILD: ok (" + " ".join(how(d)) + ")")
    try:
        own = HOME / "cases.txt"
        named = tests("examples.txt", part("examples.txt").decode()) + (tests("cases.txt", own.read_text(errors="replace")) if own.exists() else [])
    except ValueError as e:
        return "tests fail", "\n".join(out + ["TESTS: FAIL", str(e)])
    bad, _ = drive(d, [c for _, c in named], 40)
    out.append(f"TESTS: {'FAIL' if bad else 'pass'} ({len(named)} cases)")
    if bad:
        return "tests fail", "\n".join(out + [trim("\n".join(f"{named[k][0]}: {t}" for k in sorted(bad) for t in bad[k]))])
    r, cases = random.Random(1), []
    for h in part("random.txt").decode().split():
        i = b"" if h == "-" else bytes.fromhex(h)
        cases += [(i, 1 << 16, 0, None), (i, r.randrange(2 * len(i) + 2), 0, None), (i, 1 << 16, r.randint(1, 6), None)]
    bad, _ = drive(d, cases, 40)
    if bad:
        k = min(bad); i, cap, f, _ = cases[k]
        return "random fail", "\n".join(out + [f"RANDOM INPUTS: FAIL\ninput {i.hex()[:4000] or '-'}, cap {cap}" + (f", allocation {f} fails" if f else ""), *bad[k]])
    return "pass", "\n".join(out + [f"RANDOM INPUTS: no crash, no leak ({len(cases)} runs)", "ALL CHECKS PASS (they cannot show a wrong answer to an input that is not in the examples or in cases.txt)"])


def pack():
    with zipfile.ZipFile(HOME / "result.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in [HOME / n for n in ("port.nl", "NOTES.md", "cases.txt")] + sorted(LOG.iterdir()):
            if p.is_file() and p.name != "test":
                z.write(p, p.relative_to(HOME))


def main(a):
    LOG.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as x:
        d = pathlib.Path(x)
        if a[:1] == ["try"]:
            if not (LOG / "test").exists():
                return print("nothing has been built yet")
            shutil.copy(LOG / "test", d / "test")
            data = b"" if a[1] == "-" else bytes.fromhex(a[1])
            bad, said = drive(d, [(data, int(a[2]) if a[2:] else 1 << 16, int(a[3]) if a[3:] else 0, None)], 20)
            for t in said:
                print(f"returned {t.split(' ', 1)[0]}, output {trim(t.split(' ', 1)[1], 4000) or '(empty)'}")
            return print("\n".join(t for v in bad.values() for t in v))
        n = len(list(LOG.glob("*.json"))) - (LOG / "cc.json").exists() + 1
        if n > MOST:
            pack()
            return print(f"all {MOST} checks are used. Stop here: hand over result.zip")
        t0 = time.time()
        state, text = look(d)
        if (d / "test").exists():
            shutil.copy(d / "test", LOG / "test")
        src = HOME / "port.nl"
        (LOG / f"{n:02}.json").write_text(json.dumps({"check": n, "state": state, "text": text, "at": int(t0), "seconds": round(time.time() - t0, 1), "port.nl": src.read_text(errors="replace") if src.exists() else None}, ensure_ascii=False))
        pack()
        print(text + f"\n[check {n} of {MOST}]")


if __name__ == "__main__":
    main(sys.argv[1:])
