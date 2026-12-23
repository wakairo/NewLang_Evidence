struct Node { v: u16, next: Option<ptr<Node>> }
fn f(p: ref<read,Node>) -> Option<ptr<Node>> { read(p@next) }
fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s0 = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, Node { v: u16(4), next: Option<ptr<Node>>::None }, z) }; let q = loan_read(d) { |z| f(ref_from_ptr(read, p, z)) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<Node>(e); finalize_domain(d); deallocate(allocation, k); unit }, }; unit }
