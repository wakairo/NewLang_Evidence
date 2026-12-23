struct Node { v: u16, next: Option<ptr<Node>> }
fn f(g: OneBacking) -> unit { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { f(g); unit }, }; unit }
