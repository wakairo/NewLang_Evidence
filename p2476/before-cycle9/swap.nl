struct Node { next: Option<ptr<Node>>, payload: u8, }
fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(first) => { match try_allocate_one<Node>() {
 None => { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); unit },
 Some(second) => { let OneBacking { allocation, raw } = first; let a = allocation; let r = raw;
   { let OneBacking { allocation, raw } = second; deallocate(a, raw); deallocate(allocation, r); unit } }, } }, } }
