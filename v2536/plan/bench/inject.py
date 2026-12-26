#!/usr/bin/env python3
"""人が注入した誤りを、CとPankの正しい版に同じ形で入れ、どこで止まるかを数える（AIは使わない）。
  NEWLANGC=... python3 inject.py > inject.txt"""
import json, pathlib, sys, tempfile
import sandbox as S
W = "FILE.c"
# 題材、何の誤りか、種類、Cの直し、Pankの直し（port.nl、又は境界の unit.c）。C1とC2は境界のCの誤り
F = [
 ("A", "重なった空きの確認が無い（上流の本物と同じ）", "範囲外", ("    if(f + size > g)\n      return 0;\n", ""), ("if (e > g) { return usize(0); } else { unit };", "")),
 ("A", "中身の先頭が空きより後ろの時の確認が無い", "範囲外", (" || top > f", ""), ("    if (top > f) { return usize(0); } else { unit };\n", "")),
 ("A", "先頭側の指し先に、2つ目の空きの分を足さない", "結果", ("pc + size + size2)", "pc + size)"), ("put2(d, at, pc + all)", "put2(d, at, pc + sz)")),
 ("A", "2つ目の空きの大きさを2回足して動かす", "結果、範囲外", ("memmove(data + f + size + size2,", "memmove(data + f + size + 2 * size2,"), ("let to = a + two;", "let to2 = a + two; let to = to2 + two;")),
 ("A", "最後の指し先を直し忘れる", "結果", ("for(int i = 0; i < ncell; i++) {\n    uint8_t *slot", "for(int i = 0; i < ncell - 1; i++) {\n    uint8_t *slot"), ("        if (i < count) {\n            let at", "        let next = i + usize(1);\n        if (next < count) {\n            let at")),
 ("B", "上限をバッファの大きさと比べない（上流の本物と同じ）", "範囲外", ("size_t n = left <= room ? left : room;\n  if(speed && (uint64_t)speed < n)\n", "size_t n = left <= room ? left : room;\n  if(speed && (uint64_t)speed < left)\n"), (" && s < len(to)", "")),
 ("B", "上限を残りの長さと比べない", "範囲外", ("(uint64_t)speed < n)", "(uint64_t)speed < room)"), ("s < left && s < len(to)", "s < len(to)")),
 ("B", "バッファより1つ多く写す", "範囲外", ("left <= room ? left : room", "left <= room ? left : room + 1"), ("if (left <= len(to)) { left } else { len(to) }", "if (left <= len(to)) { left } else { let r = len(to); assert(r <= usize(4611686018427387903)); r + usize(1) }")),
 ("C", "validityの比べ方を直し忘れる", "結果", ("!same(r->uid", "strcmp(r->uid"), (W, "!same_text(r->uid", "strcmp(r->uid")),
 ("C", "Zだけ小文字にしない", "結果", ("x <= 'Z')\n", "x < 'Z')\n"), ("if (c <= u8(90))", "if (c < u8(90))")),
 ("C", "短い方の終わりを見ない", "範囲外", ("    if(x != y)\n      return false;\n    if(!x)\n      return true;\n", "    if(x != y && y)\n      return false;\n    if(!x)\n      return true;\n"), ("    if (len(a) != len(b)) { return false; } else { unit };\n", ""), ("            if (i < len(b)) {\n", "            if (i < len(a)) {\n")),
 ("D", "127を書き換えない", "結果", ("u > 126", "u > 127"), ("c > u8(126)", "c > u8(127)")),
 ("D", "バッファの残りを見ずに書く", "範囲外", ("  if(*used >= room)\n    return false;\n", "  (void)room;\n"), ("if (at < len(out)) { store(element(out, at), c); store(used, at + usize(1)); true } else { false }", "store(element(out, at), c); store(used, at + usize(1)); true")),
 ("D", "失敗した時に解放しない", "解放漏れ", ("    free(out);\n", ""), (W, "    free(out);\n", "")),
 ("E", "終わりの改行を残す", "結果", ('? "" : n % 5 == 4', '? "\\n" : n % 5 == 4'), ("            } else { break end; }", "            } else { put(to, end, u8(10)); break end + usize(1); }")),
 ("E", "表の1つ先を読む", "範囲外", ("n < k; n++", "n <= k; n++"), ("if (n < k) {", "if (n <= k) {")),
 ("E", "確保する大きさが足りない", "範囲外", ("(size_t)k * 18 + 1", "(size_t)k * 12"), (W, "(size_t)k * 18 + 1", "(size_t)k * 12")),
]


def swap(p, *pairs):
    t = p.read_text()
    for a, b in pairs:
        if t.count(a) != 1:
            raise SystemExit(f"{p}: {t.count(a)}回ある：{a!r}")
        t = t.replace(a, b)
    p.write_text(t)


def word(r, arm):
    if not r["accepted"]:
        return "コンパイラが断る" if "(precision)" in r["log"] else "コンパイラが別の理由で断る"
    s = {"sanitizer": "試験中にサニタイザー", "pank": "試験中にPankの確認", "test": "試験の結果の違い", "other": "ほかの止まり方", "": "止まらない"}[r["stop"]] if r["built"] else "組み立たない"
    return ("静的解析の警告＋" if r["warnings"] else "") + s


print("題材\t誤り\t種類\t整えたC\tPank＋境界のC\tPankの診断、又は警告")
for i, what, kind, c, *p in F:
    with tempfile.TemporaryDirectory() as x:
        d, e = pathlib.Path(x) / "c", pathlib.Path(x) / "p"
        S.put(d, i, "c", "good/c.c"); S.put(e, i, "pank", "good/pank.c", "good/port.nl")
        swap(d / "unit.c", c)
        for q in p:
            swap(e / ("unit.c" if q[0] == W else "port.nl"), q[-2:])
        a, b = S.grade(i, "c", d), S.grade(i, "pank", e)
        note = b["log"].splitlines()[0][:150] if not b["accepted"] else (b["warnings"] or a["warnings"]).replace("\n", " ")[:120]
        print(i, what, kind, word(a, "c"), word(b, "pank"), note, sep="\t", flush=True)
        if a["pass"] or b["pass"] or not a["built"]:
            print("  !!! 試験が見つけていない", a["log"][:300], b["log"][:300])
