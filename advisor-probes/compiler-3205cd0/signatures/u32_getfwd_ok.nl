fn f(p: ptr<u32>, s: ref<read,LifetimeDomain>) -> u32 { let r = ref_from_ptr(read, p, s); read(r) }
fn g(p: ptr<u32>, s: ref<read,LifetimeDomain>) -> u32 { f(p, s) }
fn main() -> unit { match try_allocate_one<u32>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u32>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u32(4), z) };
 let q = loan_read(d) { |z| g(p, z) }; assert(q == u32(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u32>(e); deallocate(own, k); finalize_domain(d); unit }, } }
