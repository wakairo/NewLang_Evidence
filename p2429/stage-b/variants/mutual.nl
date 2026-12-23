struct A { b: Option<ptr<B>>, v: u8 }
struct B { a: Option<ptr<A>>, w: u16 }
fn main() -> unit {
match try_allocate_one<A>() { None => { unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<A>(raw);
let p0 = loan_read(d) { |s| initialize(s0, A { b: Option<ptr<B>>::None, v: u8(4) }, s) };
let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@v) }; assert(v == u8(4));
let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<A>(e0); deallocate(a0, r0);
finalize_domain(d); unit }, }
}
