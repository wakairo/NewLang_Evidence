struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn run(w: ref<write,u8>) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u8(2), s) }; loan_read(life) { |s| store(w, read(ref_from_ptr(read, p, s))) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f); u8(4) }, } }
fn main() -> unit { let x = u8(1); let a = loan_write(x) { |w| run(w) }; assert(a == u8(4)); let q = x; assert(q == u8(2)); unit }
