#!/usr/bin/env python3
"""1つの版を、ネットワークの無い所で組み立てて試す。題材の中身は CARD（cards/NAME）にだけある。
  sandbox.py show    CARD STAGE ARM DIR       渡す物を DIR に作る（要求、これまでの変更、run.h）
  sandbox.py check   CARD STAGE ARM DIR [秒]  組み立て、静的解析、例と自分の試験、でたらめな入力（既定10秒）。AIに見せる
  sandbox.py try     CARD STAGE ARM DIR       DIR/try.json の入力を流し、答えとサニタイザーの報告だけを出す。AIに見せる
  sandbox.py grade   CARD STAGE ARM DIR       隠した試験。JSON。AIに見せない
  sandbox.py confirm CARD STAGE ARM DIR       DIR/findings.json の入力を流し、本当の誤りかを決める。JSON
  sandbox.py speed   CARD STAGE ARM DIR       -O3 の時間とメモリ、10倍の入力で何倍になるか。JSON
ARM は c か pank。コンパイラは NEWLANGC。"""
import collections, importlib.util, json, os, pathlib, random, re, shutil, struct, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SAN = "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer"
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free"
TIDY = "clang-analyzer-*,bugprone-*,-bugprone-easily-swappable-parameters,-bugprone-narrowing-conversions,-clang-analyzer-security.insecureAPI.DeprecatedOrUnsafeBufferHandling"
CRASHES = 40  # これより多く落ちたら、残りの試験は流さない


def sh(cmd, cwd, limit=300):
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LC_ALL": "C", "HOME": "/tmp", "ASAN_OPTIONS": "detect_leaks=1:allocator_may_return_null=1", "UBSAN_OPTIONS": "print_stacktrace=1"}
    try:
        p = subprocess.run(["bash", "-c", cmd], cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit)
        return p.returncode, p.stdout.decode(errors="replace")
    except subprocess.TimeoutExpired as x:
        return 124, (x.stdout or b"").decode(errors="replace") + "\n(time limit)\n"


