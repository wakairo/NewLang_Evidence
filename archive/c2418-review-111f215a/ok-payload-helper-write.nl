sum Sig { Idle, Val(u8), Big(u8) }
fn put(q: ref<write,u8>, v: u8) -> u8 { replace(q, v) }
fn deep(q: ref<write,u8>, v: u8) -> u8 { put(q, v) }
fn go(r: ref<write,Sig>) -> u8 { match r { Idle => { return u8(0); }, Val(p) => { let o = deep(p, u8(8)); let n = read(p); return n; }, Big(p) => { deep(p, u8(12)) }, } }
fn code(s: Sig) -> u8 { match s { Idle => { u8(100) }, Val(p) => { p }, Big(p) => { p } } }
fn main() -> unit { let a = Sig::Val(u8(3)); let x = loan_write(a) { |w| go(w) }; assert(x == u8(8)); let c = code(a); assert(c == u8(8));
 let b = Sig::Big(u8(4)); let y = loan_write(b) { |w| go(w) }; assert(y == u8(4)); let d = code(b); assert(d == u8(12)); unit }
