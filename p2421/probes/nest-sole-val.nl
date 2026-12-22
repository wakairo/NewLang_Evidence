sum Sig { Idle, Val(u8), Big(u8) }
fn f(s: Sig) -> u8 { match s { Idle => { return u8(0); }, Val(p) => { let v = p; match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); let z = match try_allocate_one<u8>() { None => { u8(8) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, }; z }, } }, Big(_) => { return u8(3); }, } }
fn main() -> unit { let a = Sig::Val(u8(4)); let x = f(a); assert(x == u8(4)); let b = Sig::Idle; let y = f(b); unit }
