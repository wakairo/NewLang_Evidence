fn rel(p: ptr<u32>, a: Allocation, d: LifetimeDomain) -> unit { let z = loan_exclusive_read(d) { |k| destroy(p, k) }; finalize_domain(d); deallocate(a, erase_slot<u32>(z)) }
export(c) fn go() -> u8 { match try_allocate_one<u32>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: m, raw } = g; let d = lifetime_domain(); let p = loan_read(d) { |k| initialize(into_slot<u32>(raw), u32(1), k) }; rel(p, m, d); u8(1) }, } }
fn main() -> unit { unit }
