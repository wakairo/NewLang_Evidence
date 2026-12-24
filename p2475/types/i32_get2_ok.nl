fn f(p: ptr<i32>, s: ref<read,LifetimeDomain>) -> i32 { let r = ref_from_ptr(read, p, s); read(r) }
fn g(s: ref<read,LifetimeDomain>, p: ptr<i32>) -> i32 { f(p, s) }
fn main() -> unit { match try_allocate_one<i32>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<i32>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, i32(4), z) };
 let q = loan_read(d) { |z| g(z, p) }; assert(q == i32(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<i32>(e); deallocate(own, k); finalize_domain(d); unit }, } }
