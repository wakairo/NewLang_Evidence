struct Leaf { x: u16 }
struct Node { l: Option<ptr<Leaf>>, v: usize }
fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw);
let p0 = loan_read(d) { |s| initialize(s0, Node { l: Option<ptr<Leaf>>::None, v: usize(4) }, s) };
let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@v) }; assert(v == usize(4));
let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<Node>(e0); deallocate(a0, r0);
finalize_domain(d); unit }, }
}
