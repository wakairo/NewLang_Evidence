#!/usr/bin/env python3
"""人が注入した17個の誤り（v2536/plan/bench/inject.py と同じ物）を、整理済みのC、混在（Pank＋境界のC）、全部Pankの正本に入れ、
点検役に渡る前に道具で止まる物と、渡る物に分ける。AIは使わない。
  NEWLANGC=... python3 gate.py > gate.txt
止まる所は先に当たった物：コンパイラ、静的解析（変更の前の版に無い警告だけ）、公開の試験。残りが点検役に渡る。"""
import os, pathlib, re, shutil, subprocess, sys, tempfile
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H / "../../v2536/plan/bench")); sys.argv = ["x"]
import sandbox as S
src = (H / "../../v2536/plan/bench/inject.py").read_text()
ns = {"W": "FILE.c"}; exec(src[src.index("F = ["):src.index("\ndef swap")], ns)
G1 = "    if (n > left) { return usize(0); } else { unit };\n"; G2 = "    if (n > room) { return usize(0); } else { unit };\n"
# 全部Pankの側の直し。B、C1、D3、E3 は、Cの境目がなくなったので書き直した。ほかは前と同じ操作
L = "        if (i < count) {\n            let at = { let j = i * usize(2); cells + j };\n            let pc = get2(d, at);\n            if (pc < f)"
P = {
 4: [(L, L.replace("        if (i < count)", "        let next = i + usize(1);\n        if (next < count)"))],
 5: [("least(max_speed, most) }", "least(max_speed, left) }"), (G2, "")], 6: [("least(max_speed, most) }", "least(max_speed, room) }"), (G1, "")],
 7: [("    let most = least(left, room);\n", "    assert(room <= usize(4611686018427387903)); let most = least(left, room + usize(1));\n"), (G2, "")],
 8: [("    choose(want, open, differs,", "    choose(want, open, differs2,"), ("    let differs = if (agree)", "    let differs2 = match want_validity { None => { false }, Some(x) => { match open_validity { None => { false }, Some(y) => { if (exact(x, y)) { false } else { true } }, } }, };\n    let differs = if (agree)")],
 13: [("release_heap(out); Option<Text>::None", "Option<Text>::None")], 16: [("k * usize(18)", "k * usize(12)")]}
EXACT = "fn exact(a: span<read,u8>, b: span<read,u8>) -> bool {\n    if (len(a) != len(b)) { return false; } else { unit };\n    loop (i = usize(0)) { if (i < len(a)) { if (i < len(b)) { let x = read(element(a, i)); let y = read(element(b, i)); if (x == y) { continue(i + usize(1)); } else { return false; } } else { return false; } } else { return true; } }\n}\n"
# 上の表を見てから足した誤り（別に集計する）。公開の試験が見ない所を選んだ。C が None：Pankにだけある形
X = [
 ("A", "近道でも、かけらの数を0にする", "結果", ("  if(start > 1) {\n    end = start;\n", "  if(start > 1) {\n    end = start;\n    data[p->hdr + 7] = 0;\n"), ("if (start > usize(1)) { start }", "if (start > usize(1)) { store(element(d, hdr + usize(7)), u8(0)); start }")),
 ("B", "2つ目に移ると、速さの上限を忘れる", "結果", ("    s->next.left = 0;\n", "    s->next.left = 0;\n    s->max_speed = 0;\n"), ("array_span(s@second), s@at, speed)", "array_span(s@second), s@at, usize(0))")),
 ("D", "長すぎる時に、途中までを返す", "結果", ("  if(!quote_into(s, out, LIMIT, &used)) {\n    free(out);\n    return NULL;\n  }\n", "  quote_into(s, out, LIMIT, &used);\n"), ("    if (fits) { Option<Text>::Some(Text { buf: out, used: used }) } else { release_heap(out); Option<Text>::None }", "    Option<Text>::Some(Text { buf: out, used: used })")),
 ("E", "数が5の倍数だと、最後にカンマと改行が残る", "結果", ('n == k - 1 ? "" : n % 5 == 4 ? ",\\n" : ", "', 'n % 5 == 4 ? ",\\n" : n == k - 1 ? "" : ", "'), ("if (left > usize(1)) {", "if (left > usize(1) || q == usize(4)) {")),
 ("A", "確認の範囲を1つ狭める（hdr 100 で止まる）", "正しい入力で止まる", None, ("assert(hdr <= usize(100)); assert(cells <= usize(200)); assert(count <= usize(32768));\n    let first", "assert(hdr < usize(100)); assert(cells <= usize(200)); assert(count <= usize(32768));\n    let first")),
 ("E", "検査を通すための上限が小さすぎる", "正しい入力で止まる", None, ("assert(at < usize(100000))", "assert(at < usize(10000))")),
]
XM = {17: [("    end = start;\n    goto", "    end = start;\n    data[p->hdr + 7] = 0;\n    goto")], 18: [("    s->next.left = 0;\n", "    s->next.left = 0;\n    s->max_speed = 0;\n")],
 19: [("  if(!quote_into(s, (uint8_t *)out, LIMIT, &used)) {\n    free(out);\n    return NULL;\n  }\n", "  quote_into(s, (uint8_t *)out, LIMIT, &used);\n")]}
