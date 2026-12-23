struct In { a: u8, b: usize }
struct Node { nx: Option<ptr<Node>>, i: In, on: bool }
fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw);
let p0 = loan_read(d) { |s| initialize(s0, Node { nx: Option<ptr<Node>>::None, i: In { a: u8(3), b: usize(9) }, on: true }, s) };
let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@i) }; assert(v@b == usize(9));
let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<Node>(e0); deallocate(a0, r0);
finalize_domain(d); unit }, }
}
