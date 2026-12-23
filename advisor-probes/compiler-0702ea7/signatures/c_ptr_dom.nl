struct Node { v: u16, next: Option<ptr<Node>> }
fn f(p: ptr<u8>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r) }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s0 = into_slot<u8>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, u8(4), z) }; let q = loan_read(d) { |z| f(p, z) }; assert(q == u8(4)); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u8>(e); finalize_domain(d); deallocate(allocation, k); unit }, }; unit }
