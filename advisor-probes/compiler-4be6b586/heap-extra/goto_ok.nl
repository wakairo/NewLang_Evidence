fn work(n: usize, m: usize, bad: bool) -> bool { match try_heap_array<u8>(n) { None => { false }, Some(a) => { match try_heap_array<u32>(m) { None => { release_heap(a); false }, Some(b) => { if (bad) { release_heap(b); release_heap(a); return false; } else { unit }; release_heap(b); release_heap(a); true }, } }, } }
fn main() -> unit {
let r = work(usize(3), usize(4), false); let q = work(usize(3), usize(4), true); if (q) { assert(usize(0) == usize(1)) } else { unit };
 unit }
