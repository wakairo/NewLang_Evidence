struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: usize, b: u8 }
sum S { N, Y(usize) }
sum K { A, B }
fn h(q: ref<write,usize>, c: bool, k: K) -> usize { match k { A => { store(q, usize(5)); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,usize>, c: bool, k: K) -> usize { h(q, c, k) }
fn run(c: bool, k: K) -> unit { match try_allocate_one<usize>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<usize>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, usize(1), s) }; let got = loan_read(life) { |s| let r = ref_from_ptr(write, p, s); hh(r, c, k) }; let after = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<usize>(k); finalize_domain(life); deallocate(allocation, f); assert(got == usize(5)); assert(after == usize(5)); unit }, } }
fn main() -> unit { run(true, K::A) }
