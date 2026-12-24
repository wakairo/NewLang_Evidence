struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u32 }
struct C { at: ptr<Node>, own: Allocation, life: LifetimeDomain }
fn free(c: C) -> u32 { let C { at, own, life } = c; let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@key) }; let eat = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(eat)); finalize_domain(life); k }
fn main() -> unit { let t = try_allocate_one<Node>(); let g = match t { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }