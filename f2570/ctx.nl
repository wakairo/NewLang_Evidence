struct Node { next: Option<ptr<Node>>, payload: u8 }
struct Part { p: ptr<Node>, a: Allocation }
struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }
fn work(n: usize) -> unit { let g = try_allocate_one<Node>();  let t = u8(1); let c = if (n < usize(1)) { Option<u8>::None } else { Option<u8>::Some(u8(1)) }; let v5 = usize(1); let m = if (v5 < usize(2)) { g } else { g }; match m { None => { unit }, Some(z) => { let OneBacking { allocation: b, raw: r } = z; deallocate(b, r); unit }, }; unit }
fn main() -> unit { work(usize(0)); work(usize(2)); work(usize(3)); work(usize(7)); unit }