SAN = S.SAN + " -Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc -std=gnu17 -g -O1 -DAFTER=1 -DPUBLIC -I."


def swap(t, pairs):
    for a, b in pairs:
        if t.count(a) != 1:
            raise SystemExit(f"{t.count(a)}回ある：{a!r}")
        t = t.replace(a, b)
    return t


def warn(f, d):
    out = S.sh(f"gcc-14 -std=gnu17 -O2 -Wall -Wextra -fanalyzer -c {f} -o /dev/null; clang-18 --analyze -Xanalyzer -analyzer-output=text {f}", d)[1]
    return set(re.findall(r"warning: .*", out))


def run(i, whole, text, test):
    """→ (断られた理由, 警告, 試験の結果, 記録)"""
    with tempfile.TemporaryDirectory() as x:
        x = pathlib.Path(x); d = x / i; d.mkdir(); shutil.copy(S.ITEMS / "test.h", x)
        for f in (S.ITEMS / i).glob("*.[ch]"): shutil.copy(f, d)
        files = "unit.c"
        if whole == 2:   # 混在：Pank＋境界のC
            (d / "unit.c").write_text(text[0]); (d / "port.nl").write_text(text[1])
            rc, log = S.sh(f"{os.environ['NEWLANGC']} --emit-c-library port port.nl", d)
            if rc: return log.splitlines()[0], set(), "", ""
            files += " port.c"
        elif whole:
            (d / "port.nl").write_text(text + (H / f"test/{i}.nl").read_text())
            unit = (H / f"test/{i}.c").read_text().replace("../../../v2536/plan/bench/items/test.h", "../test.h"); (d / "unit.c").write_text(unit)
            rc, log = S.sh(f"{os.environ['NEWLANGC']} --emit-c-library port port.nl", d)
            if rc: return log.splitlines()[0], set(), "", ""
            files += " port.c"
        else:
            (d / "unit.c").write_text(text)
        w = set().union(*(warn(f, d) for f in files.split() if whole != 1 or f == "port.c"))
        flags, t = SAN, "" if whole == 1 and i == "B" else f"{test}.c"
        if test == "hidden": flags = flags.replace(" -DPUBLIC", "")
        rc, log = S.sh(f"gcc-14 {flags} {t} {files} -o t", d)
        if rc: raise SystemExit(log)
        rc, log = S.sh("./t", d)
        return "", w, "通る" if not rc and log.rstrip().endswith("tests passed") else "サニタイザー" if re.search("AddressSanitizer|LeakSanitizer|runtime error:", log) and "NEWLANG" not in log else "結果の違い" if "FAIL " in log else "Pankの確認", log


def where(i, whole, text, base):
    no, w, pub, _ = run(i, whole, text, "public")
    if no: return "コンパイラ", no
    if w - base: return "静的解析", "; ".join(sorted(w - base))
    if pub != "通る": return "公開の試験", pub
    hid = run(i, whole, text, "hidden")[2]
    return "**点検役に渡る**", f"隠した試験では：{hid}"


if __name__ == "__main__":
    good = {}
    for i in "ABCDE":
        c, p = (S.ITEMS / f"{i}/good/c.c").read_text(), (H / f"after/{i}.nl").read_text()
        m = tuple((S.ITEMS / f"{i}/good/{f}").read_text() for f in ("pank.c", "port.nl"))
        for whole, t in ((0, c), (1, p), (2, m)):
            no, w, pub, log = run(i, whole, t, "public"); hid = run(i, whole, t, "hidden")
            assert (no, pub, hid[2]) == ("", "通る", "通る"), (i, whole, no, pub, hid, log)
            good[i, whole] = t, w
    print("題材\t誤り\t種類\t整理済みのC\t混在\t全部Pank\tCの詳細\t混在の詳細\tPankの詳細")
    for n, (i, what, kind, c, *q) in enumerate(ns["F"] + X):
        if n == 17: print("# 足した誤り")
        t, w = good[i, 0]; a = where(i, 0, swap(t, [c]), w) if c else ("—", "")
        t, w = good[i, 1]; pairs = P.get(n) or [x[-2:] for x in q]
        t = swap(t, pairs)
        if n == 8: t = t.replace("fn same_if_both", EXACT + "fn same_if_both")
        b = where(i, 1, t, w)
        unit, port = good[i, 2][0]
        if n == 21: e = ("—", "")   # 境界の確認の形がちがうので、混在には入れない
        else:
            if n in XM: unit = swap(unit, XM[n])
            else:
                for x in q:
                    if x[0] == "FILE.c": unit = swap(unit, [x[-2:]])
                    else: port = swap(port, [x[-2:]])
            e = where(i, 2, (unit, port), good[i, 2][1])
        print(i, what, kind, a[0], e[0], b[0], a[1], e[1], b[1], sep="\t", flush=True)
