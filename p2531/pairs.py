"""Pairs of a program that CHECK refuses and a near one that it accepts (#2531).
usage: pairs.py COMPILER"""
import subprocess, sys, tempfile, os

DECL = """extern(c) type List;
extern(c) type Other;
unchecked extern(c) fn put(l: ref<write,List>, text: span<read,u8>) -> i32;
unchecked extern(c) fn flag(l: ref<read,List>) -> bool;
unchecked extern(c) fn two(a: ref<write,List>, b: ref<write,List>) -> unit;
unchecked extern(c) fn fill(a: ref<write,Array<u8,4>>) -> unit;
unchecked extern(c) fn look(a: ref<read,Array<u8,4>>) -> unit;
unchecked extern(c) fn wspan(d: span<write,u8>) -> unit;
unchecked extern(c) fn rspan(d: span<read,u8>) -> unit;
unchecked extern(c) fn wopt(d: Option<span<write,u8>>) -> unit;
unchecked extern(c) fn mv(d: span<write,u8>, s: span<read,u8>) -> unit;
unchecked extern(c) fn rr(d: span<read,u8>, s: span<read,u8>) -> unit;
unchecked extern(c) fn mopt(d: span<read,u8>, s: Option<span<write,u8>>) -> unit;
unchecked extern(c) fn one(x: ref<write,u8>, y: ref<read,u8>) -> unit;
unchecked extern(c) fn w1(x: ref<write,u8>) -> unit;
unchecked extern(c) fn r1(x: ref<read,u8>) -> unit;
unchecked extern(c) fn num() -> usize;
unchecked extern(c) fn yes(v: u8) -> bool;
"""
def f(body, head="l: ref<write,List>, m: ref<read,List>", result="unit"):
    return DECL + "fn f(%s) -> %s { %s }\n" % (head, result, body)
def m(body):
    return DECL + ("fn main() -> unit { let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(0)};\n"
        "loan_write(a) { |r| let s = array_span(r); %s }; }\n" % body)
def use(i):  # only the known value of the element proves this
    return "let k = usize(read(element(s, usize(%d)))); let v = read(element(s, k));" % i
