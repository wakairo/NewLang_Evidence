struct Node { payload: u8, }
fn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking { if (keep) { let OneBacking { allocation, raw } = second; deallocate(allocation, raw); return first; } else { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); return second; } }
fn drop1(x: OneBacking) -> unit { let OneBacking { allocation, raw } = x; deallocate(allocation, raw); unit }
fn both(x: OneBacking, y: usize) -> unit { let OneBacking { allocation, raw } = x; deallocate(allocation, raw); unit }
fn idd(x: OneBacking) -> OneBacking { x }
fn step(keep: bool) -> unit { match try_allocate_one<Node>() { None => { unit }, Some(first) => { match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); unit }, Some(second) => { drop1(choose(keep, first, second)); unit }, } }, } }
fn main() -> unit { step(true); step(false); unit }
