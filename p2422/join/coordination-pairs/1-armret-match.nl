sum K { A, B }
sum K3 { A3, B3, C3 }
fn run(c: bool, s: K) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; match s { A => { deallocate(allocation, raw); return u8(1); }, B => { deallocate(allocation, raw); u8(2) }, } }, } }
fn main() -> unit { let a = run(true, K::A); let b = run(false, K::B); assert(a == u8(1)); assert(b == u8(2)); unit }
