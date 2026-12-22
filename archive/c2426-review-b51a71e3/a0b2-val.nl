sum Sig { Idle, Val(u8) }
fn f(s: Sig) -> u8 { let x = match s { Idle => { return u8(0); }, Val(p) => { u8(4) }, }; let y = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(1) } }; let z = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(1) } }; x }
fn main() -> unit { let x = f(Sig::Val(u8(4))); assert(x == u8(4)); unit }
