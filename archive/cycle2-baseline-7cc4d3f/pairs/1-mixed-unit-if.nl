sum K { A, B }
sum K3 { A3, B3, C3 }
fn run(c: bool, s: K) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); if (c) { return unit; } else { unit } }, } }
fn main() -> unit { run(true, K::A); run(false, K::B) }
