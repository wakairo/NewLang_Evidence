sum M { Num(u8), Empty, }
fn f(m: M) -> u8 { match m { Num(p) => { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); return p; }, } }, Empty => { u8(9) }, } }
fn main() -> unit { let a = M::Num(u8(1)); let z = f(a); assert(z == u8(1)); unit }
