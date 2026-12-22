struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }
fn main() -> unit {
let done = loop(i = usize(0)) { if (i < usize(3)) {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => { let d0 = lifetime_domain(); let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Node>(raw); let p0 = loan_read(d0) { |s| initialize(v0, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s) };
let e0 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(d0); unit }, };
continue(i + usize(1)); } else { break i; } };
unit }
