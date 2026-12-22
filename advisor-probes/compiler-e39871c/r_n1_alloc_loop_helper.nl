fn one() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }
fn main() -> unit { loop (i = usize(0)) { if (i < usize(3)) { let ok = one(); if (ok) { continue(i + usize(1)); } else { break unit; } } else { break unit; } } }
