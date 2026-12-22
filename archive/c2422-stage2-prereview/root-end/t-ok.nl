fn g(r: ref<read,u8>) -> u8 { read(r) }
fn h(r: ref<write,u8>, v: u8) -> u8 { replace(r, v) }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gg) => { let OneBacking { allocation, raw } = gg; let ee = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(ee, u8(7), s) }; let v = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); let a = g(r); let b = g(r); a }; let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let fz = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, fz); assert(v == u8(7)); unit }, } }
