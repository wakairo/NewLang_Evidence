sum S { A, B }
fn f(c: bool, s: S) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; if (c) { match s { A => { deallocate(allocation, raw); return u8(1); }, B => { deallocate(allocation, raw); return u8(2); }, } } else { deallocate(allocation, raw); return u8(3); } }, } }
fn main() -> unit { let a = f(true, S::B); assert(a == u8(2)); unit }
