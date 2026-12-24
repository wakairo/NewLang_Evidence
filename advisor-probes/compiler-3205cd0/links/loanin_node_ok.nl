struct T { a: u16, next: Option<ptr<T>> }
fn f(p: ptr<T>, dd: ref<read,LifetimeDomain>) -> bool { let r = ref_from_ptr(read, p, dd); let v = read(r@a); if (v == u16(4)) { return true; } else { return false; } }
fn main() -> unit { match try_allocate_one<T>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<T>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, T { a: u16(4), next: Option<ptr<T>>::None }, z) };
 let q = loan_read(d) { |z| f(p, z) }; assert(q); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<T>(e); deallocate(own, k); finalize_domain(d); unit }, } }
