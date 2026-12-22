sum In { No, Yes(u8) }
sum Out { Nil, Has(In) }
fn go(r: ref<write,Out>) -> u8 { match r { Nil => { return u8(1); }, Has(q) => { match q { No => { return u8(2); }, Yes(p) => { let o = replace(p, u8(30)); return o; } } } } }
fn code(s: Out) -> u8 { match s { Nil => { u8(0) }, Has(q) => { match q { No => { u8(1) }, Yes(p) => { p } } } } }
fn main() -> unit { let a = Out::Has(In::Yes(u8(7))); let b = Out::Has(In::No); let c = Out::Nil;
 let x = loan_write(a) { |w| go(w) }; assert(x == u8(7)); let k = code(a); assert(k == u8(30));
 let y = loan_write(b) { |w| go(w) }; assert(y == u8(2)); let l = code(b); assert(l == u8(1));
 let z = loan_write(c) { |w| go(w) }; assert(z == u8(1)); let m = code(c); assert(m == u8(0)); unit }
