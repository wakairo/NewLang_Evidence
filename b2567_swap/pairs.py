#!/usr/bin/env python3
"""One caller, two implementations with the same signature. Does the caller still pass with B?
usage: pairs.py <newlangc> <outdir>"""
import subprocess,sys,os
cc,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
# name, signature, body A, body B, caller, prelude
P=[
("frame-read-ref","fn f(r: ref<read,u32>) -> u32","read(r)","u32(0)",
 "export(c) fn g(a: u32) -> u32 { let x = if (a < u32(100)) { a } else { u32(1) }; let z = loan_read(x) { |r| f(r) }; x * u32(1000) }"),
("types-only","fn f(a: u32) -> u32","a","{ a / u32(7) }","export(c) fn g(a: u32) -> u32 { f(a) }"),
("range","fn f(a: u32) -> u32","if (a < u32(10)) { a } else { u32(9) }","a",
 "export(c) fn g(a: u32) -> u32 { f(a) + u32(1) }"),
("range-tighter","fn f(a: u32) -> u32","if (a < u32(10)) { a } else { u32(9) }","if (a < u32(5)) { a } else { u32(4) }",
 "export(c) fn g(a: u32) -> u32 { f(a) + u32(1) }"),
("range-unused","fn f(a: u32) -> u32","if (a < u32(10)) { a } else { u32(9) }","a",
 "export(c) fn g(a: u32) -> u32 { f(a) }"),
("range-guarded","fn f(a: u32) -> u32","if (a < u32(10)) { a } else { u32(9) }","a",
 "export(c) fn g(a: u32) -> u32 { let x = f(a); if (x < u32(10)) { x + u32(1) } else { u32(0) } }"),
("equal-arg","fn f(a: usize) -> usize","a","if (a > usize(0)) { a - usize(1) } else { usize(0) }",
 "export(c) fn g(nonnull s: span<read,u8>, i: usize) -> u8 { if (i < len(s) && i > usize(0)) { let j = f(i); read(element(s, j)) } else { u8(0) } }"),
("less-equal-same-promise","fn f(a: usize, b: usize) -> usize","if (a < b) { a } else { b }","if (a < b) { a / usize(2) } else { b / usize(2) }",
 "export(c) fn g(nonnull s: span<read,u8>, n: usize) -> usize { len(subspan(s, usize(0), f(n, len(s)))) }"),
("less-equal-lost","fn f(a: usize, b: usize) -> usize","if (a < b) { a } else { b }","if (a < b) { b } else { a }",
 "export(c) fn g(nonnull s: span<read,u8>, n: usize) -> usize { len(subspan(s, usize(0), f(n, len(s)))) }"),
("quotient","fn f(a: usize) -> usize","a / usize(2)","a",
 "export(c) fn g(nonnull s: span<read,u8>) -> u8 { if (len(s) > usize(0)) { read(element(s, f(len(s)))) } else { u8(0) } }"),
("ref-write-untouched","fn f(r: ref<write,u32>) -> unit","unit","store(r, u32(4000000000))",
 "export(c) fn g(a: u32) -> u32 { if (a < u32(5)) { let x = a; loan_write(x) { |w| f(w) }; x * u32(1000) } else { u32(0) } }"),
("ref-write-range","fn f(r: ref<write,u32>) -> unit","store(r, u32(3))","store(r, u32(4000000000))",
 "export(c) fn g(a: u32) -> u32 { let x = a; loan_write(x) { |w| f(w) }; x * u32(1000) }"),
("field-untouched","fn f(p: ref<write,P>) -> unit","store(p@a, u32(1))","store(p@a, u32(1)); store(p@b, u32(9))",
 "struct P { a: u32, b: u32 }\nexport(c) fn g() -> u32 { let x = P { a: u32(0), b: u32(2) }; loan_write(x) { |w| f(w) }; x@b * u32(1000000000) }"),
("span-write-untouched","fn f(s: span<write,u8>) -> unit","unit","if (len(s) > usize(0)) { store(element(s, usize(0)), u8(200)); } else { unit }",
 "export(c) fn g(nonnull s: span<write,u8>) -> u8 { if (len(s) > usize(0)) { store(element(s, usize(0)), u8(3)); f(s); read(element(s, usize(0))) + u8(1) } else { u8(0) } }"),
("equal-arg-lost","fn f(a: usize) -> usize","a","if (a < usize(1000)) { a + usize(1) } else { a }",
 "export(c) fn g(nonnull s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, f(i))) } else { u8(0) } }"),
("variant-payload-range","fn f(a: u32) -> Option<u32>","if (a < u32(10)) { Option<u32>::Some(a) } else { Option<u32>::None }","Option<u32>::Some(a)",
 "export(c) fn g(a: u32) -> u32 { match f(a) { None => { u32(0) }, Some(i) => { i + u32(1) }, } }"),
("struct-field-range","struct R { a: u32 }\nfn f(a: u32) -> R","R { a: if (a < u32(10)) { a } else { u32(9) } }","R { a: a }",
 "export(c) fn g(a: u32) -> u32 { let r = f(a); r@a + u32(1) }"),
("overlap-new-owner","struct T { data: HeapArray<u8> }\nfn f(a: ref<read,T>, b: ref<write,T>) -> u8","u8(0)",
 "let s = array_span(a@data); match try_heap_array<u8>(usize(4)) { None => { unit }, Some(n) => { release_heap(replace(b@data, n)); }, }; if (len(s) > usize(0)) { read(element(s, usize(0))) } else { u8(0) }",
 "export(c) fn g() -> u8 { match try_heap_array<u8>(usize(16)) { None => { u8(0) }, Some(h) => { let t = T { data: h }; let x = loan_write(t) { |w| f(w, w) }; let T { data } = t; release_heap(data); x }, } }"),
("overlap-new-span","fn f(a: span<read,u8>, b: span<write,u8>) -> unit","unit","if (len(a) == len(b)) { copy_elements(b, a); } else { unit }",
 "export(c) fn g(nonnull w: span<write,u8>) -> unit { f(w, w) }"),
("loop-frame","fn f(o: ref<write,O>) -> unit","let n = read(o@n); if (n < usize(8)) { store(o@n, n + usize(1)); } else { unit }","store(o@n, usize(9))",
 "struct O { n: usize }\nexport(c) fn g(nonnull s: span<read,u8>) -> u8 { if (len(s) < usize(9)) { return u8(0); } else { unit }; let o = O { n: usize(0) }; loop (i = usize(0)) { if (i >= usize(5)) { break unit; } else { unit }; loan_write(o) { |w| f(w) }; continue(i + usize(1)); }; read(element(s, o@n)) }"),
("owner-length","fn f() -> Option<HeapArray<u8>>","try_heap_array<u8>(usize(16))","try_heap_array<u8>(usize(8))",
 "export(c) fn g() -> u8 { match f() { None => { u8(0) }, Some(h) => { let x = loan_read(h) { |r| read(element(array_span(r), usize(10))) }; release_heap(h); x }, } }"),
("owner-length-guarded","fn f() -> Option<HeapArray<u8>>","try_heap_array<u8>(usize(16))","try_heap_array<u8>(usize(8))",
 "export(c) fn g() -> u8 { match f() { None => { u8(0) }, Some(h) => { let x = loan_read(h) { |r| if (len(array_span(r)) > usize(10)) { read(element(array_span(r), usize(10))) } else { u8(0) } }; release_heap(h); x }, } }"),
("owner-kept","fn f(h: HeapArray<u8>) -> HeapArray<u8>","h","match try_heap_array<u8>(usize(8)) { None => { h }, Some(n) => { release_heap(h); n }, }",
 "export(c) fn g() -> u8 { match try_heap_array<u8>(usize(16)) { None => { u8(0) }, Some(h) => { let k = f(h); release_heap(k); u8(1) }, } }"),
("heap-field-exchange","fn f(t: ref<write,T>) -> unit","store(t@used, usize(0))","match try_heap_array<u8>(usize(4)) { None => { unit }, Some(n) => { release_heap(replace(t@data, n)); store(t@used, usize(0)); }, }",
 "struct T { data: HeapArray<u8>, used: usize }\nexport(c) fn g() -> u8 { match try_heap_array<u8>(usize(16)) { None => { u8(0) }, Some(h) => { let t = T { data: h, used: usize(1) }; loan_write(t) { |w| f(w) }; let T { data, used } = t; let x = loan_read(data) { |r| read(element(array_span(r), usize(10))) }; release_heap(data); x }, } }"),
("variant-relation","fn f(s: span<read,u8>, a: usize) -> Option<usize>","if (a < len(s)) { Option<usize>::Some(a) } else { Option<usize>::None }","Option<usize>::Some(a)",
 "export(c) fn g(nonnull s: span<read,u8>, a: usize) -> u8 { match f(s, a) { None => { u8(0) }, Some(i) => { read(element(s, i)) }, } }"),
("bool-relation","fn f(s: span<read,u8>, a: usize) -> bool","a < len(s)","true",
 "export(c) fn g(nonnull s: span<read,u8>, a: usize) -> u8 { if (f(s, a)) { read(element(s, a)) } else { u8(0) } }"),
("precondition-new","fn f(a: u32) -> u32","a","a + u32(1)","export(c) fn g(a: u32) -> u32 { f(a) }"),
("precondition-new-ok-here","fn f(a: u32) -> u32","a","a + u32(1)","export(c) fn g(a: u32) -> u32 { if (a < u32(9)) { f(a) } else { a } }"),
("precondition-assert","fn f(a: u32) -> u32","a","assert(a < u32(100)); a + u32(1)","export(c) fn g(a: u32) -> u32 { f(a) }"),
("overlap-new","fn f(r: ref<read,u32>, w: ref<write,u32>) -> unit","unit","store(w, u32(1)); let z = read(r); unit",
 "export(c) fn g(nonnull w: ref<write,u32>) -> unit { f(w, w) }"),
("wrong-meaning","fn f(a: u8) -> bool","a >= u8(48) && a <= u8(57)","a >= u8(49) && a <= u8(57)","export(c) fn g(a: u8) -> bool { f(a) }"),
("never-ends","fn f(a: u32) -> u32","a","loop (i = a) { continue(i); }","export(c) fn g(a: u32) -> u32 { f(a) }"),
]
def check(n,src):
    p=f"{out}/{n}.nl"; open(p,"w").write(src)
    r=subprocess.run([cc,"--check",p],capture_output=True,text=True)
    l=(r.stdout+r.stderr).strip().split("\n")[0]
    return r.returncode,l.replace(p+":","")
for n,sig,a,b,g in P:
    pre,_,g2=g.rpartition("\n")
    d=[check(f"{n}.{k}def",f"{pre}\n{sig} {{ {x} }}\n".lstrip()) for k,x in (("A",a),("B",b))]
    c=[check(f"{n}.{k}",f"{pre}\n{sig} {{ {x} }}\n{g2}\n".lstrip()) for k,x in (("A",a),("B",b))]
    print(f"{n:26} def A{d[0][0]} B{d[1][0]} | use A{c[0][0]} B{c[1][0]}  {'A:'+c[0][1][:150] if c[0][0] else ''} {'B:'+c[1][1][:150] if c[1][0] else ''}{'  DB:'+d[1][1][:120] if d[1][0] else ''}")