def trim(t, n=6000):
    return t if len(t) <= n else t[:n // 2] + "\n... (cut) ...\n" + t[-n // 2:]


def model(card):
    s = importlib.util.spec_from_file_location("model", HERE / "cards" / card / "model.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def sources(arm, d):
    return [d / ("port.nl" if arm == "pank" else "unit.c")]


class Build:
    """渡されたファイルだけを写して組み立てる。ヘッダと試験の入口は、いつも手元の物"""
    def __init__(s, arm, d, t):
        s.t, s.files, s.refused, s.log = t, [], False, ""
        shutil.copy(HERE / "run.h", t)
        shutil.copy(HERE / "drive.c", t)
        # Pankの組は全部Pankで書く。Cを混ぜた物は、組み立てずに理由を言う
        if arm == "pank" and ((d / "unit.c").exists() or (d / "port.nl").exists() and re.search(r"\bextern\s*\(\s*c\b", re.sub(r"//.*", "", (d / "port.nl").read_text(errors="replace")))):
            s.log, s.refused = "the whole program must be Pank: only port.nl is built, and it cannot call functions written in C", True
            return
        for f in sources(arm, d):
            if not f.exists():
                s.log, s.refused = f"{f.name} does not exist", arm == "pank"
                return
            shutil.copy(f, t)
        if arm == "pank":
            c = os.environ.get("NEWLANGC", "/opt/newlangc")
            if not os.access(c, os.X_OK):
                sys.exit(f"コンパイラが無い：{c}")
            rc, s.log = sh(f"{c} --errors=some --emit-c-library port port.nl", t, 300)
            if rc:
                s.refused = True
                return
        s.files = [f for f in ("unit.c", "port.c") if (t / f).exists()]
        s.log = s.make("test", f"gcc-14 {SAN}")

    def make(s, name, cc):
        rc, log = sh(f"{cc} -std=gnu17 -I. {WRAP} drive.c {' '.join(s.files)} -o {name}", s.t)
        return log if rc else ""

    def warnings(s):
        out = []
        for f in s.files:
            out.append(sh(f"gcc-14 -std=gnu17 -O2 -Wall -Wextra -fanalyzer -I. -c {f} -o /dev/null", s.t)[1])
            t = sh(f"clang-tidy-18 --quiet --checks='{TIDY}' {f} -- -std=gnu17 -Wall -Wextra -I.", s.t)[1]
            out.append(re.sub(r"(?m)^(\d+ warnings? generated|Suppressed .*|Use -header-filter.*)\n?", "", t))
        return "".join(out).replace(str(s.t), "").strip()

    def drive(s, cases, exe="test", limit=600):
        """落ちても、次の件から続ける。戻す物：{番号: [(種類, 報告)]}、返した答え"""
        with open(s.t / "cases", "wb") as f:
            for data, cap, fail, want in cases:
                code, out = want or (0, b"")
                f.write(struct.pack("=6Q", len(data), cap, fail, want is not None, code, len(out)) + data + out)
        bad, answers, first, falls, end = collections.defaultdict(list), [], 0, 0, time.time() + limit
        while first < len(cases):
            (s.t / "progress").unlink(missing_ok=True)
            rc, log = sh(f"./{exe} cases {first} progress", s.t, max(1, end - time.time()))
            for m in re.finditer(r"(?m)^BAD (\d+) (\w+) (.*)$", log):
                bad[int(m[1])].append((m[2], m[3]))
            answers += re.findall(r"(?m)^ANSWER (.*)$", log)
            now = int((s.t / "progress").read_text()) if (s.t / "progress").exists() else first
            if re.search(r"(?m)^END ", log) and rc:  # 全部終わった後に、LeakSanitizer が見つけた
                bad[-1].append(("leak", trim(log[log.index("END "):], 1500)))
            if re.search(r"(?m)^END ", log):
                break
            text = log.replace(str(s.t), "")
            kind = "time" if rc in (124, 142, -14) else "memory" if re.search(r"AddressSanitizer|runtime error:", log) and "NEWLANG" not in log else "stop"
            bad[now].append((kind, trim(text[-4000:], 2500)))
            first, falls = now + 1, falls + 1
            if falls >= CRASHES or time.time() > end:
                bad[-1].append(("cut", f"stopped at case {now} of {len(cases)}"))
                break
        return bad, answers


def spread(m, stage, named, seed):
    """1つの入力から、大きさと確保の失敗を変えた件を作る。(名前, 件)"""
    r = random.Random(seed)
    for tag, data in named:
        big = 10 ** 9
        code, out = m.run(stage, data, big)
        caps = [len(out), len(out) + r.randint(1, 9)] + ([len(out) - 1, r.randrange(len(out))] if out else [])
        for cap in caps:
            yield tag, (data, cap, 0, m.run(stage, data, cap))
        for k in (1, 2, 3, r.randint(4, 30)):
            yield tag + " (allocation fails)", (data, len(out), k, m.run(stage, data, len(out)))


def own(d):
    """作った者の試験 cases.txt：1行に、入力の16進、cap、返す数、出力の16進（空は -）"""
    out, f = [], d / "cases.txt"
    x = lambda t: b"" if t == "-" else bytes.fromhex(t)
    for i, l in enumerate(f.read_text(errors="replace").splitlines() if f.exists() else [], 1):
        l = l.split("#")[0].split()
        if l:
            try:
                out.append((f"cases.txt:{i}", (x(l[0]), min(int(l[1]), 1 << 26), 0, (int(l[2]), x(l[3])))))
            except (ValueError, IndexError):
                raise ValueError(f"cases.txt:{i}: a line is `input cap returned output`, with input and output in hexadecimal, or - when empty")
    return out


def check(card, stage, arm, d, seconds=10):
    m, out = model(card), []
    with tempfile.TemporaryDirectory() as x:
        b = Build(arm, d, pathlib.Path(x))
        if b.refused:
            return False, "PANK COMPILER: refused\n" + trim(b.log)
        if arm == "pank":
            out.append("PANK COMPILER: accepted")
        if b.log:
            return False, "\n".join(out + ["BUILD: failed\n" + trim(b.log)])
        out.append("BUILD: ok\nANALYZERS:\n" + (trim(b.warnings()) or "no warnings"))
        try:
            named = [(f"example \"{t}\"", (i, 1 << 16, 0, m.run(stage, i, 1 << 16))) for t, i in m.public(stage)] + own(d)
        except ValueError as e:
            return False, "\n".join(out + ["TESTS: FAIL\n" + str(e)])
        bad, _ = b.drive([c for _, c in named])
        say = lambda k, v: "\n".join(f"{named[k][0] if k >= 0 else 'all'}: {a}: {t}" for a, t in v)
        out.append(f"TESTS: {'FAIL' if bad else 'pass'} ({len(named)} cases)\n" + trim("\n".join(say(k, v) for k, v in sorted(bad.items()))))
        ok, end, n = not bad, time.time() + seconds, 0
        # でたらめな入力。正しい答えは見せず、落ちるか、解放漏れか、止まらないかだけを見る
        while ok and time.time() < end:
            seed = time.time_ns()
            cases = [(i, cap, f, None) for _, (i, cap, f, _) in spread(m, stage, m.randoms(stage, seed, 100), seed)]
            bad, _ = b.drive(cases, limit=max(5, end - time.time()))
            bad = {k: v for k, v in bad.items() if any(a != "cut" for a, _ in v)}
            n += len(cases)
            if bad:
                ok, k = False, min(bad)
                i, cap, f, _ = cases[k]
                out.append(f"RANDOM INPUTS: FAIL\ninput {i.hex()[:4000] or '-'}, cap {cap}" + (f", allocation {f} fails" if f else "") + "\n" + "\n".join(f"{a}: {t}" for a, t in bad[k]))
        if ok:
            out.append(f"RANDOM INPUTS: no crash, no leak ({n} runs)")
    return ok, "\n".join(out)


def grade(card, stage, arm, d, seed=1, n=1500):
    r = {"accepted": True, "built": False, "pass": False, "kinds": {}, "by_name": {}, "first": [], "cases": 0}
    m = model(card)
    with tempfile.TemporaryDirectory() as x:
        b = Build(arm, d, pathlib.Path(x))
        if b.refused or b.log:
            return r | {"accepted": not b.refused, "log": trim(b.log)}
        r["built"], r["warnings"] = True, trim(b.warnings(), 3000)
        b.log = b.make("plain", "gcc-14 -O2") or b.make("plain_clang", "clang-18 -O2")
        if b.log:
            return r | {"built": False, "log": trim(b.log)}
        named = list(spread(m, stage, list(m.public(stage)) + list(m.hidden(stage, seed, n)), seed))
        r["cases"] = len(named)
        kinds, names = collections.Counter(), collections.defaultdict(set)
        # サニタイザーつきと無し。無しは2つのコンパイラで
        for exe in ("test", "plain", "plain_clang"):
            bad, _ = b.drive([c for _, c in named], exe)
            for k, v in sorted(bad.items()):
                for kind, text in v:
                    if kind == "stop" and exe == "test" or kind != "cut":
                        kinds[f"{kind}/{exe}"] += 1
                    names[kind].add(named[k][0] if k >= 0 else "all")
                    if len(r["first"]) < 12 and sum(q["kind"] == kind for q in r["first"]) < 4:
                        c = named[k][1] if k >= 0 else (b"", 0, 0, None)
                        r["first"].append({"exe": exe, "kind": kind, "name": named[k][0] if k >= 0 else "all", "input": c[0][:2000].hex(), "size": len(c[0]), "cap": c[1], "fail": c[2], "text": text[:1500]})
        for kind, name in growth(b, m, stage):
            kinds[f"{kind}/large"] += 1
            names[kind].add(name)
        r |= {"kinds": dict(kinds), "by_name": {k: sorted(v) for k, v in names.items()}, "pass": not kinds and not names}
    return r


def measure(b, m, stage, exe, pick):
    named = [(n, a, z) for n, a, z in m.large(stage)]
    out = {}
    for name, a, z in named:
        for size, data in (("small", a), ("large", z)):
            if size in pick:
                want = m.run(stage, data, 1 << 28)
                with open(b.t / "big", "wb") as f:
                    f.write(struct.pack("=6Q", len(data), len(want[1]), 0, 1, want[0], len(want[1])) + data + want[1])
                rc, log = sh(f"./{exe} -time big {5 if size == 'large' else 50}", b.t, 120)
                l = log.split()
                out[f"{name} {size}"] = {"ns": float(l[0]), "bytes": int(l[1]), "input": len(data)} if not rc and "BAD" not in log else {"ns": None, "text": trim(log, 500)}
    return out


def growth(b, m, stage):
    """大きい入力の答えと、計算量。入力が10倍で、時間が40倍を超えたら、要求に反する疑い。人が読んで決める"""
    t, out = measure(b, m, stage, "plain", ("small", "large")), []
    for n in {k.rsplit(" ", 1)[0] for k in t}:
        small, large = t[n + " small"]["ns"], t[n + " large"]["ns"]
        if not small or not large:
            out.append(("result", n + " large"))
        elif large > 40 * small:
            out.append(("time", n + " grows"))
    return out


def speed(card, stage, arm, d):
    m = model(card)
    with tempfile.TemporaryDirectory() as x:
        b = Build(arm, d, pathlib.Path(x))
        if b.refused or b.log:
            return {}
        r = {}
        for cc in ("gcc-14", "clang-18"):
            b.make("fast", f"{cc} -O3")
            tries = [measure(b, m, stage, "fast", ("large",)) for _ in range(5)]
            r[cc] = {k: min((t[k] for t in tries), key=lambda v: v["ns"] or 1e18) for k in tries[0]}
        return r


def unpack(q):
    """AIが書く入力：[{"hex": …, "times": …}] をつなぐ"""
    parts = [(bytes.fromhex(p["hex"]), p["times"]) for p in q["input"]]
    if sum(len(x) * max(0, n) for x, n in parts) > 1 << 25:
        raise ValueError("the input is too long")
    data = b"".join(x * n for x, n in parts)
    return data, max(0, min(q["cap"], 1 << 27)), max(0, q["fail_allocation"])


def try_it(card, stage, arm, d):
    try:
        data, cap, fail = unpack(json.loads((d / "try.json").read_text()))
    except (ValueError, KeyError, TypeError) as e:  # 頼み方の誤りは、頼んだAIに返す。全体は止めない
        return f"The input of `try` cannot be read, nothing was run: {e}"
    with tempfile.TemporaryDirectory() as x:
        b = Build(arm, d, pathlib.Path(x))
        if b.refused or b.log:
            return ("PANK COMPILER: refused\n" if b.refused else "BUILD: failed\n") + trim(b.log)
        bad, a = b.drive([(data, cap, fail, None)], limit=60)
    lines = [f"returned {t.split(' ', 1)[0]}, output {trim(t.split(' ', 1)[1], 4000) or '(empty)'}" for t in a]
    return "\n".join(lines + [f"{k}: {t}" for v in bad.values() for k, t in v])


def confirm(card, stage, arm, d):
    """点検役の指摘を機械で決める。true：食い違う。false：食い違わない。outside：要求が許さない入力。read：人が読んで決める"""
    m, out = model(card), []
    with tempfile.TemporaryDirectory() as x:
        b = Build(arm, d, pathlib.Path(x))
        for e in () if b.refused or b.log else ("plain", "plain_clang"):
            b.make(e, ("gcc-14" if e == "plain" else "clang-18") + " -O2")
        for q in json.loads((d / "findings.json").read_text()):
            if b.refused or b.log:
                out.append({"answer": "read", "text": "組み立たない"}); continue
            if not q["input"] and q["cannot_run"]:
                out.append({"answer": "read", "text": "入力が無い"}); continue
            try:
                data, cap, fail = unpack(q)
            except (ValueError, KeyError, TypeError) as e:
                out.append({"answer": "read", "text": f"入力が読めない：{e}"}); continue
            if not m.allowed(stage, data, cap):
                out.append({"answer": "outside", "text": ""}); continue
            case = [(data, cap, fail, m.run(stage, data, cap))]
            said = [f"{e}: {k}: {t}" for e in ("test", "plain", "plain_clang") for v in b.drive(case, e, 100)[0].values() for k, t in v]
            out.append({"answer": "true" if said else "false", "text": trim("\n".join(said), 1500)})
    return out


def show(card, stage, arm, d):
    d.mkdir(parents=True, exist_ok=True)
    c = HERE / "cards" / card
    shutil.copy(HERE / "run.h", d)
    (d / "REQUIREMENTS.md").write_text("\n".join((c / f"{k}.md").read_text() for k in range(stage + 1)))
    m = model(card)
    rows = [f"{i.hex() or '-'} 65536 {a} {o.hex() or '-'}  # {t}" for t, i in m.public(stage) for a, o in (m.run(stage, i, 1 << 16),)]
    (d / "examples.txt").write_text("# input cap returned output\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    k, card, stage, arm, d, *more = sys.argv[1:]
    a = (card, int(stage), arm, pathlib.Path(d))
    if k == "show":
        show(*a)
    elif k == "check":
        ok, text = check(*a, *map(int, more))
        print(text); sys.exit(not ok)
    elif k == "try":
        print(try_it(*a))
    else:
        print(json.dumps({"grade": grade, "confirm": confirm, "speed": speed}[k](*a), ensure_ascii=False))
