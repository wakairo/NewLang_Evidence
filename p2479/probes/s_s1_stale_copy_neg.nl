struct Node { next: Option<ptr<Node>>, key: u32 }
struct C { at: ptr<Node>, own: Allocation, life: LifetimeDomain }
fn free(c: C) -> u32 { let C { at, own, life } = c; let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@key) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)); finalize_domain(life); k }
struct K { at2: ptr<Node>, d: LifetimeDomain }
fn keep(c: C, d: LifetimeDomain) -> K { let C { at, own, life } = c; let z = free(C { at: at, own: own, life: life }); K { at2: at, d: d } }
fn main() -> unit { let c = match try_allocate_one<Node>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; let life = lifetime_domain(); let sl = into_slot<Node>(raw); let p = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, key: u32(5) }, s) }; C { at: p, own: allocation, life: life } }, }; let K { at2, d } = keep(c, lifetime_domain()); let k = loan_read(d) { |s| let r = ref_from_ptr(read, at2, s); read(r@key) }; finalize_domain(d) }
