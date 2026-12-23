struct Node { v: u16, next: Option<ptr<Node>> }
fn f(a: Allocation, r: RawBytes) -> unit { deallocate(a, r); unit }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; f(allocation, raw); unit }, }; unit }
