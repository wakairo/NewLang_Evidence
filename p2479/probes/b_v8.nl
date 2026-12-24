struct Node { next: Option<ptr<Node>>, key: u32 }
fn put(g: OneBacking, life: LifetimeDomain) -> LifetimeDomain { let OneBacking { allocation, raw } = g; let sl = into_slot<Node>(raw); let r = erase_slot<Node>(sl); deallocate(allocation, r); life }
fn main() -> unit { let g = match try_allocate_one<Node>() { None => { return unit; }, Some(p) => { p }, }; let l = put(g, lifetime_domain()); finalize_domain(l) }