def part(a, n): return "subspan(s, usize(%d), usize(%d))" % (a, n)
A, R = None, "refuse"
# (name, accepted, refused, expected code)
PAIRS = [
 # the type of C
 ("value parameter", f("unit", "l: ref<read,List>"), f("unit", "l: List"), "EXTERN-TYPE-POSITION"),
 ("result", f("flag(l)", "l: ref<read,List>", "bool"), f("l", "l: ref<read,List>", "ref<read,List>"), "EXTERN-TYPE-POSITION"),
 ("struct field", DECL+"struct S { l: u8 }\nfn f() -> unit { unit }\n", DECL+"struct S { l: List }\nfn f() -> unit { unit }\n", "EXTERN-TYPE-POSITION"),
 ("ref in a field", DECL+"struct S { l: u8 }\nfn f() -> unit { unit }\n", DECL+"struct S { l: ref<read,List> }\nfn f() -> unit { unit }\n", "EXTERN-TYPE-POSITION"),
 ("sum payload", DECL+"sum S { A, B(u8) }\nfn f() -> unit { unit }\n", DECL+"sum S { A, B(List) }\nfn f() -> unit { unit }\n", "EXTERN-TYPE-POSITION"),
 ("Array element", f("unit","a: ref<read,Array<u8,2>>"), f("unit","a: ref<read,Array<List,2>>"), "EXTERN-TYPE-POSITION"),
 ("span element", f("unit","a: span<read,u8>"), f("unit","a: span<read,List>"), "EXTERN-TYPE-POSITION"),
 ("Option", f("unit","a: Option<u8>"), f("unit","a: Option<List>"), "EXTERN-TYPE-POSITION"),
 ("heap array", f("match try_heap_array<u8>(usize(4)) { None => { unit }, Some(h) => { release_heap(h); unit }, }"), f("match try_heap_array<List>(usize(4)) { None => { unit }, Some(h) => { release_heap(h); unit }, }"), "EXTERN-TYPE-POSITION"),
 ("ptr", f("unit","a: ref<read,List>"), f("unit","a: ptr<List>"), "EXTERN-TYPE-POSITION"),
 ("link", DECL+"struct S { n: Option<ptr<S>>, v: u16, w: u8 }\nfn f() -> unit { unit }\n", DECL+"struct S { n: Option<ptr<List>>, v: u16, w: u8 }\nfn f() -> unit { unit }\n", "P3-UNKNOWN-TYPE"),
 ("exclusive ref", f("unit","a: ref<read,List>"), f("unit","a: ref<read,exclusive,List>"), None),
 ("read", f("let x = flag(m); unit"), f("let x = read(m); unit"), "EXTERN-TYPE-USE"),
 ("let", f("let x = flag(m); unit"), f("let x = m; unit"), "EXTERN-TYPE-USE"),
 ("block", f("let x = flag(m); unit"), f("let x = flag({ m }); unit"), "EXTERN-TYPE-USE"),
 ("choice", f("let x = if (yes(u8(1))) { flag(m) } else { flag(l) }; unit"), f("let x = flag(if (yes(u8(1))) { m } else { m }); unit"), "EXTERN-TYPE-USE"),
 ("ptr_from_ref", f("let x = flag(m); unit"), f("let x = ptr_from_ref(m); unit"), "EXTERN-TYPE-USE"),
 ("swap", f("two(l, l); unit"), f("swap(l, l); unit"), "EXTERN-TYPE-USE"),
 ("replace", f("two(l, l); unit"), f("let x = replace(l, u8(1)); unit"), None),
 ("store", f("two(l, l); unit"), f("store(l, u8(1)); unit"), None),
 ("field", f("let x = flag(m); unit"), f("let x = m@v; unit"), None),
 ("loan", f("let x = flag(m); unit"), f("loan_read(m) { |q| let x = flag(q); unit }"), None),
 ("Some", f("let x = flag(m); unit"), f("let x = Option<u8>::Some(m); unit"), None),
 ("weaken only", f("let x = flag(l); unit"), f("let x = put(m, t); unit", "m: ref<read,List>, t: span<read,u8>"), "P3-TYPE-MISMATCH"),
 ("two types", f("let x = flag(l); unit"), f("let x = flag(l); unit", "l: ref<read,Other>"), "P3-TYPE-MISMATCH"),
 # declarations
 ("unchecked", DECL+"unchecked extern(c) fn g() -> unit;\n", DECL+"extern(c) fn g() -> unit;\n", "EXTERN-UNCHECKED"),
 ("body", DECL+"unchecked extern(c) fn g() -> unit;\n", DECL+"unchecked extern(c) fn g() -> unit { unit }\n", "EXTERN-BODY"),
 ("generic", DECL+"unchecked extern(c) fn g() -> unit;\n", DECL+"unchecked extern(c) fn g<T>() -> unit;\n", None),
 ("language", DECL+"unchecked extern(c) fn g() -> unit;\n", DECL+"unchecked extern(rust) fn g() -> unit;\n", "EXTERN-LANGUAGE"),
 ("with export", DECL+"unchecked extern(c) fn g() -> unit;\n", DECL+"export(c) unchecked extern(c) fn g() -> unit;\n", None),
 ("nonnull mark", DECL+"unchecked extern(c) fn g(a: ref<read,u8>) -> unit;\n", DECL+"unchecked extern(c) fn g(nonnull a: ref<read,u8>) -> unit;\n", None),
 ("cstr mark", DECL+"unchecked extern(c) fn g(a: span<read,u8>) -> unit;\n", DECL+"unchecked extern(c) fn g(cstr a: span<read,u8>) -> unit;\n", None),
 ("Option value", DECL+"unchecked extern(c) fn g(a: Option<span<read,u8>>) -> unit;\n", DECL+"unchecked extern(c) fn g(a: Option<u8>) -> unit;\n", "EXTERN-PARAMETER"),
 ("struct argument", DECL+"struct P { a: u8, b: u8 }\nunchecked extern(c) fn g(a: ref<read,u8>) -> unit;\n", DECL+"struct P { a: u8, b: u8 }\nunchecked extern(c) fn g(a: ref<read,P>) -> unit;\n", "EXTERN-PARAMETER"),
 ("Option result", DECL+"unchecked extern(c) fn g() -> u8;\n", DECL+"unchecked extern(c) fn g() -> Option<u8>;\n", "EXTERN-RESULT"),
 ("keyword", DECL+"unchecked extern(c) fn g() -> u8;\n", DECL+"unchecked extern(c) fn register() -> u8;\n", "EXTERN-NAME"),
 ("same name", DECL+"unchecked extern(c) fn g() -> u8;\n", DECL+"unchecked extern(c) fn num() -> u8;\n", "P11-DUPLICATE-FUNCTION"),
 ("type keyword", DECL+"extern(c) type FILE;\n", DECL+"extern(c) type long;\n", "EXTERN-NAME"),
 ("words are names", "fn extern(type: u8) -> u8 { let c = type; c }\nfn main() -> unit { let v = extern(u8(1)); }\n", "fn extern(type: u8) -> u8 { let c = type; d }\nfn main() -> unit { let v = extern(u8(1)); }\n", None),
 ("exported ref", DECL+"export(c) fn e(nonnull l: ref<read,List>) -> bool { flag(l) }\n", DECL+"export(c) fn e(l: ref<read,List>) -> bool { flag(l) }\n", "EXPORT-PARAMETER"),
 ("exported value", DECL+"export(c) fn e(nonnull l: ref<read,List>) -> bool { flag(l) }\n", DECL+"export(c) fn e(l: List) -> bool { true }\n", "EXTERN-TYPE-POSITION"),
 # every value can be the result
 ("range of a result", m("let n = num(); if (n < usize(4)) { let v = read(element(s, n)); unit } else { unit }"), m("let n = num(); let v = read(element(s, n)); unit"), None),
 ("two equal calls", m("let n = num(); if (n < usize(4)) { let k = n; let v = read(element(s, k)); unit } else { unit }"), m("let n = num(); if (n < usize(4)) { let k = num(); let v = read(element(s, k)); unit } else { unit }"), None),
 ("equal calls, one argument", m("let y = yes(u8(1)); let k = if (y) { usize(3) } else { usize(9) }; if (y) { let v = read(element(s, usize(3))); } else { };"), m("let k = if (yes(u8(1))) { usize(3) } else { usize(9) }; if (yes(u8(1))) { let v = read(element(s, k)); } else { };"), None),
 ("assert", m("let n = num(); assert(n == usize(3));"), m("assert(num() == usize(3));"), "ASSERT-CONDITION-PROFILE"),
 # what C can write is forgotten
 ("write Array", m(use(0)+"fill(r);"), m("fill(r);"+use(0)), None),
 ("read Array", m(use(0)+"look(r);"), m("look(r);"+use(0)), None),
 ("write span", m("wspan(%s);"%part(1,3)+use(0)), m("wspan(%s);"%part(0,3)+use(0)), None),
 ("read span", m("rspan(%s);"%part(1,3)+use(0)), m("rspan(%s);"%part(0,3)+use(0)), None),
 ("write Option", m("wopt(Option<span<write,u8>>::None);"+use(0)), m("wopt(Option<span<write,u8>>::Some(s));"+use(0)), None),
 ("write ref", m("w1(element(s, usize(1)));"+use(0)), m("w1(element(s, usize(0)));"+use(0)), None),
 ("read ref", m("r1(element(s, usize(1)));"+use(0)), m("r1(element(s, usize(0)));"+use(0)), None),
 ("earlier value", m("let k = usize(read(element(s, usize(0)))); wspan(s); let v = read(element(s, k));"), m("wspan(s); let k = usize(read(element(s, usize(0)))); let v = read(element(s, k));"), None),
 ("write local", DECL+"fn main() -> unit { let x = u8(1); loan_write(x) { |r| r1(r); }; let a = Array<u8,2>{u8(1), u8(2)}; loan_read(a) { |q| let v = read(element(array_span(q), usize(1))); }; }\n",
   DECL+"fn main() -> unit { let x = u8(1); loan_write(x) { |r| w1(r); }; let a = Array<u8,2>{u8(1), u8(2)}; loan_read(a) { |q| let v = read(element(array_span(q), usize(x))); }; }\n", None),
 ("read local", DECL+"fn main() -> unit { let x = u8(1); loan_read(x) { |r| let y = r; }; let a = Array<u8,2>{u8(1), u8(2)}; loan_read(a) { |q| let v = read(element(array_span(q), usize(x))); }; }\n",
   DECL+"fn main() -> unit { let x = u8(1); loan_read(x) { |r| r1(r); }; let a = Array<u8,2>{u8(1), u8(2)}; loan_read(a) { |q| let v = read(element(array_span(q), usize(x))); }; }\n", None),
 ("read loan", m("unit").replace("loan_write","loan_read").replace("unit }; }", use(0)+"}; }"), m("look(r);").replace("loan_write","loan_read").replace("look(r); }; }", "look(r);"+use(0)+"}; }"), None),
 ("in a helper", DECL+"fn h(a: ref<read,Array<u8,4>>) -> unit { unit }\n"+m("h(r);"+use(0))[len(DECL):], DECL+"fn h(a: ref<read,Array<u8,4>>) -> unit { look(a) }\n"+m("h(r);"+use(0))[len(DECL):], None),
 ("in a loop", m("loop (i = usize(0)) { "+use(0)+" if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } };"), m("loop (i = usize(0)) { "+use(0)+" fill(r); if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } };"), None),
 ("in one arm", m("if (yes(u8(1))) { unit } else { unit };"+use(0)), m("if (yes(u8(1))) { fill(r); unit } else { unit };"+use(0)), None),
 ("length", m("wspan(s); let n = len(s); let v = read(element(s, n - usize(1)));"), m("wspan(s); let n = len(s); let v = read(element(s, n));"), None),
 # overlap
 ("spans", m("mv(%s, %s);"%(part(0,2),part(2,2))), m("mv(%s, %s);"%(part(0,2),part(1,2))), "EXTERN-OVERLAP"),
 ("read spans", m("rr(%s, %s);"%(part(0,2),part(1,2))), m("mv(%s, %s);"%(part(0,2),part(1,2))), "EXTERN-OVERLAP"),
 ("empty span", m("mv(%s, %s);"%(part(0,2),part(1,0))), m("mv(%s, %s);"%(part(0,2),part(1,1))), "EXTERN-OVERLAP"),
 ("Some span", m("mopt(%s, Option<span<write,u8>>::None);"%part(0,2)), m("mopt(%s, Option<span<write,u8>>::Some(%s));"%(part(0,2),part(1,2))), "EXTERN-OVERLAP"),
 ("refs", m("one(element(s, usize(0)), element(s, usize(1)));"), m("one(element(s, usize(0)), element(s, usize(0)));"), "EXTERN-OVERLAP"),
 ("unknown spans", f("mv(a, b)", "a: span<write,u8>, b: span<read,u8>"), m("mv(s, s);"), "EXTERN-OVERLAP"),
]
def run(compiler, text):
    with tempfile.NamedTemporaryFile("w", suffix=".nl", delete=False) as t: t.write(text)
    p = subprocess.run([compiler, "--check", t.name], capture_output=True, text=True); os.unlink(t.name)
    return p.returncode, (p.stderr.splitlines() or [""])[0].split(": ", 1)[-1]
if __name__ == "__main__":
    bad = 0
    for name, good, wrong, code in PAIRS:
        g, w = run(sys.argv[1], good), run(sys.argv[1], wrong)
        ok = g[0] == 0 and w[0] == 3 and (code is None or "[%s]" % code in w[1]) and "INTERNAL" not in w[1]
        bad += not ok
        print("ok  " if ok else "FAIL", name, "|", "" if g[0] == 0 else "ACCEPTED PROGRAM: %s %s |" % g, w[0], w[1][:110])
    print(len(PAIRS), "pairs,", bad, "wrong"); sys.exit(bad != 0)
