struct Node { next: Option<ptr<Node>>, key: u32 }
struct C { at: ptr<Node>, own: Allocation, life: LifetimeDomain }
fn free(c: C) -> u32 { let C { at, own, life } = c; let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@key) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)); finalize_domain(life); k }
fn maybe(c: C, f: bool) -> u32 { let C { at, own, life } = c; if (f) { let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)) } else { unit }; finalize_domain(life); u32(1) }
fn main() -> unit { let a = match try_allocate_one<Node>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; let life = lifetime_domain(); let sl = into_slot<Node>(raw); let p = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, key: u32(5) }, s) }; C { at: p, own: allocation, life: life } }, }; let k = maybe(a, true); unit }
