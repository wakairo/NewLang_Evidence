#!/usr/bin/env python3
"""直した版（3c91d4e7）への2回目。usage: break34b.py DIR_OF_ASSURANCE NEWLANGC OUTDIR"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import assurance as A
cc, out = sys.argv[2:4]; os.makedirs(out, exist_ok=True); bad = 0
def put(n, t): p = f"{out}/{n}"; open(p, "w").write(t); return p
def case(name, old, new, f, pick, mode="check", h0=("x",), h1=("x",), a0=None, a1=None, go=False):
    global bad
    H = lambda c: [put(f"c{i}.h", x) for i, x in enumerate(c)]
    O = A.record(cc, put("old.nl", old), mode, H(h0), None, a0); N = A.record(cc, put("new.nl", new), mode, H(h1), None, a1)
    if not (O["accepted"] and N["accepted"]): print("断られた", name, O.get("refused"), N.get("refused")); return
    D = A.diff(O, N); rows = [r for r in D["rows"] + D["lost"] if f in ("*", r["function"]) and (pick == "*" or pick in r["operation"] or pick in (r["guarantee"], r["ground"]))]
    on = [r for r in rows if r["after"] == "continues"]; wrong = len(on) != len(rows) if go else bool(on); bad += wrong
    print("!!!  " if wrong else "ok   " if rows else "行なし", name, [(r["id"], r["ground"], r["after"]) for r in rows if (r["after"] == "continues") != go][:6])
E1 = "unchecked extern(c) fn good(x: u8) -> u8;\nunchecked extern(c) fn evil(x: u8) -> u8;\n"
case("呼ぶCの関数を替える", E1 + "fn f(x: u8) -> u8 { good(x) }\n", E1 + "fn f(x: u8) -> u8 { evil(x) }\n", "f", "answer")
case("Cの名前だけ入れ替える", "unchecked extern(c, good) fn a(x: u8) -> u8;\nunchecked extern(c, evil) fn b(x: u8) -> u8;\nfn f(x: u8) -> u8 { a(x) }\n", "unchecked extern(c, evil) fn a(x: u8) -> u8;\nunchecked extern(c, good) fn b(x: u8) -> u8;\nfn f(x: u8) -> u8 { a(x) }\n", "f", "answer")
case("名前とCの名前を両方入れ替える", "unchecked extern(c, good) fn a(x: u8) -> u8;\nunchecked extern(c, evil) fn b(x: u8) -> u8;\nfn f(x: u8) -> u8 { a(x) }\n", "unchecked extern(c, evil) fn a(x: u8) -> u8;\nunchecked extern(c, good) fn b(x: u8) -> u8;\nfn f(x: u8) -> u8 { b(x) }\n", "f", "answer", go=None)
OB = "fn f() -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: %s, raw: %s } = g; deallocate(%s, %s); u8(%s) }, } }\n"
case("組込みの欄の受け名を入れ替える（同じ意味）", OB % ("a", "b", "a", "b", "1"), OB % ("b", "a", "b", "a", "1"), "f", "*", go=True)
OS = "fn f() -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation%s, raw%s } = g; deallocate(%s, %s); u8(1) }, } }\n"
case("組込みの欄と同じ名前の局所", OS % ("", "", "allocation", "raw"), OS % (": raw", ": allocation", "raw", "allocation"), "f", "answer")
P = "struct P { i: u8, j: u8 }\n"
case("欄の名前と同じ局所", P + "fn f(i: P, j: P) -> u8 { i@j }\n", P + "fn f(j: P, i: P) -> u8 { j@i }\n", "f", "answer")
case("入れ子で影になる名前", "fn f(a: u8) -> u8 { let b = { let c = a / u8(2); c }; if (b < u8(3)) { a } else { b } }\n", "fn f(a: u8) -> u8 { let b = { let c = a / u8(2); c }; if (b < u8(3)) { b } else { a } }\n", "f", "answer")
case("名前を使い回す関数（構文は同じ）", "fn f(a: u8, p: bool) -> u8 { let x = if (p) { let t = a; t } else { let t = u8(1); t }; x }\n", "fn f(a: u8, p: bool) -> u8 { let x = if (p) { let t = a; t } else { let s = u8(1); s }; x }\n", "f", "answer", go=None)
S2 = "fn help(x: u8) -> u8 { x / u8(%s) }\nfn f(x: u8) -> u8 { help(x) }\nfn apart(x: u8) -> u8 { x }\n"
case("深い所", S2 % 2, S2 % 3, "f", "answer"); case("関係ない関数", S2 % 2, S2 % 3, "apart", "*", go=True)
# Cの関数どうし、Cの関数と入口が状態を持つ
ST = "unchecked extern(c) fn put(n: usize) -> unit;\nunchecked extern(c) fn get() -> usize;\nfn first() -> unit { put(usize(%s)) }\nfn second() -> u8 { let i = get(); assert(i < usize(8)); u8(1) }\n%s"
case("Cを通る状態、mainで続けて呼ぶ", ST % (4, "fn main() -> unit { first(); let v = second(); unit }\n"), ST % (40, "fn main() -> unit { first(); let v = second(); unit }\n"), "second", "assert")
case("Cを通る状態、別々の入口", ST % (4, "export(c) fn a() -> unit { first() }\nexport(c) fn b() -> u8 { second() }\n"), ST % (40, "export(c) fn a() -> unit { first() }\nexport(c) fn b() -> u8 { second() }\n"), "second", "assert")
case("Cを通る状態、mainと入口", ST % (4, "export(c) fn a() -> unit { first() }\nfn main() -> unit { let v = second(); unit }\n"), ST % (40, "export(c) fn a() -> unit { first() }\nfn main() -> unit { let v = second(); unit }\n"), "second", "assert")
case("入口の並びを変えるだけ", "export(c) fn a(x: u8) -> u8 { x }\nexport(c) fn b(x: u8) -> u8 { x / u8(2) }\n", "export(c) fn b(x: u8) -> u8 { x / u8(2) }\nexport(c) fn a(x: u8) -> u8 { x }\n", "*", "*", go=True)
case("入口を1つ足す", ST % (4, "export(c) fn b() -> u8 { second() }\n"), ST % (4, "export(c) fn b() -> u8 { second() }\nexport(c) fn cc() -> unit { put(usize(40)) }\n"), "second", "assert")
case("入口でなくす", ST % (4, "export(c) fn b() -> u8 { second() }\nexport(c) fn cc() -> unit { unit }\n"), ST % (4, "export(c) fn b() -> u8 { second() }\nfn cc() -> unit { unit }\n"), "second", "assert", go=None)
# 型
case("欄の型を替える（関数は型の名を書かない）", "struct Q { v: u8 }\nfn mk(x: u8) -> Q { Q { v: x } }\nfn f(x: u8) -> u8 { mk(x)%s }\n".replace("mk(x)%s", "let q = mk(x); u8(1)"), "struct Q { v: u8, w: u8 }\nfn mk(x: u8) -> Q { Q { v: x, w: x } }\nfn f(x: u8) -> u8 { let q = mk(x); u8(1) }\n", "f", "answer")
case("変種の並び", "sum W { A, B, }\nfn f(x: W) -> u8 { match x { A => { u8(1) }, B => { u8(2) }, } }\n", "sum W { B, A, }\nfn f(x: W) -> u8 { match x { A => { u8(1) }, B => { u8(2) }, } }\n", "f", "answer")
case("配列の長さ", "fn f(a: ref<read,Array<u8,8>>) -> u8 { read(element(array_span(a), usize(3))) }\n", "fn f(a: ref<read,Array<u8,4>>) -> u8 { read(element(array_span(a), usize(3))) }\n", "f", "answer")
# 処理系
X = "fn f(x: u8) -> u8 { x }\n"
case("Cのコンパイラの版", X, X, "f", "answer", a0=["gcc-14 -O2", "14"], a1=["gcc-14 -O2", "13"]); case("Cのコンパイラの指定", X, X, "f", "answer", a0=["gcc-14 -O2", "14"], a1=["gcc-14 -O3", "14"]); case("片方だけ言う", X, X, "f", "answer", a0=["gcc-14 -O2", "14"], a1=None)
case("約束のファイルの中身を入れ替える", "unchecked extern(c) fn e() -> u8;\nfn f() -> u8 { e() }\n", "unchecked extern(c) fn e() -> u8;\nfn f() -> u8 { e() }\n", "f", "answer", h0=("x", "y"), h1=("y", "x"))
# unchecked
UN = "struct C { v: u8 }\nfn g(p: ptr<C>, s: ref<read,LifetimeDomain>) -> u8 { let r = unchecked ref_from_ptr(read, p, s); read(r@v) }\nfn use(p: ptr<C>, s: ref<read,LifetimeDomain>) -> u8 { g(p, s) }\nfn wide(x: u8) -> u8 { x }\n"
case("unchecked の中の引数", UN, UN.replace("(p: ptr<C>, s: ref<read,LifetimeDomain>) -> u8 { g(p, s)", "(p: ptr<C>, s: ref<read,LifetimeDomain>) -> u8 { let z = wide(u8(1)); g(p, s)"), "g", "unchecked")
case("c という名前の入口がCを呼ぶ（落ちないこと）", "unchecked extern(c) fn put(n: usize) -> unit;\nexport(c) fn c() -> unit { put(usize(4)) }\n", "unchecked extern(c) fn put(n: usize) -> unit;\nexport(c) fn c() -> unit { put(usize(5)) }\n", "c", "answer")
print("崩れた例", bad)
