struct Links { nx: Option<ptr<Node>>, pv: Option<ptr<Node>> }
struct Node { l: Links, v: u16 }
fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw);
let p0 = loan_read(d) { |s| initialize(s0, Node { l: Links { nx: Option<ptr<Node>>::None, pv: Option<ptr<Node>>::None }, v: u16(7) }, s) };
let w = loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); replace(w@l, Links { nx: Option<ptr<Node>>::Some(p0), pv: Option<ptr<Node>>::None }) };
let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@l) }; match l@nx { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(7)); unit }, };
let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<Node>(e0); deallocate(a0, r0);
finalize_domain(d); unit }, }
}
