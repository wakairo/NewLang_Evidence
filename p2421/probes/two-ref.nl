sum Sig { Idle, Val(u8), Big(u8) }
fn f(r: ref<read,Sig>) -> u8 { match r { Idle => { u8(0) }, Val(p) => { let v = read(p); let y = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, }; match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, } }, Big(_) => { u8(3) }, } }
fn main() -> unit { let a = Sig::Val(u8(4)); let x = loan_read(a) { |r| f(r) }; assert(x == u8(4)); let b = Sig::Idle; let y = loan_read(b) { |r| f(r) }; unit }
