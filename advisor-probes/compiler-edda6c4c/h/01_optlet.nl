fn f(n: usize) -> unit { let m = try_allocate_one<u8>(); loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break unit; } }; match m { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; unit }
fn main() -> unit { f(usize(3)); unit }
