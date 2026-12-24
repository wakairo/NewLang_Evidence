struct Node { next: Option<ptr<Node>>, key: u32 }
fn relay(g: OneBacking) -> OneBacking { g }
fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(p) => { let q = relay(p); let OneBacking { allocation, raw } = q; deallocate(allocation, raw) }, } }
