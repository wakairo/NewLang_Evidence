struct N { v: usize, k: u8 }
struct T { y: ptr<N>, a: Allocation, d: LifetimeDomain }
sum M { Got(T), No }
fn done(o: T) -> unit { let T { y, a, d } = o; let e = loan_exclusive_read(d) { |x| destroy(y, x) };
    let w = erase_slot<N>(e); deallocate(a, w); finalize_domain(d) }
fn make(v: usize) -> M { match try_allocate_one<N>() { None => { M::No }, Some(g) => {
    let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let p = into_slot<N>(raw);
    let y = loan_read(d) { |s| initialize(p, N { v: v, k: u8(2) }, s) };
    M::Got(T { y: y, a: allocation, d: d }) }, } }
fn weak(o: T) -> T { let T { y, a, d } = o; let z = loan_read(d) { |s| let q = ref_from_ptr(read, y, s); ptr_from_ref(q) }; T { y: z, a: a, d: d } }
export(c) fn go(n: usize, c: bool) -> u8 { match make(usize(1)) { No => { u8(0) }, Got(o0) => { let w = loop (o1 = o0, i1 = usize(0)) { if (i1 < n) { let u1 = loop (o2 = o1, i2 = usize(0)) { if (i2 < n) { let u2 = loop (o3 = o2, i3 = usize(0)) { if (i3 < n) { let u3 = loop (o4 = o3, i4 = usize(0)) { if (i4 < n) { let u4 = loop (o5 = o4, i5 = usize(0)) { if (i5 < n) { let u5 = loop (o6 = o5, i6 = usize(0)) { if (i6 < n) { match make(usize(2)) { Got(m) => { done(o6); continue(m, i6 + usize(1)); }, No => { break o6; }, } } else { break o6; } }; continue(u5, i5 + usize(1)); } else { break o5; } }; continue(u4, i4 + usize(1)); } else { break o4; } }; continue(u3, i3 + usize(1)); } else { break o3; } }; continue(u2, i2 + usize(1)); } else { break o2; } }; continue(u1, i1 + usize(1)); } else { break o1; } }; done(w); u8(1) }, } }
fn main() -> unit { let a = go(usize(0), true); let b = go(usize(1), false); let e = go(usize(2), true); let f = go(usize(3), false); unit }
