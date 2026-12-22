fn g(r: ref<read,u8>) -> u8 { read(r) }
fn h(r: ref<write,u8>, v: u8) -> u8 { replace(r, v) }
fn f(c: bool) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gg) => { let OneBacking { allocation, raw } = gg; let ee = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(ee, u8(7), s) }; if (c) { let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let fz = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, fz); } else { unit }; let v = loan_read(life) { |s| g(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let fz = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, fz); unit }, } }
fn main() -> unit { f(false) }
