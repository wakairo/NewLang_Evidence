struct Node { next: Option<ptr<Node>>, key: u32 }
fn relay(g: OneBacking) -> OneBacking { g }
fn put(g: OneBacking, life: LifetimeDomain) -> LifetimeDomain { let OneBacking { allocation, raw } = g; let sl = into_slot<Node>(raw); let p = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, key: u32(4) }, s) }; let e = loan_exclusive_read(life) { |x| destroy(p, x) }; deallocate(allocation, erase_slot<Node>(e)); life }
fn main() -> unit { let g = match try_allocate_one<Node>() { None => { return unit; }, Some(p) => { p }, }; finalize_domain(put(g, lifetime_domain())) }
