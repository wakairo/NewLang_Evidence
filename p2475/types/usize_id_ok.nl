fn f(p: ptr<usize>) -> ptr<usize> { p }
fn main() -> unit { match try_allocate_one<usize>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<usize>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, usize(4), z) };
 let q0 = f(p); let q = loan_read(d) { |z| let r = ref_from_ptr(read, q0, z); read(r) }; assert(q == usize(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<usize>(e); deallocate(own, k); finalize_domain(d); unit }, } }
