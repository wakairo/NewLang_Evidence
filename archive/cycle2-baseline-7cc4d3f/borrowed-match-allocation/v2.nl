sum Sig { Idle, Val(u8), Big(u8) }
fn f(s: Sig) -> u8 { match s { Idle => { u8(0) }, Val(p) => { let y = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(1) } }; match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); p } } }, Big(q) => { u8(3) } } }
fn main() -> unit { let x = f(Sig::Val(u8(4))); assert(x == u8(4)); unit }
