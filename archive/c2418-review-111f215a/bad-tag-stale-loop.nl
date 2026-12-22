sum Sig { Idle, Val(u8), Big(u8) }
fn go(r: ref<write,Sig>) -> u8 { loop (n = u8(0)) { match r { Idle => { let o = replace(r, Sig::Val(u8(1))); break u8(1); }, Val(_) => { break u8(2); }, Big(_) => { break u8(3); } } } }
fn main() -> unit { let a = Sig::Idle; let xs = Array<u8,2>{u8(1),u8(2)};
 let x = loan_write(a) { |w| go(w) };
 let i = match a { Idle => { usize(0) }, Val(_) => { usize(9) }, Big(_) => { usize(0) } };
 let z = loan_read(xs) { |s| read(element(array_span(s), i)) }; assert(z == u8(1)); unit }
