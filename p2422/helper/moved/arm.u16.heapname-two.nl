struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u16, b: u8 }
sum S { N, Y(u16) }
sum K { A, B }
fn h(q: ref<write,u16>, c: bool, k: K) -> u16 { match k { A => { store(q, u16(5)); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,u16>, c: bool, k: K) -> u16 { h(q, c, k) }
fn run(c: bool, k: K) -> unit { match try_allocate_one<u16>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<u16>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u16(300), s) }; let got = loan_read(life) { |s| let r = ref_from_ptr(write, p, s); hh(r, c, k) }; let after = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u16>(k); finalize_domain(life); deallocate(allocation, f); assert(got == u16(5)); assert(after == u16(5)); unit }, } }
fn main() -> unit { run(true, K::A) }
