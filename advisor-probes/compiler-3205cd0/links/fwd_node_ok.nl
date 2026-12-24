struct T { a: u16, next: Option<ptr<T>> }
fn f(p: ptr<T>, s: ref<read,LifetimeDomain>) -> u16 { let r = ref_from_ptr(read, p, s); read(r@a) }
fn g(p: ptr<T>, s: ref<read,LifetimeDomain>) -> u16 { f(p, s) }
fn h(s: ref<read,LifetimeDomain>, p: ptr<T>) -> u16 { g(p, s) }
fn main() -> unit { match try_allocate_one<T>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<T>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, T { a: u16(4), next: Option<ptr<T>>::None }, z) };
 let q = loan_read(d) { |z| h(z, p) }; assert(q == u16(4)); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<T>(e); deallocate(own, k); finalize_domain(d); unit }, } }
