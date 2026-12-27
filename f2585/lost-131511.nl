extern(c) type List;
extern(c) type Item;
unchecked extern(c) fn num() -> usize;
unchecked extern(c) fn same(k: usize) -> usize;
unchecked extern(c) fn small() -> u8;
unchecked extern(c) fn yes() -> bool;
unchecked extern(c) fn w1(x: ref<write,usize>) -> unit;
unchecked extern(c) fn r1(x: ref<read,usize>) -> unit;
unchecked extern(c) fn wb(x: ref<write,bool>) -> unit;
unchecked extern(c) fn wa(x: ref<write,Array<usize,3>>) -> unit;
unchecked extern(c) fn ra(x: ref<read,Array<usize,3>>) -> unit;
unchecked extern(c) fn ws(d: span<write,u8>) -> unit;
unchecked extern(c) fn rs(d: span<read,u8>) -> unit;
unchecked extern(c) fn wz(d: span<write,usize>) -> unit;
unchecked extern(c) fn rz(d: span<read,usize>) -> usize;
unchecked extern(c) fn wo(d: Option<span<write,usize>>) -> unit;
unchecked extern(c) fn mv(d: span<write,usize>, s: span<read,usize>) -> unit;
unchecked extern(c) fn oo(d: Option<span<write,usize>>, s: Option<span<read,usize>>) -> unit;
unchecked extern(c) fn xy(x: ref<write,usize>, y: ref<read,usize>) -> unit;
unchecked extern(c) fn lput(l: ref<write,List>, d: span<read,usize>) -> unit;
unchecked extern(c) fn lnum(l: ref<read,List>) -> usize;
unchecked extern(c) fn ltwo(a: ref<write,List>, b: ref<read,List>) -> unit;
unchecked extern(c) fn litem(a: ref<write,List>, b: ref<read,Item>) -> unit;
struct R { a: usize, b: usize }
struct T { data: HeapArray<usize>, used: usize }
fn see(x: usize) -> unit { unit }
fn hz(d: span<write,usize>) -> unit { wz(d) }
fn hc(d: span<write,usize>, c: bool) -> unit { if (c) { wz(d); return unit; } else { unit }; unit }
fn h1(d: ref<write,usize>) -> unit { w1(d) }
fn hr(d: span<write,usize>) -> usize { rz(d) }
fn hm(d: span<write,usize>, s: span<read,usize>) -> unit { mv(d, s) }
fn hR(q: ref<write,R>) -> unit { w1(q@b) }
fn hs(d: span<write,usize>, v: usize) -> unit { if (usize(0) < len(d)) { store(element(d, usize(0)), v) } else { unit } }
fn hw(d: span<write,usize>) -> usize { wz(d); num() }
fn hl(d: span<write,usize>) -> unit { loop (i = usize(0)) { if (i < len(d)) { w1(element(d, i)); continue(i + usize(1)); } else { break unit; } } }
fn f(n: usize, c: bool) -> unit { let a = Array<usize,3>{usize(0), usize(1), usize(2)}; let e0 = Array<usize,3>{usize(2), usize(0), usize(1)}; let b = Array<usize,3>{usize(0), usize(0), usize(0)}; let b2 = Array<usize,2>{usize(0), usize(0)}; let q = R { a: usize(0), b: usize(1) }; let t0 = usize(1); loan_write(a) { |xr| loan_write(e0) { |er| loan_read(b) { |yr| loan_read(b2) { |zr| loan_write(q) { |r| loan_write(t0) { |t| let x = array_span(xr); let e = array_span(er); let y3 = array_span(yr); let y2 = array_span(zr); let v1 = read(element(x, usize(0))); mv(x, e); if (v1 < v1) { wz(subspan(e, usize(1), usize(2))); if (v1 < v1) { if (usize(2) < len(e)) { store(element(e, usize(2)), v1) } else { unit }; let v2 = if (v1 < len(x)) { read(element(x, v1)) } else { usize(0) }; unit } else { if (v1 < len(y3)) { see(read(element(y3, v1))) } else { unit }; unit }; if (v1 < len(e)) { store(element(e, v1), usize(1)) } else { unit }; if (v1 < len(y2)) { see(read(element(y2, v1))) } else { unit }; unit } else { hc(subspan(e, usize(1), usize(1)), c); let v3 = read(element(e, v1)); unit }; let v4 = read(element(e, v1)); let v5 = read(element(x, v4)); see(read(element(y3, v4))); unit } } } } } } }
fn main() -> unit { unit }
