sum Sig { Idle, Val(u8) }
fn f(r: ref<read,Sig>) -> u8 { let x = match r { Idle => { return u8(0); }, Val(p) => { match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; let q = match try_allocate_one<u8>() { None => { u8(9) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); u8(4) } }; deallocate(allocation, raw); q } } }, };  x }
fn main() -> unit { let a = Sig::Val(u8(4)); let x = loan_read(a) { |r| f(r) }; assert(x == u8(4)); unit }
