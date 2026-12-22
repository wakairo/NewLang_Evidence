sum Sig { Idle, Val(u8), Big(u8) }
fn go(r: ref<write,Sig>, c: bool) -> u8 { match r { Idle => { if (c) { let o = replace(r, Sig::Val(u8(1))); return u8(1); } else { unit }; u8(5) }, Val(_) => { u8(2) }, Big(_) => { u8(3) } } }
fn main() -> unit { let a = Sig::Idle; let xs = Array<u8,2>{u8(1),u8(2)};
 let x = loan_write(a) { |w| go(w, u8(1) == u8(1)) };
 let i = match a { Idle => { usize(1) }, Val(_) => { usize(0) }, Big(_) => { usize(1) } };
 let z = loan_read(xs) { |s| read(element(array_span(s), i)) }; assert(z == u8(1)); unit }
