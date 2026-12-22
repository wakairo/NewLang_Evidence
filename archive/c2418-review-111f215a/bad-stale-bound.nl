sum Sig { Idle, Val(u8), Big(u8) }
fn mv(r: ref<read,Sig>, w: ref<write,usize>) -> u8 { match r { Idle => { let o = replace(w, usize(9)); return u8(1); }, Val(p) => { read(p) }, Big(p) => { read(p) }, } }
fn main() -> unit { let a = Sig::Idle; let i = usize(0); let xs = Array<u8,2>{u8(1),u8(2)};
 let t = loan_read(a) { |r| loan_write(i) { |w| mv(r, w) } };
 let z = loan_read(xs) { |s| read(element(array_span(s), i)) }; unit }
