struct Node { v: u16, pv: Option<ptr<Node>>, on: bool, nx: Option<ptr<Node>> }
fn main() -> unit {
match try_allocate_one<Node>() { None => {  unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw);
let p0 = loan_read(d) { |s| initialize(s0, Node { v: u16(100), pv: Option<ptr<Node>>::None, on: true, nx: Option<ptr<Node>>::None }, s) };
let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { unit }, Some(q) => { return unit;  let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; unit }, };
let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<Node>(e0); deallocate(a0, r0);
finalize_domain(d);
unit }, }
}
