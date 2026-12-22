fn one() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, } }
fn run(n: usize) -> unit { loop (i = usize(0)) { if (i < n) { one(); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { run(usize(3)) }
