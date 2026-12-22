fn f(r: ref<read,u8>, d: LifetimeDomain) -> u8 { finalize_domain(d); read(r) }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gg) => { let OneBacking { allocation, raw } = gg; let ee = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(ee, u8(7), s) }; let v = loan_read(life) { |s| f(ref_from_ptr(read, p, s), life) }; unit }, } }
