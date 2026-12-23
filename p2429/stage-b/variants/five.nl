struct Node { a: Option<ptr<Node>>, b: Option<ptr<Node>>, c: Option<ptr<Node>>, e: Option<ptr<Node>>, f: Option<ptr<Node>> }
fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let d = lifetime_domain();
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw);
let p0 = loan_read(d) { |s| initialize(s0, Node { a: Option<ptr<Node>>::None, b: Option<ptr<Node>>::None, c: Option<ptr<Node>>::None, e: Option<ptr<Node>>::None, f: Option<ptr<Node>>::None }, s) };

let e0 = loan_exclusive_read(d) { |z| destroy(p0, z) }; let r0 = erase_slot<Node>(e0); deallocate(a0, r0);
finalize_domain(d); unit }, }
}
