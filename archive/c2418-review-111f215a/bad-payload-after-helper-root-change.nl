sum Sig { Idle, Val(u8), Big(u8) }
fn reset(r: ref<write,Sig>) -> u8 { let o = replace(r, Sig::Idle); u8(0) }
fn go(r: ref<write,Sig>) -> u8 { match r { Idle => { u8(0) }, Val(p) => { let z = reset(r); let v = read(p); return v; }, Big(p) => { u8(1) }, } }
fn main() -> unit { let a = Sig::Val(u8(3)); let x = loan_write(a) { |w| go(w) }; unit }
