fn f(s: Slot<Option<u8>>, z: ref<read,LifetimeDomain>) -> ptr<Option<u8>> { initialize(s, Option<u8>::Some(u8(4)), z) }
fn main() -> unit { match try_allocate_one<Option<u8>>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<Option<u8>>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| f(s0, z) };
 let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(match q { Some(v) => { v == u8(4) }, None => { false }, });
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<Option<u8>>(e); deallocate(own, k); finalize_domain(d); unit }, } }
