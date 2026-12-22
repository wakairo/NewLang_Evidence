sum Sig { Idle, Val(u8), Big(u8) }
fn f(s: Sig) -> u8 { let e = match s { Idle => { u8(0) }, Val(p) => { let v = p; v }, Big(_) => { u8(3) }, }; let o = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(4) }, }; o }
fn main() -> unit { let a = Sig::Val(u8(4)); let x = f(a); assert(x == u8(4)); let b = Sig::Idle; let y = f(b); unit }
