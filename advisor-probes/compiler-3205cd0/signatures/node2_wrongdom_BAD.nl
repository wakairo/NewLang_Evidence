struct T { a: u16, next: Option<ptr<T>>, prev: Option<ptr<T>> }
fn f(p: ptr<T>, s: ref<read,LifetimeDomain>) -> u16 { let r = ref_from_ptr(read, p, s); read(r@a) }
fn main() -> unit { match try_allocate_one<T>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<T>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, T { a: u16(4), next: Option<ptr<T>>::None, prev: Option<ptr<T>>::None }, z) };
 let d2 = lifetime_domain(); let q = loan_read(d2) { |z| f(p, z) }; finalize_domain(d2);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<T>(e); deallocate(own, k); finalize_domain(d); unit }, } }
