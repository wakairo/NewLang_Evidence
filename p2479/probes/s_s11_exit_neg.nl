struct Node { next: Option<ptr<Node>>, key: u32 }
struct C { at: ptr<Node>, own: Allocation, life: LifetimeDomain }
fn free(c: C) -> u32 { let C { at, own, life } = c; let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@key) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)); finalize_domain(life); k }
fn f(c: C, b: bool) -> C { if (b) { let z = free(c); return c; } else { unit }; c }
fn main() -> unit { unit }
