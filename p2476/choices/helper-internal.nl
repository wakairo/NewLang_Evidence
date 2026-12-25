struct Node { next: Option<ptr<Node>>, payload: u8, }
fn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking { if (keep) { let OneBacking { allocation, raw } = second; deallocate(allocation, raw); return first; } else { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); return second; } }
fn step() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(p0) => { match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = p0; deallocate(allocation, raw); unit }, Some(n0) => { let p1 = choose(usize(1) < usize(2), p0, n0); let OneBacking { allocation, raw } = p1; deallocate(allocation, raw); unit }, } }, } }
fn main() -> unit { step(); unit }
