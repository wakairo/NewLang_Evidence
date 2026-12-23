struct Node { v: u16, next: Option<ptr<Node>> }
fn f(p: Option<ptr<Node>>) -> unit { unit }
fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s0 = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, Node { v: u16(4), next: Option<ptr<Node>>::None }, z) }; f(Option<ptr<Node>>::Some(p)); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<Node>(e); finalize_domain(d); deallocate(allocation, k); unit }, }; unit }
