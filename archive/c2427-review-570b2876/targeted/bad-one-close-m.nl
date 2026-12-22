sum K { A, B }
fn f(c: bool, s: K) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |z| initialize(e, u8(2), z) }; match s { A => { let kk = loan_exclusive_read(life) { |z| destroy(p, z) }; let fz = erase_slot<u8>(kk); finalize_domain(life); deallocate(allocation, fz); unit }, B => { unit }, }; u8(1) }, } }
fn main() -> unit { let a = f(true, K::A); let b = f(false, K::B); unit }
