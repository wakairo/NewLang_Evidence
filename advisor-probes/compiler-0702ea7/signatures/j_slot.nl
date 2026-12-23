struct Node { v: u16, next: Option<ptr<Node>> }
fn f(s: EmptySlot<u8>) -> EmptySlot<u8> { s }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<u8>(raw); let t = f(s); let k = erase_slot<u8>(t); deallocate(allocation, k); unit }, }; unit }
