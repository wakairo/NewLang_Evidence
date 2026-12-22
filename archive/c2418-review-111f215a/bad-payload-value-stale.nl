sum Sig { Idle, Val(u8), Big(u8) }
fn go(r: ref<write,Sig>, q: u8) -> u8 { match r { Idle => { return u8(0); }, Val(p) => { let o = replace(p, q); return o; }, Big(_) => { u8(3) } } }
fn main() -> unit { let a = Sig::Val(u8(0)); let xs = Array<u8,2>{u8(1),u8(2)}; let x = loan_write(a) { |w| go(w, u8(9)) };
 let i = match a { Idle => { usize(0) }, Val(p) => { usize(p) }, Big(_) => { usize(0) } };
 let z = loan_read(xs) { |s| read(element(array_span(s), i)) }; unit }
