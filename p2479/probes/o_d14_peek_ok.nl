struct Node { k: u16, next: Option<ptr<Node>> }
struct L { at: ptr<Node>, own: Allocation, life: LifetimeDomain }
fn peek(l: L) -> L { let L { at, own, life } = l; let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@k) }; assert(k == u16(4)); L { at: at, own: own, life: life } }
fn main() -> unit { unit }
