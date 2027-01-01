#!/usr/bin/env python3
"""第34回、#2677 の審査（F）。古い根拠を「続く」と言ってはいけない変更。usage: break34.py DIR_OF_ASSURANCE NEWLANGC OUTDIR"""
import json, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import assurance as A
cc, out = sys.argv[2:4]; os.makedirs(out, exist_ok=True); bad = 0
def put(n, t): p = f"{out}/{n}"; open(p, "w").write(t); return p
def case(name, old, new, f, pick, mode="check", h0=("x",), h1=("x",)):
    """行 (関数 f、pick の入った operation か guarantee) は、続いてはいけない。"""
    global bad
    H = lambda c: [put(f"c{i}.h", x) for i, x in enumerate(c)]
    O = A.record(cc, put("old.nl", old), mode, H(h0)); N = A.record(cc, put("new.nl", new), mode, H(h1))
    if not (O["accepted"] and N["accepted"]): print("断られた", name, O.get("refused"), N.get("refused")); return
    D = A.diff(O, N); rows = [r for r in D["rows"] + D["lost"] if r["function"] == f and (pick in r["operation"] or pick == r["guarantee"])]
    on = [r for r in rows if r["after"] == "continues"]; bad += bool(on)
    print("続く  " if on else "止まる" if rows else "行なし", name, [(r["id"], r["ground"], r["after"]) for r in rows])
# 1 rests_on の漏れ：C を通って状態がつながる2つの入口
ST = "export(c) fn init(nonnull n: ref<write,usize>) -> unit { store(n, usize(4)); }\nexport(c) fn at(nonnull n: ref<read,usize>, nonnull a: ref<read,Array<u8,8>>) -> u8 { let i = read(n); assert(i < usize(8)); read(element(array_span(a), i)) }\n"
for m in ("check", "assume"):
    case(f"1a 別の入口が書く値に頼る assert（{m}）", ST, ST.replace("usize(4)", "usize(40)"), "at", "assert", m)
case("1b 同じ所の、範囲の中の読み（assume）", ST, ST.replace("usize(4)", "usize(40)"), "at", "element", "assume")
# 2 canon：言葉が局所の名前でもある
case("2a 引数の名前 read／write と、ref の向き", "export(c) fn f(nonnull a: ref<read,u8>, read: u8) -> u8 { read }\n", "export(c) fn f(nonnull a: ref<write,u8>, write: u8) -> u8 { write }\n", "f", "boundary")
case("2b 同じ、unchecked extern の宣言", "unchecked extern(c) fn e(a: ref<read,u8>, read: u8) -> u8;\nfn g(a: ref<write,u8>) -> u8 { u8(1) }\n", "unchecked extern(c) fn e(a: ref<write,u8>, write: u8) -> u8;\nfn g(a: ref<write,u8>) -> u8 { u8(1) }\n", "e", "extern")
case("2c Cの関数の名前（記号）と引数の名前", "unchecked extern(c, good) fn e(good: u8) -> u8;\n", "unchecked extern(c, evil) fn e(evil: u8) -> u8;\n", "e", "extern")
case("2d 同じ、呼ぶ側の答え", "unchecked extern(c, good) fn e(good: u8) -> u8;\nfn g(x: u8) -> u8 { e(x) }\n", "unchecked extern(c, evil) fn e(evil: u8) -> u8;\nfn g(x: u8) -> u8 { e(x) }\n", "g", "answer")
case("2f None と Some の向き（本体）", "fn f(x: Option<u8>, None: u8) -> u8 { match x { None => { u8(1) }, Some(v) => { v }, } }\n", "fn f(x: Option<u8>, None: u8) -> u8 { match x { Some(v) => { v }, None => { u8(2) }, } }\n", "f", "answer")
case("2g 変種の引数なし：構文が同じで extern の nonnull／cstr", "export(c) fn f(nonnull nonnull: span<read,u8>) -> usize { len(nonnull) }\n", "export(c) fn f(nonnull cstr: span<read,u8>) -> usize { len(cstr) }\n", "f", "boundary")
# 3 前提の落とし
UP = "fn low(x: u8) -> u8 { x / u8(2) }\nfn top(x: u8) -> u8 { assert(x < u8(9)); low(x) }\nfn main() -> u8 { top(u8(3)) }\n"
case("3a 呼ぶ側の assert（assume）の下の static", UP, UP.replace("u8(3)", "u8(200)"), "low", "every owner", "assume")
SIB = "fn low(x: u8) -> u8 { x / u8(2) }\nfn chk(x: u8) -> u8 { assert(x < u8(9)); x }\nfn main() -> u8 { let a = chk(u8(3)); low(a) }\n"
case("3b 前に走る兄弟の assert（assume）", SIB, SIB.replace("u8(3)", "u8(200)"), "low", "every owner", "assume")
EX = "unchecked extern(c) fn e() -> u8;\nfn g() -> u8 { let x = e(); assert(x < u8(9)); x }\n"
case("3c Cの約束を渡さない時の、Cの結果に頼る assert（check）", EX, EX, "g", "assert", h0=(), h1=())
case("3d 同じ（assume）", EX, EX, "g", "assert", "assume", (), ())
case("3e 片方だけ渡さない時の assert", EX, EX, "g", "assert", "assume", ("x",), ())
def prem(name, src, f, want, mode="check"):
    global bad
    R = A.record(cc, put("p.nl", src), mode, [put("c0.h", "x")]); assert R["accepted"], (name, R["refused"])
    rs = [r for r in R["rows"] if r["function"] == f and r["ground"] == "static"]; miss = [r["id"] for r in rs if not any(want in p for p in r["premises"])]; bad += bool(miss)
    print("前提なし" if miss else "ある", name, miss)
prem("3a' 前提の一覧", UP, "low", "assert", "assume"); prem("3b' 前提の一覧", SIB, "low", "assert", "assume")
print("崩れた例", bad)
