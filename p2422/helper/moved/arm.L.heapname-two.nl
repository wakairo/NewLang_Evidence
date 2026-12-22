struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn h(q: ref<write,L>, c: bool, k: K) -> L { match k { A => { store(q, L::E); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,L>, c: bool, k: K) -> L { h(q, c, k) }
fn run(c: bool, k: K) -> unit { match try_allocate_one<L>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<L>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, L::F(u8(1)), s) }; let got = loan_read(life) { |s| let r = ref_from_ptr(write, p, s); hh(r, c, k) }; let after = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<L>(k); finalize_domain(life); deallocate(allocation, f); let e_got = match got { E => { u8(0) }, F(z) => { z }, }; assert(e_got == u8(0));  let e_after = match after { E => { u8(0) }, F(z) => { z }, }; assert(e_after == u8(0));  unit }, } }
fn main() -> unit { run(true, K::A) }
