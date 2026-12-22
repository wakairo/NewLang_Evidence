struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: bool, b: u8 }
sum S { N, Y(bool) }
sum K { A, B }
fn h(q: ref<write,bool>, c: bool, k: K) -> bool { match k { A => { store(q, true); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,bool>, c: bool, k: K) -> bool { h(q, c, k) }
fn run(c: bool, k: K) -> unit { match try_allocate_one<bool>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<bool>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, false, s) }; let got = loan_read(life) { |s| let r = ref_from_ptr(write, p, s); hh(r, c, k) }; let after = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<bool>(k); finalize_domain(life); deallocate(allocation, f); let e_got = if (got) { u8(1) } else { u8(0) }; assert(e_got == u8(1));  let e_after = if (after) { u8(1) } else { u8(0) }; assert(e_after == u8(1));  unit }, } }
fn main() -> unit { run(true, K::A) }
