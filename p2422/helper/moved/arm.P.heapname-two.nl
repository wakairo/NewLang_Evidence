struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: P, b: u8 }
sum S { N, Y(P) }
sum K { A, B }
fn h(q: ref<write,P>, c: bool, k: K) -> P { match k { A => { store(q, P { v: u8(5), n: u8(6) }); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,P>, c: bool, k: K) -> P { h(q, c, k) }
fn run(c: bool, k: K) -> unit { match try_allocate_one<P>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<P>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, P { v: u8(1), n: u8(2) }, s) }; let got = loan_read(life) { |s| let r = ref_from_ptr(write, p, s); hh(r, c, k) }; let after = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<P>(k); finalize_domain(life); deallocate(allocation, f); assert(got@v == u8(5)); assert(got@n == u8(6)); assert(after@v == u8(5)); assert(after@n == u8(6)); unit }, } }
fn main() -> unit { run(true, K::A) }
