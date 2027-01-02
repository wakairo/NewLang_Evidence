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
export(c) fn go(n: usize, c: bool) -> u8 { match make(usize(1)) { No => { u8(0) }, Got(o0) => { match make(usize(2)) { No => { done(o0); u8(0) }, Got(m0) => { let b0 = weak(m0); let w = loop (a = o0, b = b0, i = usize(0)) { if (i < n) { continue(b, a, i + usize(1)); } else { done(b); break a; } }; let T { y: y2, a: a2, d: d2 } = w; let x = loan_read(d2) { |s| let r = ref_from_ptr(write, y2, s); store(r@k, u8(4)) }; let t = T { y: y2, a: a2, d: d2 }; done(t); u8(1) }, } }, } }
fn main() -> unit { let a = go(usize(0), true); let b = go(usize(1), false); let e = go(usize(2), true); let f = go(usize(3), false); unit }
