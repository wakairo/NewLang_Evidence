struct N { o: Option<ptr<N>>, v: u8 }
fn peek(p: ptr<u8>) -> u8 { loan_read_ptr(p) { |r| read(r) } }
fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(g) => {
 let OneBacking { allocation, raw } = g; let e = into_slot<N>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |s| initialize(e, N { o: Option<ptr<N>>::None, v: u8(1) }, s) };
 let z = u8(4); let zp = loan_read(z) { |r| ptr_from_ref(r) }; let t = peek(zp);
 let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let w = erase_slot<N>(e2); finalize_domain(d); deallocate(allocation, w); unit }, } }
