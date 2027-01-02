struct N { v: usize, k: u8 }
struct T { y: ptr<N>, a: Allocation, d: LifetimeDomain }
struct Pr { t: T, k: usize }
sum M { Got(T), No }
fn done(o: T) -> unit { let T { y, a, d } = o; let e = loan_exclusive_read(d) { |x| destroy(y, x) };
    let w = erase_slot<N>(e); deallocate(a, w); finalize_domain(d) }
fn make(v: usize) -> M { match try_allocate_one<N>() { None => { M::No }, Some(g) => {
    let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let p = into_slot<N>(raw);
    let y = loan_read(d) { |s| initialize(p, N { v: v, k: u8(2) }, s) };
    M::Got(T { y: y, a: allocation, d: d }) }, } }
fn weak(o: T) -> T { let T { y, a, d } = o; let z = loan_read(d) { |s| let q = ref_from_ptr(read, y, s); ptr_from_ref(q) }; T { y: z, a: a, d: d } }
export(c) fn go(n: usize, c: bool) -> u8 { match make(usize(1)) { No => { u8(0) }, Got(o0) => { let w = loop (o = o0, i = usize(0), k = usize(1)) { if (i < n) { match make(usize(3)) { Got(m) => { done(o); continue(m, i + usize(1), usize(200)); }, No => { break Pr { t: o, k: k }; }, } } else { break Pr { t: o, k: k }; } }; let Pr { t: w1, k } = w; let T { y: y2, a: a2, d: d2 } = w1; let x = loan_read(d2) { |s| let r = ref_from_ptr(read, y2, s); read(r@v) }; let t = T { y: y2, a: a2, d: d2 }; match try_heap_array<u8>(usize(8)) { None => { done(t); u8(0) }, Some(h) => {  let z = loan_read(h) { |q| let s = array_span(q); read(element(s, k)) }; release_heap(h); done(t); z }, } }, } }
fn main() -> unit { let a = go(usize(0), true); let b = go(usize(1), false); let e = go(usize(2), true); let f = go(usize(3), false); unit }
