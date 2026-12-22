fn g(r: ref<read,u8>) -> u8 { read(r) }
fn h(r: ref<write,u8>, v: u8) -> u8 { replace(r, v) }
fn pass(r: ref<write,u8>) -> u8 { g(r) }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gg) => { let OneBacking { allocation, raw } = gg; let ee = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(ee, u8(7), s) }; let z = loan_read(life) { |s| h(ref_from_ptr(write, p, s), u8(250)) }; let v = loan_read(life) { |s| g(ref_from_ptr(read, p, s)) }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let fz = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, fz); let y = v + u8(10); unit }, } }
